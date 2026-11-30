#!/usr/bin/env python3
"""Writes events files in the format of AOMIC-PIOP2 (as documented publicly) with simulated data, to test the pipeline before any real file is read.
Usage: python3 make_synthetic.py OUTDIR [effect_ms]"""
import os, sys
import numpy as np
out = sys.argv[1]; eff = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; rng = np.random.default_rng(7)
for i in range(1, 121):
    d = os.path.join(out, f"sub-{i:04d}", "func"); os.makedirs(d, exist_ok=True)
    mu = rng.normal(.55, .07); fast = 0.0; ssd = .25; t = 0.0; add = 0.0; lines = ["onset\tduration\ttrial_type\tstop_signal_delay\tresponse_time\tresponse_accuracy\tresponse_hand\tsex"]
    ssrt = rng.normal(.23, .03)
    for n in range(100):
        fast = .5 * fast + rng.normal(0, .04); rt = max(.2, mu + fast + rng.normal(0, .06) + add); add = 0.0
        sex = rng.choice(["female", "male"]); hand = "right" if sex == "female" else "left"
        if rng.random() < .33:
            if rt < ssd + ssrt + rng.normal(0, .03):
                lines.append(f"{t:.4f}\t0.5083\tunsuccesful_stop\t{ssd:.2f}\t{rt:.3f}\tcorrect\t{hand}\t{sex}"); ssd = max(.05, ssd - .05); add = .025 + eff / 1000
            else:
                lines.append(f"{t:.4f}\t0.5083\tsuccesful_stop\t{ssd:.2f}\tn/a\tn/a\tn/a\t{sex}"); ssd += .05; add = .025
        else:
            acc = "correct" if rng.random() < .95 else "incorrect"
            lines.append(f"{t:.4f}\t0.5083\tgo\tn/a\t{rt:.3f}\t{acc}\t{hand}\t{sex}")
        t += 4 + rng.choice([0, .5, 1, 1.5])
    open(os.path.join(d, f"sub-{i:04d}_task-stopsignal_acq-seq_events.tsv"), "w").write("\n".join(lines) + "\n")
