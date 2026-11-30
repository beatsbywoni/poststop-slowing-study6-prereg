# Slowing after failed and successful stops: preregistered test in AOMIC-PIOP2 (Study 6)

This repository holds the preregistration and the analysis code of a confirmatory test in the stop-signal task of the Amsterdam Open MRI Collection, PIOP2 (OpenNeuro ds002790; Snoek et al., 2021), and the public workflows that run them. The data are never placed in this repository; the workflows fetch the events files from the public mirror `OpenNeuroDatasets/ds002790` at run time.

Order of events, each visible in the commit history and in the workflow logs (Actions tab):

1. Analysis code, a generator of simulated files in the documented format, and the workflows are committed.
2. The workflow `counts-without-response-times` fetches the events files and commits counts computed without reading the response-time column (`counts_no_rt.json`, `data_commit.json`).
3. The registration (`PREREGISTRATION_study6.md`) and the checksums (`SHA256SUMS`) are committed and archived at Zenodo.
4. The workflow `registered-analysis` checks the checksum of the registered code, fetches the events files at the registered commit, runs the code, and commits the results (`results_study6.json`, `run_log.txt`).

Files: `study6_confirmatory.py` (registered analysis; also `--counts` and `--synthetic`), `make_synthetic.py` and `synthetic_test.json` (pipeline test on simulated files), `.github/workflows/counts.yml`, `.github/workflows/run.yml`.

Author: Hongwon Jeong (Hanyang University ERICA; ORCID 0009-0003-7908-7478).
