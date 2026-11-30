#!/usr/bin/env python3
"""Study 6 (preregistered): slowing after failed and successful stops in the stop-signal task of AOMIC-PIOP2 (OpenNeuro ds002790).
Usage:
  python3 study6_confirmatory.py <folder with *_task-stopsignal_*events.tsv> OUT.json            registered analysis
  python3 study6_confirmatory.py <folder> OUT.json --counts      counts that use no response time (the response_time column is not read)
  python3 study6_confirmatory.py <folder> OUT.json --synthetic   pipeline test: every response time replaced by a random number
Trials are the rows of an events file in order. Kinds: g = go trial with response_accuracy 'correct'; f = failed stop
('unsuccesful_stop'); s = successful stop ('succesful_stop'); x = any other row."""
import glob, json, os, sys
import numpy as np, pandas as pd
RT_MIN, RT_MAX = 0.15, 3.0
NB, SEED = 10000, 20261270
MIN_EVENTS = 2            # events of each kind for the double difference
MIN_GO_PAIRS, MIN_F_PAIRS = 10, 4   # pairs (n, n + 1) for H19

def r4(x): return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)

def load(folder, counts=False, rng=None):
    """participant -> list of trials [kind, rt_s or nan, sex, ssd_s or nan]"""
    S = {}
    files = sorted(glob.glob(os.path.join(folder, "**", "*_task-stopsignal_*events.tsv"), recursive=True))
    for f in files:
        use = (lambda c: c != "response_time") if counts else None
        d = pd.read_csv(f, sep="\t", usecols=use, na_values=["n/a"], keep_default_na=True); sub = os.path.basename(f).split("_")[0]; rows = []
        for r in d.itertuples(index=False):
            tt = str(r.trial_type).strip().lower(); rt = np.nan if counts else float(r.response_time)
            if tt == "go": k = "g" if str(r.response_accuracy).strip().lower() == "correct" else "x"
            elif tt in ("unsuccesful_stop", "unsuccessful_stop"): k = "f"
            elif tt in ("succesful_stop", "successful_stop"): k = "s"
            else: k = "x"
            ssd = float(r.stop_signal_delay) if k in "fs" and pd.notna(r.stop_signal_delay) else np.nan
            rows.append([k, rt, str(r.sex), ssd])
        assert sub not in S, f"two files for {sub}"
        S[sub] = rows
    if not counts:
        vals = np.array([t[1] for rows in S.values() for t in rows if t[0] in "gf" and np.isfinite(t[1]) and t[1] > 0])
        scale = 0.001 if np.median(vals) > 10 else 1.0            # response times stored in ms are converted to s
        for rows in S.values():
            for t in rows:
                t[1] = t[1] * scale if np.isfinite(t[1]) else np.nan
                if np.isfinite(t[3]) and scale != 1.0: t[3] *= scale
                if rng is not None and t[0] in "gfx": t[1] = float(rng.lognormal(np.log(0.5), 0.25))
    return S

def go(t, counts=False): return t[0] == "g" and (counts or (np.isfinite(t[1]) and RT_MIN <= t[1] <= RT_MAX))
def fv(t): return t[0] == "f" and np.isfinite(t[1]) and RT_MIN <= t[1] <= RT_MAX

def events(rows, k=1, counts=False, keep=lambda t: True):
    """per kind of trial n (f, s, g): list of (RT(n - k), RT(n + k), same_sex) in ms, with scored go trials at n - k .. n + k except n"""
    acc = {"f": [], "s": [], "g": []}
    for n in range(k, len(rows) - k):
        t = rows[n]
        if not (t[0] in "fs" or go(t, counts)) or not keep(t): continue
        if not all(go(rows[n + j], counts) and go(rows[n - j], counts) for j in range(1, k + 1)): continue
        acc[t[0]].append((rows[n - k][1] * 1000, rows[n + k][1] * 1000, t[2] == rows[n + 1][2]))
    return acc

def pairs(rows):
    """(RT(n), RT(n + 1)) in ms for n a scored go trial (g) or a failed stop with valid RT (f), n + 1 a scored go trial"""
    out = {"g": [], "f": []}
    for n in range(len(rows) - 1):
        a, b = rows[n], rows[n + 1]
        if not go(b): continue
        if go(a): out["g"].append((a[1] * 1000, b[1] * 1000))
        elif fv(a): out["f"].append((a[1] * 1000, b[1] * 1000))
    return out

