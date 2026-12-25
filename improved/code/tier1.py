"""Tier 1: from the prepared answers (one row for each participant and image) to Table 2, Figure 2 and Figure 3.
Translation of data_clean_augment.do, of the first part of compute_skills in programs.do, and of analysis_primary.do."""
import numpy as np
import pandas as pd
from scipy import stats

from stata_like import f32, ols_robust, percentile

SKILLS = ["acc", "conf", "net_conf", "cal"]


def clean(raw):
    """Drop rounds that ran out of time (coded below 0) and mark correct answers."""
    info = {"participants": raw["subject"].nunique(), "rows": len(raw),
            "timed_out": int((raw["prob"] < 0).sum()),
            "missing_prob": int(raw["prob"].isna().sum()), "missing_truth": int(raw["truth"].isna().sum())}
    d = raw[~(raw["prob"] < 0)].copy()
    d["prob"] = f32(d["prob"])
    info["rows_kept"] = len(d)
    p, t = d["prob"].astype(float), d["truth"].astype(float)
    d["correct"] = np.where((p - t).abs() < 0.5, 1.0, np.where(p == 0.5, 0.5, 0.0))
    return d, info


def skills(d):
    """Accuracy, confidence, net confidence and calibration, for each participant and block; then one row for each participant."""
    p = d["prob"].astype(float)
    d = d.assign(prob_conf=f32(np.maximum(p, f32(1 - p))).astype(float))
    g = d.groupby(["subject", "image_treat"], sort=True)
    m = g.agg(acc=("correct", "mean"), conf=("prob_conf", "mean"), iq=("iq", "first"),
              session=("session", "first"), subject_treat=("subject_treat", "first")).reset_index()
    for v in ["iq", "session", "subject_treat"]:
        if (d.groupby("subject")[v].nunique(dropna=False) > 1).any():
            raise ValueError(v + " is not constant within a participant")
    m["acc"], m["conf"] = f32(m["acc"]), f32(m["conf"])
    m["net_conf"] = f32(m["conf"].astype(float) - m["acc"].astype(float))
    m["cal"] = -m["net_conf"].abs()
    w = m.pivot(index="subject", columns="image_treat", values=SKILLS)
    w.columns = [f"{a}{int(b)}" for a, b in w.columns]
    one = m.drop_duplicates("subject").set_index("subject")[["iq", "session", "subject_treat"]]
    w = one.join(w).reset_index()
    if w.isna().any().any():
        raise ValueError("a participant lacks one block or one variable")
    for v in ["acc0", "cal0", "iq"]:
        gs = w.groupby("session")[v]
        mean = f32(gs.transform(lambda s: s.astype(float).mean())).astype(float)
        sd = f32(gs.transform(lambda s: s.astype(float).std(ddof=1))).astype(float)
        w[v + "_scale"] = f32((w[v].astype(float) - mean) / sd)
    return w


def design(w, names, treat):
    cols, lab = [], []
    if treat is not None:
        cols.append(treat); lab.append("subject_treat")
    for v in names:
        x = w[v].to_numpy(float)
        cols += [x, f32(x * treat).astype(float)]
        lab += [v, v + "_treat"]
    cols.append(np.ones(len(w))); lab.append("_cons")
    return np.column_stack(cols), lab


def table2(w):
    y = f32(100 * w["acc1"].astype(float))
    t = w["subject_treat"].to_numpy(float)
    rows, fits = [], {}
    for col, names in enumerate([[], ["acc0_scale"], ["acc0_scale", "cal0_scale"],
                                 ["acc0_scale", "cal0_scale", "iq_scale"]], 1):
        X, lab = design(w, names, t)
        b, V, df = ols_robust(y, X)
        fits[col] = (b, V, df, lab)
        rows += [(col, l, b[i], np.sqrt(V[i, i]), len(w)) for i, l in enumerate(lab)]
    return pd.DataFrame(rows, columns=["column", "variable", "coef", "se", "n"]), fits


def figure2(fits):
    """Effect of AI at one standard deviation above or below the mean, with 95% intervals (column 3 of Table 2)."""
    b, V, df, lab = fits[3]
    out = []
    for name, a, c in [("-A,+C", -1, 1), ("-A,-C", -1, -1), ("+A,+C", 1, 1), ("+A,-C", 1, -1)]:
        r = np.zeros(len(b))
        r[lab.index("subject_treat")] = 1
        r[lab.index("acc0_scale_treat")] = a
        r[lab.index("cal0_scale_treat")] = c
        est, se = r @ b, np.sqrt(r @ V @ r)
        h = stats.t.ppf(0.975, df) * se
        out.append((name, est, est - h, est + h))
    return pd.DataFrame(out, columns=["group", "mean", "lb", "ub"])


def figure3(w, rule=percentile, counterfactual_cal=0.0):
    """Spread between the 25th and 75th percentile of predicted accuracy, as people are and with calibration set to 0.
    counterfactual_cal=None leaves calibration as it is (a test that must fail)."""
    y = f32(100 * w["acc1"].astype(float))
    t = w["subject_treat"].to_numpy(float)
    a = f32(100 * w["acc0"].astype(float)).astype(float)
    c = f32(100 * w["cal0"].astype(float)).astype(float)
    q = w["iq"].to_numpy(float)

    def X(cal):
        return np.column_stack([a, t, a * t, cal, cal * t, q, q * t, np.ones(len(w))])
    b, _, _ = ols_robust(y, X(c))
    c0 = c if counterfactual_cal is None else np.full(len(w), counterfactual_cal)
    out = []
    for name, cal in [("Actual", c), ("Calibrated", c0)]:
        hat = f32(X(cal) @ b)
        for k, lab in [(0, "Without AI"), (1, "With AI")]:
            q25, q75 = rule(hat[t == k], 25), rule(hat[t == k], 75)
            out.append((f"{name}, {lab}", int((t == k).sum()), q25, q75, q75 - q25))
    return pd.DataFrame(out, columns=["case", "n", "q25", "q75", "spread"])


def run(raw):
    d, info = clean(raw)
    w = skills(d)
    t2, fits = table2(w)
    return {"info": info, "skills": w, "table2": t2, "figure2": figure2(fits), "figure3": figure3(w)}
