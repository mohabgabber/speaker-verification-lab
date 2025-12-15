#!/usr/bin/env python3
"""
analyze_sounds.py

A script to analyze responses from a Google Form CSV regarding whether sounds are legit or AI-cloned.
Generates pie charts for each question, handling long labels gracefully.

Usage:
    python analyze_sounds.py path/to/form_responses.csv --output-dir results --figsize 8 8

Dependencies:
    pandas, matplotlib
Install via:
    pip install pandas matplotlib
"""

import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt


def analyze_responses(csv_file, output_dir, figsize):
    # Read CSV into DataFrame
    df = pd.read_csv(csv_file)

    # Identify question columns (exclude timestamp if present)
    questions = [col for col in df.columns if col.strip().lower()
                 not in ('timestamp',)]
    stats = {}

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    for q in questions:
        # Count responses and compute percentages
        counts = df[q].value_counts(dropna=False)
        total = counts.sum()
        percentages = (counts / total) * 100
        stats[q] = pd.DataFrame({
            'count': counts,
            'percentage': percentages
        }).sort_values(by='percentage', ascending=False)

        # Plotting pie chart
        fig, ax = plt.subplots(figsize=figsize)
        wedges, texts, autotexts = ax.pie(
            stats[q]['count'],
            labels=None,
            # omit labels <1%
            autopct=lambda pct: f"{pct:.1f}%" if pct >= 1 else '',
            startangle=90,
            wedgeprops=dict(width=0.5)
        )

        # Add legend outside to avoid clutter
        ax.legend(
            wedges,
            stats[q].index,
            title="Responses",
            loc="center left",
            bbox_to_anchor=(1, 0, 0.5, 1)
        )
        ax.set_title(f"Response Distribution for: {q}")
        plt.tight_layout()

        # Save chart
        safe_q = ''.join(c if c.isalnum() or c in (' ', '_')
                         else '_' for c in q).strip().replace(' ', '_')
        chart_path = os.path.join(output_dir, f"{safe_q}_pie.png")
        plt.savefig(chart_path, dpi=200)
        plt.close()
        print(f"Saved pie chart for '{q}' to {chart_path}")

    # Print combined statistics to console
    print("\nSummary Statistics:")
    for q, df_stats in stats.items():
        print(f"\nQuestion: {q}")
        print(df_stats.to_string())


def main():
    parser = argparse.ArgumentParser(
        description="Analyze Google Form responses: generate pie charts with clean layout.")
    parser.add_argument(
        'csv_file', help='Path to the CSV file downloaded from Google Forms.')
    parser.add_argument('--output-dir', default='results',
                        help='Directory to save the generated charts.')
    parser.add_argument('--figsize', nargs=2, type=float, default=[8, 8],
                        help='Figure size for charts (width height)')
    args = parser.parse_args()
    analyze_responses(args.csv_file, args.output_dir, tuple(args.figsize))


if __name__ == '__main__':
    main()
