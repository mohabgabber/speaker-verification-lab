# Speaker Verification Lab

Maintain this archived Django research prototype for speaker comparison and acoustic analysis. The application app provides enrollment, identification, and results. application/tasks.py handles audio processing and similarity scoring, application/acoustic_analysis.py extracts acoustic features, and statistics/script.py analyzes questionnaire responses.

The core package contains Django settings and storage configuration. The Dockerfile and Compose files capture the archived runtime layout. Use local settings and consented or synthetic audio for research. Review the existing external audio service integration and publishing workflow before reuse. Report false matches and false non-matches when evaluating the comparison threshold.
