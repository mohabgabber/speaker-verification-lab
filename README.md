# Speaker Verification Lab

A local workbench for comparing the acoustic profiles of two short recordings. Load a pair of WAV files or try the included synthetic examples. Listen to each clip, review its quality measurements, and download the comparison as JSON.

## Start the lab

```sh
python -m pip install -r requirements-lab.txt
python manage.py runserver 127.0.0.1:8767 --noreload
```

Open [the comparison workbench](http://127.0.0.1:8767). Use **Try sample recordings** to run a comparison immediately. For uploads, use 16-bit PCM WAV, mono or stereo, between 8 and 48 kHz, up to 20 seconds and 4 MiB per clip. Use recordings you have permission to process.

```sh
docker compose up --build
```

The Compose port binds only to loopback. Run one server process because comparison jobs and their short-lived results are held in memory. The workbench makes no external audio requests.

## Interpret the result

The baseline summarizes log-mel energy bands and compares the resulting profiles with cosine similarity. This score describes the recordings under this method. Background noise, speech content, and recording conditions can affect it. Low-level, heavily clipped, or very short recordings are reported as inconclusive.

For an evaluation, prepare two CSV files with columns `left,right,left_speaker,right_speaker`. Paths are relative to each CSV. Use different speakers in the calibration and holdout files.

```sh
python -m lab.evaluate calibration.csv holdout.csv --output calibration-report.json
```

Set `LAB_CALIBRATION_REPORT` to the output path before starting the lab to display the fitted threshold and holdout false-match and false-non-match rates. The synthetic demo checks the application flow. It does not establish a speaker threshold.

The earlier application and migrations are retained for research reference. The workbench entry point is `core.lab_settings` and the active code is in `lab/`.

```sh
python manage.py test lab
```
