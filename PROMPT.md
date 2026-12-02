# Speaker Verification Lab

Maintain the local Django comparison workbench under lab/. The default settings use signed session cookies and loopback hosts. Uploaded PCM WAV is bounded, processed by a two-thread local queue, and exposed via session-owned, short-lived results. The browser plays local files or bundled synthetic clips and shows real waveform peaks, quality measurements, and a downloadable JSON report.

lab/audio.py implements the descriptive log-mel profile, quality gates, and bounded inputs. lab/evaluate.py fits a threshold on calibration pairs and measures error rates on speaker-disjoint holdout pairs. Keep reports explicit about quality and calibration. The application/ directory and original core/settings.py hold the archived research prototype; the active workbench does not import external audio providers.

Keep the Method walkthrough in `lab/templates/lab/method.html` aligned with `lab/audio.py` and `lab/evaluate.py`. Use local MathML and code examples. Explain profile similarity, quality gates, and threshold evaluation using their actual implementation.

Keep Mohab Gabber's author credit and Email, LinkedIn, and GitHub links in the public-facing interface footer.
