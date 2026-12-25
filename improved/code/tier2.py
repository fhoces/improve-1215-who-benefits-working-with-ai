"""Tier 2: from the raw exports of the 16 days of the experiment to one row for each participant and image.
Translation of rawdata/main.do. The exports hold identifiers of the survey platform: nothing here prints a value."""
import csv
import os
import re

import numpy as np
import pandas as pd

DAYS = [("session1", 1, 2023, 12, d, "pre_run_round3.csv") for d in (4, 6, 7, 8, 9, 10, 11, 12, 13, 14)] + \
       [("session2", 2, 2024, 1, d, "pre_run_round5.csv") for d in (13, 14, 15, 16, 17, 18)]
KEY_FILE = "rawdata/main.do"      # the right answers of the 14 puzzles are read from the authors' program and are not repeated here
LAST_PAGE = "5286"      # position of the last page: the participant finished
ROUNDS = range(1, 161)
RENAME = {"Status": "status", "Time taken": "time_total", "Age": "age", "Sex": "sex", "Ethnicity simplified": "ethnicity",
          "Country of birth": "country_of_birth", "Country of residence": "country_of_residence", "Nationality": "nationality",
          "Language": "language", "Student status": "status_student", "Employment status": "status_employment"}

# Background columns where the authors' two saved files differ from each other. The main tables and figures do not use them.
KNOWN = ["time_total", "ethnicity", "country_of_birth", "language", "status_student"]


def puzzle_key(inp):
    """the right answer of each puzzle, from the line of the authors' program that makes the score"""
    found = re.findall(r'playerpuzzle(\d+)\s*==\s*"(\w+)"', open(os.path.join(inp, KEY_FILE), encoding="utf-8", errors="replace").read())
    if sorted(int(j) for j, _ in found) != list(range(1, 15)):
        raise ValueError("the 14 right answers of the puzzles were not found in " + KEY_FILE)
    return [k for _, k in sorted(found, key=lambda f: int(f[0]))]


def folder(day):
    s, _, _, month, d, _ = day
    return f"rawdata/{s}/{'Dec' if month == 12 else 'Jan'}{d:02d}/raw/"


def files(day):
    _, _, y, m, d, meta = day
    iso = f"{y}-{m:02d}-{d:02d}"
    return {"approvals": folder(day) + f"prolific_export_{iso}.csv", "answers": folder(day) + f"all_apps_wide_{iso}.csv",
            "images": folder(day) + meta, "pages": folder(day) + "PageTimes_age_task.csv", "pages_raw": folder(day) + f"PageTimes-{iso}.csv"}


def needed():
    return [f for day in DAYS for f in files(day).values()] + ["rawdata/data_cleaned.dta", KEY_FILE]