def person(rows):
    v = {}
    ev = events(rows)
    if all(len(ev[k]) >= MIN_EVENTS for k in "fsg"):
        ch = {k: np.mean([b - a for a, b, _ in ev[k]]) for k in "fsg"}
        v["dd_failed"] = ch["f"] - ch["g"]; v["dd_successful"] = ch["s"] - ch["g"]; v["failed_minus_successful"] = ch["f"] - ch["s"]
        v["pre_failed_minus_successful"] = np.mean([a for a, _, _ in ev["f"]]) - np.mean([a for a, _, _ in ev["s"]])
        v["post_failed_minus_successful_no_baseline"] = np.mean([b for _, b, _ in ev["f"]]) - np.mean([b for _, b, _ in ev["s"]])
        v["median_failed_minus_successful"] = np.median([b - a for a, b, _ in ev["f"]]) - np.median([b - a for a, b, _ in ev["s"]])
        for nm, flag in (("repeat", True), ("change", False)):
            sub = {k: [b - a for a, b, r in ev[k] if r == flag] for k in "fs"}
            if all(len(sub[k]) >= MIN_EVENTS for k in "fs"): v[f"{nm}_failed_minus_successful"] = np.mean(sub["f"]) - np.mean(sub["s"])
        e2 = events(rows, keep=lambda t: not (t[0] == "f" and np.isfinite(t[1]) and np.isfinite(t[3]) and t[1] < t[3]))
        if all(len(e2[k]) >= MIN_EVENTS for k in "fsg"): v["without_presignal_failed_minus_successful"] = np.mean([b - a for a, b, _ in e2["f"]]) - np.mean([b - a for a, b, _ in e2["s"]])
    ek = events(rows, k=2)
    if all(len(ek[k]) >= MIN_EVENTS for k in "fs"): v["k2_failed_minus_successful"] = np.mean([b - a for a, b, _ in ek["f"]]) - np.mean([b - a for a, b, _ in ek["s"]])
    p = pairs(rows)
    if len(p["g"]) >= MIN_GO_PAIRS and len(p["f"]) >= MIN_F_PAIRS:
        x = np.array([a for a, _ in p["g"]]); y = np.array([b for _, b in p["g"]])
        if np.var(x) > 0:
            b1 = np.cov(x, y, ddof=0)[0, 1] / np.var(x); pred = y.mean() + b1 * (np.array([a for a, _ in p["f"]]) - x.mean())
            v["residual_after_failed"] = float(np.mean(np.array([b for _, b in p["f"]]) - pred))
            v["rt_failed_minus_go_at_n"] = float(np.mean([a for a, _ in p["f"]]) - x.mean())
    # sums for the pooled slopes (centered within participant and kind)
    sl = {}
    for nm, pr in (("lag1_go", p["g"]), ("lag1_failed", p["f"])):
        if len(pr) >= 2:
            x = np.array([a for a, _ in pr]); y = np.array([b for _, b in pr]); x = x - x.mean(); y = y - y.mean(); sl[nm] = (float((x * y).sum()), float((x * x).sum()))
    for k, nm in (("g", "lag2_go"), ("s", "lag2_successful"), ("f", "lag2_failed")):
        if len(ev[k]) >= 2:
            x = np.array([a for a, _, _ in ev[k]]); y = np.array([b for _, b, _ in ev[k]]); x = x - x.mean(); y = y - y.mean(); sl[nm] = (float((x * y).sum()), float((x * x).sum()))
    return v, sl

def summarize(V, SL, rng):
    subs = sorted(V); n = len(subs); bi = rng.integers(0, n, (NB, n)); out = {}
    keys = sorted(set(k for s in subs for k in V[s]))
    for k in keys:
        idx = np.array([i for i, s in enumerate(subs) if k in V[s]]); x = np.array([V[subs[i]][k] for i in idx]); m = len(x)
        b = rng.integers(0, m, (NB, m)); B = x[b].mean(1)
        out[k] = dict(n=m, mean=r4(x.mean()), CI=[r4(np.quantile(B, .025)), r4(np.quantile(B, .975))], dz=r4(x.mean() / x.std(ddof=1)), share_positive=r4((x > 0).mean()))
    names = ["lag1_go", "lag1_failed", "lag2_go", "lag2_successful", "lag2_failed"]
    A = {nm: np.array([SL[s].get(nm, (0.0, 0.0)) for s in subs]) for nm in names}
    def sl(nm, ix): a = A[nm][ix]; return a[..., 0].sum(-1) / a[..., 1].sum(-1)
    est = {nm: sl(nm, np.arange(n)) for nm in names}; bs = {nm: sl(nm, bi) for nm in names}
    def cell(e, b): return dict(estimate=r4(e), CI=[r4(np.quantile(b, .025)), r4(np.quantile(b, .975))])
    out["slopes"] = {nm: cell(est[nm], bs[nm]) for nm in names}
    out["slopes"]["lag1_failed_minus_go"] = cell(est["lag1_failed"] - est["lag1_go"], bs["lag1_failed"] - bs["lag1_go"])
    out["slopes"]["lag2_successful_minus_go"] = cell(est["lag2_successful"] - est["lag2_go"], bs["lag2_successful"] - bs["lag2_go"])
    out["slopes"]["lag2_failed_minus_go"] = cell(est["lag2_failed"] - est["lag2_go"], bs["lag2_failed"] - bs["lag2_go"])
    return out

