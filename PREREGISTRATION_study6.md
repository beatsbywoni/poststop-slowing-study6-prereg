# Preregistration: Slowing after failed and successful stops in the stop-signal task of AOMIC-PIOP2 (Study 6)

Author: Hongwon Jeong (Center for Creative Convergence Education, Hanyang University ERICA; beatsbywoni@hanyang.ac.kr; ORCID 0009-0003-7908-7478)
Written: 30 November 2026, 14:18 UTC. Type: analysis plan registered before the analysis of existing, public data (secondary data).

## 1. Background and what is already known

Earlier studies of this project asked whether go responses at the trial after a stop signal (n + 1) are slowed more after failed than after successful stops. Stops fail when responding is fast, so the trial before the stop trial (n − 1) serves as baseline (double difference of Bissett & Logan, 2011). Known when this registration was written, all from other data sets:

- Exploratory (Studies 1 to 3; Hedge et al., 2018; Self-Regulation Ontology): failed minus successful 19.2 ms pooled (SE 1.65).
- Preregistered (Study 5; https://doi.org/10.5281/zenodo.24685492): 25.9 ms [14.4, 37.3] pooled over two samples (OpenNeuro ds004636 and controls of ds000030); 33.6 ms [8.7, 60.7] and 24.1 ms [11.3, 37.3] in the two samples (d_z 0.25 and 0.33).
- Exploratory analyses after Study 5 (Addendum J of the analysis plan, 30 November 2026), in all seven sample-sessions: (a) the slope of RT(n + 1) on RT(n) across failed stops, whose response time is observed, was not lower than across go trials (for example .22 against .21 in Study 3); (b) RT(n + 1) after failed stops exceeded the value predicted from the response time of the failed stop by the participant's go regression by 20 to 57 ms. In sample B of Study 5 the difference between outcomes was 35 ms in the session before the scan and 11 ms [−7, 27] in the scanner.

A simulated review of the manuscript objected (1) that Study 5 was registered and run on the same day on files that I had already downloaded, so that the order of events cannot be verified from outside, and (2) that a set point (speed after any stop signal does not depend on speed before it) would produce the double difference without any slowing specific to failed stops. This registration addresses both: the data have not been downloaded to any computer of mine, public workflows fetch and analyze them, and tests of carry-over are registered.

## 2. Data

Amsterdam Open MRI Collection, PIOP2 (Snoek et al., 2021, Scientific Data, 8, 85), OpenNeuro ds002790, task `stopsignal`: 226 participants (university students), one run of 100 trials in an MRI scanner, about one third stop trials. Go stimuli are faces; participants judge the sex of the face with the left or right index finger. The stop signal is a tone, and the stop-signal delay is adjusted in steps of 50 ms. Events files are fetched from the public mirror `OpenNeuroDatasets/ds002790` at commit 81c3294a906d03d41952a06df94c83746c2d7509. No data are collected.

## 3. What has been seen of these data before this registration

- The data descriptor (preprint text) and a public tutorial of another group (https://www.hedtags.org/hed-resources/table-remodeler/quickstart.html), which prints six rows of one events file of this task, including five response times. These are the only response times of this data set that I have seen.
- The list of file names of one participant (sub-0001), through the GitHub interface.
- The output of the public workflow `counts-without-response-times` of this repository (run 46436955939, 30 November 2026, 14:15 UTC; log in the Actions tab; committed as `counts_no_rt.json` and `data_commit.json` by the workflow). It fetched the events files on a GitHub server, printed the column names and the frequencies of `trial_type`, `response_accuracy`, and `sex`, and computed counts with the column `response_time` excluded when the files were read.
- The events files have not been downloaded to my computer or to any environment that I use for analysis, and no response time has been displayed, summarized, or analyzed apart from the six public rows above. I cannot prove this from outside. What can be checked from outside is the commit history of this repository, the logs of the workflows, and that the registered analysis was run by the workflow `registered-analysis` after the commit of this registration.
- The analysis code was tested on simulated files in the documented format (`make_synthetic.py`, `synthetic_test.json`), where it recovered the simulated values (true difference 0: −1.7 ms; true difference 20: 19.1 ms).

Counts (no response time): 226 files of 100 rows; 15,119 go trials, 3,111 failed and 4,370 successful stops; median probability of responding on a stop trial .44; per participant a median of 5 failed stops and 7 successful stops with correct go trials before and after, and 8 failed stops followed by a correct go trial. Eligible by the rules below: 196 participants for the double difference and 191 for the residual analysis.

## 4. Scores

Trials are the rows of an events file in order. A scored go trial is a go trial with `response_accuracy` "correct" and a response time from 0.15 to 3 s. A failed stop is a row "unsuccesful_stop", a successful stop a row "succesful_stop".

**Double difference.** An event is a trial n (failed stop, successful stop, or scored go trial) whose trials n − 1 and n + 1 are scored go trials. Per participant and kind, the change is the mean of RT(n + 1) − RT(n − 1). Slowing after a kind of stop trial is its change minus the change around go trials; the quantity of interest is failed minus successful. Participants need at least two events of each of the three kinds.

**Residual after failed stops.** Pairs (n, n + 1) with n + 1 a scored go trial and n either a scored go trial or a failed stop with a response time from 0.15 to 3 s. Per participant with at least 10 go pairs and 4 failed pairs: the least-squares regression of RT(n + 1) on RT(n) among go pairs; for each failed pair, observed RT(n + 1) minus the value predicted from the response time of the failed stop; the participant's value is the mean. Under the independent race model the outcome of a stop trial depends on the go process only through RT(n), so this value estimates slowing after failed stops relative to go trials without the selection of fast moments, and without using trial n − 1.

**Carry-over slopes.** RT(n) and RT(n + 1) centered within participant and kind of trial n; pooled slope of RT(n + 1) on RT(n) over all participants (sum of cross-products divided by sum of squares), for go pairs and for failed pairs. The same for RT(n − 1) and RT(n + 1) of the events of the double difference (lag 2), for go trials, successful stops, and failed stops.

Intervals: 95% percentile bootstrap, 10,000 resamples of participants (seed 20261270).

## 5. Hypotheses and decision rules

- **H18 (primary).** Double difference, failed minus successful > 0. Supported if the lower limit of the 95% interval is above 0; contradicted if the upper limit is below 0; otherwise inconclusive.
- **H19.** Residual after failed stops > 0. Supported if the lower 95% limit is above 0; contradicted if the upper limit is below 0.
- **H20 (carry-over across failed stops).** The slope of RT(n + 1) on RT(n) across failed stops is positive and not clearly below that of go trials. Supported if the lower 95% limit of the slope across failed stops is above 0 and its upper limit is above half the slope estimate of go trials. A set point is indicated if the upper limit is below half the slope estimate of go trials.
- **H21 (premise).** The go trial before a failed stop is faster than the go trial before a successful stop: RT(n − 1), failed minus successful < 0. Supported if the upper 95% limit is below 0.

Numbering continues from the earlier registrations (H1 to H17). If H18 is supported but H20 indicates a set point, the conclusion will be that the double difference cannot be interpreted as slowing specific to failed stops in these data. If H18 is not supported, this will be reported as a failure to confirm the result of Study 5 in this data set.

## 6. Registered descriptive analyses (no tests)

Slowing after failed and after successful stops separately; the contrast without a baseline; failed minus successful with medians of the trial changes; on events in which the sex of the face (and with it the required response) repeated or changed from n to n + 1; without failed stops whose response time was shorter than the stop-signal delay; with the symmetric baseline RT(n + 2) − RT(n − 2); among participants with a probability of responding on stop trials from .25 to .75 and at least 60% correct go trials (`restricted_failed_minus_successful`); the lag-2 slopes and their differences from go trials; d_z and the share of participants with a positive value. Any further analysis will be labeled exploratory.

## 7. Power

With 196 participants and a two-sided test at .05 of the mean participant value against zero (`power_study6.json`): power .29, .55, .80, .94, .99 for d_z of 0.10, 0.15, 0.20, 0.25, 0.30; d_z of 0.14, 0.20, and 0.26 gives power .50, .80, and .95. In Study 5, with 8 to 12 events per outcome, d_z was 0.25 and 0.33. Here participants have fewer events (medians of 5 and 7) and all data come from a scanner session, in which the difference was smaller in sample B of Study 5, so the test may be inconclusive even if the effect exists.

## 8. Code and execution

`study6_confirmatory.py` computes every registered quantity and the decisions. It is run by the workflow `registered-analysis` (`.github/workflows/run.yml`), which verifies the checksum of the code against `SHA256SUMS`, fetches the events files at the commit above, runs the code, and commits `results_study6.json` and `run_log.txt`. If the workflow fails for a technical reason, the failure, the fix, and both logs will be reported. Deviations, if any become necessary, will be reported as such with the registered result. The results will be reported whatever they show.

## References

Bissett, P. G., & Logan, G. D. (2011). Balancing cognitive demands: Control adjustments in the stop-signal paradigm. Journal of Experimental Psychology: Learning, Memory, and Cognition, 37(2), 392-404.
Hedge, C., Powell, G., & Sumner, P. (2018). The reliability paradox. Behavior Research Methods, 50, 1166-1186.
Snoek, L., van der Miesen, M. M., Beemsterboer, T., van der Leij, A., Eigenhuis, A., & Scholte, H. S. (2021). The Amsterdam Open MRI Collection, a set of multimodal MRI datasets for individual difference analyses. Scientific Data, 8, 85.