def text(path):
    """All columns as text; a blank stays a blank; a byte-order mark is removed."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8-sig")


def number(s, force=False):
    """'destring': blank becomes missing. Without force any other text is an error."""
    x = pd.to_numeric(s.str.strip().replace("", np.nan), errors="coerce")
    if not force and (x.isna() & (s.str.strip() != "")).any():
        raise ValueError("text in a column of numbers")
    return x


def seconds(pages):
    """Seconds on each page: the difference between the clock of a page and of the page before, for each participant."""
    t = pages["epoch_time_completed"].astype("int64")
    return t.groupby(pages["participant_code"]).diff()


def one_day(inp, day, n):
    f = {k: os.path.join(inp, v) for k, v in files(day).items()}
    ap = text(f["approvals"])
    a = text(f["answers"])
    n["rows of the exports"] += len(a)
    a = a[a["participant.label"] != ""]
    n["rows with a participant"] += len(a)
    if ap["Participant id"].duplicated().any() or a["participant.label"].duplicated().any() or a["participant.code"].duplicated().any():
        raise ValueError("a participant twice in one day")
    a = a.merge(ap[["Participant id"] + list(RENAME)], left_on="participant.label", right_on="Participant id", how="inner")
    n["participants in both exports"] += len(a)

    # order of the images: a text with 160 numbers for each participant
    order = a["participant.img_order"].str.replace(r"[^0-9,]", "", regex=True).str.split(",")
    if (order.str.len() != 160).any():
        n["participants without 160 images in the order"] += int((order.str.len() != 160).sum())
    keep = ["participant.code", "participant.label", "participant._index_in_pages", "participant.payoff", "participant.treat_gp"] + list(RENAME)
    puzzle = [f"age_task.160.player.puzzle{j}" for j in range(1, 15)]
    base = a[keep].rename(columns=RENAME)
    base["iq"] = sum((a[p] == k).astype(int) for p, k in zip(puzzle, puzzle_key(inp)))
    long = []
    for r in ROUNDS:
        x = base.copy()
        x["round"] = r
        x["prob"] = a[f"age_task.{r}.player.prob"]
        x["order"] = order.str[r - 1]
        long.append(x)
    d = pd.concat(long, ignore_index=True)
    d["order"] = number(d["order"].fillna(""))
    d["block"] = np.ceil(d["round"] / 20).astype(int)
    d["control_block"] = d["block"].isin([1, 4, 6, 7]).astype(int)

    im = text(f["images"])
    im["control_block"] = np.where(im["number"].str.contains("treatment"), 0, np.where(im["number"].str.contains("control"), 1, -1))
    im["order"] = im["number"].str.extract(r"([0-9]+)")[0].astype(float)
    d = d.merge(im[["control_block", "order", "image_name", "machine_prob"]], on=["control_block", "order"], how="left", validate="m:1")

    pages = text(f["pages"])
    raw = text(f["pages_raw"])
    s = seconds(raw)
    shipped = number(pages["seconds_on_page"])
    same = len(raw) == len(pages) and bool((raw["participant_code"] == pages["participant_code"]).all())
    n["page rows"] += len(raw)
    n["page rows where our seconds differ from the authors'"] += int((s.fillna(-1).to_numpy() != shipped.fillna(-1).to_numpy()).sum()) if same else len(raw)
    pages = pages.assign(time_response=s if same else shipped)
    pages = pages[pages["page_name"] == "Main"]
    pages = pages.assign(round=number(pages["round_number"]))[["participant_code", "round", "time_response"]]
    d = d.merge(pages, left_on=["participant.code", "round"], right_on=["participant_code", "round"], how="left", validate="m:1")
    d["session"], d["date"] = day[1], pd.Timestamp(day[2], day[3], day[4])
    return d


def build(inp):
    keys = ["rows of the exports", "rows with a participant", "participants in both exports", "participants without 160 images in the order",
            "page rows", "page rows where our seconds differ from the authors'"]
    n = dict.fromkeys(keys, 0)
    # each new day goes on top of the days before, as 'append' does in the authors' code
    d = pd.concat([one_day(inp, day, n) for day in DAYS][::-1], ignore_index=True)
    people = lambda x: x["participant.code"].nunique()   # noqa: E731
    d = d[d["date"] == d.groupby("participant.label")["date"].transform("min")]
    n["participants, first day only"] = people(d)
    before = len(d)
    d = d.drop_duplicates(["participant.code", "round"], keep="first")
    n["repeated rows dropped"] = before - len(d)
    d = d[d["participant.treat_gp"] != "3"]
    n["participants after leaving out group 3"] = people(d)
    d = d[d["status"] == "APPROVED"]
    d = d[d["participant._index_in_pages"] == LAST_PAGE]
    n["participants approved by the platform who reached the last page"] = people(d)
    n["rows in the end"] = len(d)

    g = number(d["participant.treat_gp"])
    if not g.isin([0, 1, 2]).all():
        n["participants with another group code"] = int(d.loc[~g.isin([0, 1, 2]), "participant.code"].nunique())
    o = pd.DataFrame({"subject": d["participant.code"], "round": d["round"], "block": d["block"]})
    o["prob"] = number(d["prob"], force=True) / 100
    o["prob_ai"] = number(d["machine_prob"].fillna(""), force=True)
    n["images without a number"] = int(d["order"].isna().sum())
    o["truth"] = np.where(d["order"] < 40, 0, 1)
    o["time_response"] = d["time_response"]
    o["image"] = d["image_name"]
    o["image_treat"] = 1 - d["control_block"]
    o["subject_treat"] = g.replace(2, 0)
    o["time_total"] = number(d["time_total"], force=True) / 60
    o["iq"] = d["iq"]
    o["bonus"] = number(d["participant.payoff"], force=True)
    o["age"] = number(d["age"], force=True)
    for v in ["sex", "ethnicity", "country_of_birth", "country_of_residence", "nationality", "language", "status_student", "status_employment"]:
        o[v] = d[v]
    o["status_employment"] = o["status_employment"].replace("DATA_EXPIRED", "")
    o["session"] = d["session"]
    return o.reset_index(drop=True), list(n.items())


def compare(ck, ours, counts, prepared, inp):
    """Cell by cell against the two files the authors saved. Only the number of cells that differ is reported."""
    c = dict(counts)
    ck.note("TIER 2: from the raw exports to the prepared file")
    ck.add("participants", ours["subject"].nunique(), 732, ours["subject"].nunique() == 732)
    ck.add("seconds on each page, computed from the page clock, against the authors' files: rows that differ",
           c["page rows where our seconds differ from the authors'"], 0, c["page rows where our seconds differ from the authors'"] == 0)
    cleaned = pd.read_stata(os.path.join(inp, "rawdata", "data_cleaned.dta"), convert_categoricals=False)
    for name, t in [("rawdata/data_cleaned.dta", cleaned), ("data/experiment_raw.dta", prepared)]:
        m = ours.merge(t, on=["subject", "round"], how="outer", suffixes=("", "_t"), indicator=True)
        both = int((m["_merge"] == "both").sum())
        ck.add(f"{name}: rows in both", both, len(t), both == len(t) == len(ours) == len(m))
        ck.add(f"{name}: same columns", ours.shape[1], t.shape[1], set(ours.columns) == set(t.columns))
        for v in [x for x in ours.columns if x not in ("subject", "round")]:
            a, b = m[v], m[v + "_t"]
            if v == "image" or a.dtype == object:
                diff = a.fillna("") != b.fillna("")
            else:
                a, b = a.astype(float).astype(np.float32), b.astype(float).astype(np.float32)
                diff = ~((a == b) | (a.isna() & b.isna()))
            known = name == "data/experiment_raw.dta" and v in KNOWN
            ck.add(f"{name}: {v}, cells that differ", int(diff.sum()), 0, not diff.any(), known)
            if known and v == "time_total":
                big = float((a.astype(float) - b.astype(float)).abs().max())
                ck.add(f"{name}: {v}, largest difference in minutes", f"{big:.1e}", "0 (limit 1.0e-05)", big <= 1e-5)
            elif known:
                left = int((a.fillna("").replace("DATA_EXPIRED", "") != b.fillna("")).sum())
                ck.add(f"{name}: {v}, cells that differ once DATA_EXPIRED is a blank", left, 0, left == 0)
