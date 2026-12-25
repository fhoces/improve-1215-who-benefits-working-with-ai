# The improvement

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: the one command, `python3 code/run_all.py <folder of the package>`. `code/tier2.py`: from the raw exports to the data.
  `code/tier1.py`: from the data to Table 2, Figure 2 and Figure 3. `code/stata_like.py`: percentiles, regression and single precision as in
  Stata. `code/targets.py`: reads the authors' numbers from their files.
- `test/`: the numbers as printed in the article, and the script for the clean copy and the planted errors.
- `inputs/SOURCES.tsv`: the files used, with the address of the package and checksums. The files themselves are not here.
- `log/`: what was fixed before the first run, the first runs, and the planted errors.
- `out/`: the checks, the choices, how the sample is reached, and the results from the prepared data (`tier1`) and from the raw exports (`tier2`).
