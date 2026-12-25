# Improvement of "The ABC's of Who Benefits from Working with AI: Ability, Beliefs, and Calibration" (Caplin, Deming, Li, Martin, Marx, Weidmann and Ye)

Management Science, Articles in Advance, 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors published their raw
exports, their data and their code, but the code needs Stata. This work translates to Python the code from the raw exports of the experiment to
Table 2, Figure 2 and Figure 3. The four spreads of Figure 3 come out as printed: 5.84, 3.86, 5.80 and 2.30. Everything is in `improved/`.
It holds our code and our computed numbers. It holds no file of the authors or the journal, no data and no row of a participant.

## Where to get the original materials

- **The paper**: https://doi.org/10.1287/mnsc.2024.08994. Working paper: https://www.nber.org/papers/w33021.
- **The replication package**: https://services.informs.org/dataset/download.php?doi=mnsc.2024.08994. A reader gets it from the journal under the
  journal's own terms. The page asks for a name, an organization, an email address and agreement to its conditions. Read them first: they
  allow the use of the package only to verify the results of the paper. Files and checksums: `improved/inputs/SOURCES.tsv`.

The raw exports in the package hold identifiers of participants. Keep them private and do not add them to a copy of this repository.

## Running

Unpack the package outside this folder. Then, from the folder `improved/`:

```
python3 code/run_all.py <folder of the package, the one that holds data/ and rawdata/>
```

Python 3.11 with numpy, pandas and scipy. It takes a few seconds. Five checks say FAIL, as the report explains: five background columns differ
between the authors' own two prepared files. No result here uses them, and they do not change the exit code. That exception was made after
the first run from the raw exports. The result of every check is in `improved/out/checks.txt`.
