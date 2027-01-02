"""Usage: python3 code/run_all.py <folder of the authors' package> [--tier1-only]
Runs everything, compares with the authors' own numbers and writes the results to out/.
No row and no identifier of a participant is printed or written."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np   # noqa: E402
import pandas as pd  # noqa: E402

import targets       # noqa: E402
import tier1         # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")


class Checks:
    def __init__(self):
        self.lines, self.failed, self.known = [], 0, 0

    def add(self, name, ours, theirs, ok, known=False):
        """known=True: a difference explained in the report. It is shown as FAIL and does not change the exit code."""
        self.failed += not ok
        self.known += (not ok) and known
        self.lines.append(f"{'PASS' if ok else 'FAIL'}\t{name}\tours {ours}\ttheirs {theirs}")

    def note(self, text):
        self.lines.append("\n" + text)


def same_digits(x, text, d):
    return f"{x:.{d}f}" == f"{float(text):.{d}f}"


def check_tier(ck, r, inp, printed, tag):
    f3 = r["figure3"].set_index("case")
    ck.note(f"{tag}: main number, Figure 3 as printed (rule set before the first run)")
    for _, p in printed[printed.what == "spread"].iterrows():
        x = f3.loc[p.case, "spread"]
        ck.add(f"spread, {p.case}", f"{x:.6f}", p.value, f"{x:.2f}" == p.value)
    w, i = r["skills"], r["info"]
    ours = {"participants": len(w), "first session": int((w.session == 1).sum()), "second session": int((w.session == 2).sum()),
            "with AI": int((w.subject_treat == 1).sum()), "without AI": int((w.subject_treat == 0).sum()),
            "timed_out": i["timed_out"], "rows": i["rows"], "rows_kept": i["rows_kept"]}
    ck.note(f"{tag}: counts as printed")
    for _, p in printed[printed.what == "count"].iterrows():
        ck.add(p.case, ours[p.case], p.value, ours[p.case] == int(p.value))
    ck.add("answers or images with a missing value", i["missing_prob"] + i["missing_truth"], 0, i["missing_prob"] + i["missing_truth"] == 0)
    ck.note(f"{tag}: Table 2 as printed in the article, two decimals")
    pt = pd.read_csv(os.path.join(ROOT, "test", "printed_table2.tsv"), sep="\t", dtype=str)
    mine = {(str(a.column), a.variable): (f"{a.coef:.2f}", f"{a.se:.2f}") for a in r["table2"].itertuples()}
    theirs = {(a.column, a.variable): (a.coef, a.se) for a in pt.itertuples()}
    ok = sum(mine.get(k) == v for k, v in theirs.items())
    ck.add("coefficients with their errors", f"{ok} equal", f"{len(theirs)} printed", ok == len(theirs) == len(mine))
    fig2, fig3 = targets.typed_in_do(os.path.join(inp, "code", "analysis_primary.do"))
    ck.note(f"{tag}: the eight percentiles the authors typed in their code, at four decimals")
    for case, (a, b) in fig3.items():
        for lab, t in [("q25", a), ("q75", b)]:
            x = f3.loc[case, lab]
            ck.add(f"{lab}, {case}", f"{x:.6f}", t, same_digits(x, t, 4))
    ck.note(f"{tag}: Table 2, coefficients and errors against tables/reg_table.csv, two decimals")
    tab, n = targets.reg_table(os.path.join(inp, "tables", "reg_table.csv"))
    t2 = {(a.column, a.variable): a for a in r["table2"].itertuples()}
    ck.add("same cells in the table", len(t2), len(tab), set(t2) == set(tab))
    for key, (c, s) in tab.items():
        a = t2[key]
        ck.add(f"column {key[0]}, {key[1]}", f"{a.coef:.4f} ({a.se:.4f})", f"{c} ({s})", f"{a.coef:.2f}" == c and f"{a.se:.2f}" == s)
    for k, v in n.items():
        x = int(r["table2"].query("column == @k").n.iloc[0])
        ck.add(f"column {k}, observations", x, v, x == int(v))
    ck.note(f"{tag}: Figure 2, the 12 numbers the authors typed in their code, at four decimals")
    f2 = r["figure2"].set_index("group")
    for g, vals in fig2.items():
        for lab, t in zip(["mean", "lb", "ub"], vals):
            x = f2.loc[g, lab]
            ck.add(f"{lab}, {g}", f"{x:.6f}", t, same_digits(x, t, 4))
    s = pd.read_stata(os.path.join(inp, "data", "skills.dta"), convert_categoricals=False)
    m = w.merge(s, on="subject", suffixes=("", "_s"), how="outer", indicator=True)
    ck.note(f"{tag}: measures of each participant against data/skills.dta (largest difference over participants)")
    ck.add("participants in both files", int((m._merge == "both").sum()), len(s), bool((m._merge == "both").all()) and len(m) == len(s))
    for v in [a + b for b in "01" for a in tier1.SKILLS] + ["iq", "session", "subject_treat"]:
        dmax = (m[v].astype(float) - m[v + "_s"].astype(float)).abs().max()
        ck.add(v, f"largest difference {dmax:.1e}", "0 (limit 1.0e-06)", bool(dmax <= 1e-6))


def must_fail(ck, r, printed, tag):
    """Wrong versions of the last step. Each has to miss the printed numbers. Their values are not printed: the journal's terms
    cover the calculations of the paper, and these are others."""
    w = r["skills"]
    want = dict(printed[printed.what == "spread"][["case", "value"]].values)
    ck.note(f"{tag}: wrong versions that must miss the match rule (PASS means that the wrong version is caught)")
    for name, kw in [("percentile rule of numpy", {"rule": lambda x, p: float(np.percentile(np.asarray(x, float), p))}),
                     ("calibration left as it is", {"counterfactual_cal": None})]:
        f = tier1.figure3(w, **kw).set_index("case").spread
        got = {c: f"{f[c]:.2f}" for c in want}
        ck.add(name, "not shown", " ".join(want.values()), got != want)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not os.path.isdir(args[0]):
        sys.exit("Usage: python3 code/run_all.py <folder of the authors' package> [--tier1-only]")
    inp = args[0]
    need = ["data/experiment_raw.dta", "data/skills.dta", "tables/reg_table.csv", "code/analysis_primary.do"]
    if "--tier1-only" not in sys.argv:
        import tier2
        need += tier2.needed()
    missing = [f for f in need if not os.path.isfile(os.path.join(inp, f))]
    if missing:
        sys.exit("Missing input: " + ", ".join(missing[:5]) + (f" and {len(missing) - 5} more" if len(missing) > 5 else ""))
    os.makedirs(OUT, exist_ok=True)
    printed = pd.read_csv(os.path.join(ROOT, "test", "printed.tsv"), sep="\t", dtype=str)
    ck = Checks()
    prepared = pd.read_stata(os.path.join(inp, "data", "experiment_raw.dta"), convert_categoricals=False)
    res = {"tier1": tier1.run(prepared)}
    check_tier(ck, res["tier1"], inp, printed, "TIER 1 (from the prepared file)")
    must_fail(ck, res["tier1"], printed, "TIER 1")
    if "--tier1-only" not in sys.argv:
        raw, counts = tier2.build(inp)
        tier2.compare(ck, raw, counts, prepared, inp)
        res["tier2"] = tier1.run(raw)
        check_tier(ck, res["tier2"], inp, printed, "TIER 2 (from the raw exports)")
        must_fail(ck, res["tier2"], printed, "TIER 2")
        pd.DataFrame(counts, columns=["step", "count"]).to_csv(os.path.join(OUT, "tier2_counts.tsv"), sep="\t", index=False)
    for t, r in res.items():
        for k in ["table2", "figure2", "figure3"]:
            r[k].to_csv(os.path.join(OUT, f"{t}_{k}.tsv"), sep="\t", index=False, float_format="%.6f")
    name = "checks_tier1.txt" if "--tier1-only" in sys.argv else "checks.txt"
    total = sum(l.startswith(("PASS", "FAIL")) for l in ck.lines)
    ck.lines.append(f"\n{total - ck.failed} of {total} checks passed; {ck.known} known differences, explained in the report")
    text = "\n".join(ck.lines).lstrip("\n") + "\n"
    open(os.path.join(OUT, name), "w").write(text)
    print(text)
    return 1 if ck.failed > ck.known else 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception as e:  # the message of an error can hold a value of a participant, so only its kind and place are shown
        tb = e.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        places, t = [], e.__traceback__
        while t:
            if os.path.dirname(os.path.abspath(t.tb_frame.f_code.co_filename)) == HERE:
                places.append(f"{os.path.basename(t.tb_frame.f_code.co_filename)}:{t.tb_lineno}")
            t = t.tb_next
        sys.exit(f"Stopped: {type(e).__name__} at {' > '.join(places)}")
    sys.exit(code)
