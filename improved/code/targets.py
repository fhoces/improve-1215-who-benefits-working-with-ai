"""Reads the authors' own numbers out of their files, so that no target from the package is typed in here."""
import csv
import re


def typed_in_do(path):
    """The numbers typed by hand for Figure 2 (mean, low, high) and Figure 3 (25th and 75th percentile)."""
    txt = open(path, encoding="utf-8", errors="replace").read()
    blocks = re.findall(r"^input str20 grp float\(([^)]*)\)\s*\n(.*?)^end", txt, re.S | re.M)
    out = {}
    for names, body in blocks:
        out[names] = {re.match(r'\s*"([^"]*)"', l).group(1): l.split('"')[2].split() for l in body.splitlines() if l.strip()}
    return out["mean lb ub"], out["q25 q75"]


def reg_table(path):
    """Table 2 as exported by the authors: (column, variable) -> (coefficient, error), as text."""
    rows = [[c.lstrip("=").strip('"') for c in r] for r in csv.reader(open(path), quoting=csv.QUOTE_NONE)]
    out, n = {}, {}
    for i, r in enumerate(rows):
        if len(r) == 5 and r[0] == "N":
            n = {k: r[k] for k in range(1, 5)}
        elif len(r) == 5 and r[0]:
            for k in range(1, 5):
                if r[k]:
                    out[(k, r[0])] = (r[k], rows[i + 1][k].strip("()"))
    return out, n