def counts(S):
    C = []
    for s, rows in S.items():
        ev = events(rows, counts=True); e2 = events(rows, k=2, counts=True); nst = sum(t[0] in "fs" for t in rows)
        pg = sum(1 for n in range(len(rows) - 1) if rows[n][0] == "g" and rows[n + 1][0] == "g"); pf = sum(1 for n in range(len(rows) - 1) if rows[n][0] == "f" and rows[n + 1][0] == "g")
        C.append(dict(trials=len(rows), go_correct=sum(t[0] == "g" for t in rows), other=sum(t[0] == "x" for t in rows), failed=sum(t[0] == "f" for t in rows), successful=sum(t[0] == "s" for t in rows),
                      p_respond=(sum(t[0] == "f" for t in rows) / nst if nst else None), f_k1=len(ev["f"]), s_k1=len(ev["s"]), g_k1=len(ev["g"]), f_k2=len(e2["f"]), s_k2=len(e2["s"]), go_pairs=pg, failed_pairs=pf,
                      f_repeat=sum(r for _, _, r in ev["f"]), s_repeat=sum(r for _, _, r in ev["s"])))
    d = pd.DataFrame(C)
    return dict(participants=len(C), median=d.median(numeric_only=True).round(2).to_dict(), minimum=d.min(numeric_only=True).to_dict(), maximum=d.max(numeric_only=True).to_dict(),
                eligible_double_difference=int(((d.f_k1 >= MIN_EVENTS) & (d.s_k1 >= MIN_EVENTS) & (d.g_k1 >= MIN_EVENTS)).sum()),
                eligible_residual=int(((d.go_pairs >= MIN_GO_PAIRS) & (d.failed_pairs >= MIN_F_PAIRS)).sum()), eligible_k2=int(((d.f_k2 >= MIN_EVENTS) & (d.s_k2 >= MIN_EVENTS)).sum()))

def run(folder, mode=None):
    if mode == "--counts": return dict(counts_no_rt=counts(load(folder, counts=True)))
    rng = np.random.default_rng(SEED); S = load(folder, rng=np.random.default_rng(1) if mode == "--synthetic" else None)
    V, SL = {}, {}
    for s, rows in S.items():
        v, sl = person(rows)
        nst = sum(t[0] in "fs" for t in rows); ngo = sum(t[0] == "g" for t in rows); nx = sum(t[0] == "x" for t in rows)
        if "failed_minus_successful" in v and nst and 0.25 <= sum(t[0] == "f" for t in rows) / nst <= 0.75 and ngo / max(1, ngo + nx) >= 0.6:
            v["restricted_failed_minus_successful"] = v["failed_minus_successful"]     # sensitivity: usable stop performance and go accuracy
        if "failed_minus_successful" in v or "residual_after_failed" in v: V[s], SL[s] = v, sl
    res = summarize(V, SL, rng)
    def lo(k): return res[k]["CI"][0]
    def hi(k): return res[k]["CI"][1]
    tests = dict(H18_supported=bool(lo("failed_minus_successful") > 0), H18_contradicted=bool(hi("failed_minus_successful") < 0),
                 H19_supported=bool(lo("residual_after_failed") > 0), H19_contradicted=bool(hi("residual_after_failed") < 0),
                 H20_supported=bool(res["slopes"]["lag1_failed"]["CI"][0] > 0 and res["slopes"]["lag1_failed"]["CI"][1] > 0.5 * res["slopes"]["lag1_go"]["estimate"]),
                 H20_set_point=bool(res["slopes"]["lag1_failed"]["CI"][1] < 0.5 * res["slopes"]["lag1_go"]["estimate"]),
                 H21_supported=bool(hi("pre_failed_minus_successful") < 0))
    return dict(synthetic=mode == "--synthetic", files=len(S), participants_with_values=len(V), results=res, tests=tests, persons={s: {k: r4(x) for k, x in V[s].items()} for s in sorted(V)})

if __name__ == "__main__":
    out = run(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
    json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "persons"}, indent=1))
