"""Fit a descriptive threshold and evaluate it on speaker-disjoint held-out pairs."""

import argparse
import csv
import json
from pathlib import Path

from .audio import MODEL, compare


def read_pairs(manifest):
    rows = []
    speakers = set()
    with manifest.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"left", "right", "left_speaker", "right_speaker"}
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError("Pair files require left, right, left_speaker and right_speaker.")
        for line, row in enumerate(reader, 2):
            if not all((row.get(key) or "").strip() for key in required):
                raise ValueError(f"Missing recording or speaker label in row {line}.")
            left, right = (manifest.parent / row[key] for key in ("left", "right"))
            labels = (row["left_speaker"].strip(), row["right_speaker"].strip())
            speakers.update(labels)
            score = compare(left.read_bytes(), right.read_bytes())["similarity"]
            rows.append((score, labels[0] == labels[1]))
    return rows, speakers


def metrics(rows, threshold):
    same = [score for score, is_same in rows if score is not None and is_same]
    different = [score for score, is_same in rows if score is not None and not is_same]
    if not same or not different:
        raise ValueError("Each split needs usable same-speaker and different-speaker pairs.")
    return {
        "same_pairs": len(same), "different_pairs": len(different),
        "inconclusive_pairs": sum(score is None for score, _ in rows),
        "false_match_rate": sum(score >= threshold for score in different) / len(different),
        "false_non_match_rate": sum(score < threshold for score in same) / len(same),
    }


def evaluate(calibration, holdout):
    training, training_ids = read_pairs(calibration)
    test, test_ids = read_pairs(holdout)
    if training_ids & test_ids:
        raise ValueError("Calibration and holdout manifests must use disjoint speaker IDs.")
    scores = sorted({score for score, _ in training if score is not None})
    candidates = [-1.0, *(score for score in scores), 1.0]
    def objective(threshold):
        measured = metrics(training, threshold)
        fmr, fnmr = measured["false_match_rate"], measured["false_non_match_rate"]
        return abs(fmr - fnmr), (fmr + fnmr) / 2, -threshold
    threshold = min(candidates, key=objective)
    return {"schema": 1, "model": MODEL, "threshold": threshold,
            "calibration": metrics(training, threshold), "holdout": metrics(test, threshold)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calibration", type=Path)
    parser.add_argument("holdout", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = evaluate(args.calibration, args.holdout)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
