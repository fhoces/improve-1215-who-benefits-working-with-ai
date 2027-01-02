# Improvement report: who gains from working with AI, in Python from the raw exports

| | |
|---|---|
| Study | The ABC's of Who Benefits from Working with AI: Ability, Beliefs, and Calibration |
| Authors | Andrew Caplin, David J. Deming, Shangwen Li, Daniel J. Martin, Philip Marx, Ben Weidmann and Kadachi Jiada Ye, 2025 |
| Version used | Management Science, Articles in Advance, https://doi.org/10.1287/mnsc.2024.08994. NBER Working Paper 33021 (2024) gives the same main numbers |
| Census score before | 3 of 6: code and data are public, and the code needs Stata, a licensed program |
| Census score after | 6 of 6: the main result runs again with free software from the raw files; marks "our translation; raw files as the authors posted them" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 3.58 dollars at API list prices: 1.84 for the searches, the code and its checks and 1.74 for the second check and this repository |

## 1. Summary

The authors published their raw exports, their prepared data and their code, but the code runs only with a Stata licence. This improvement translates to Python the code from the raw exports of the 16 days of the experiment to Table 2, Figure 2 and Figure 3. The main result comes out as printed. AI narrows the spread of performance between participants from 5.84 to 3.86 points. If all judged their own ability correctly, it would narrow from 5.80 to 2.30.

## 2. What the authors published

- The replication package of the journal (https://services.informs.org/dataset/download.php?doi=mnsc.2024.08994). A person obtained it on 22 December 2026 through the journal's form, which allows its use only to verify the results of the paper. It was used here for nothing else. It holds the raw exports, two prepared data files, the Stata code, the tables and the figures.
- The article and the working paper. The NBER page links an appendix, which holds no data or code that we used.
- Searches on 12 December 2026 on Harvard Dataverse, Zenodo and GitHub found nothing for this title. The search at openICPSR did not answer, and the one at OSF was not completed.

## 3. What was improved

- **From the raw exports to the prepared data** (`code/tier2.py`). It joins the answers, the approval list, the image list and the page times of each day. It gives one row for each participant and image, applies the sample rules and scores the puzzles.
- **From the prepared data to the results** (`code/tier1.py`). It drops the rounds that ran out of time, marks the answers, and computes accuracy and calibration for each participant. Then it runs the regressions of Table 2, the effects of Figure 2 and the spreads of Figure 3.
- **The percentiles behind Figure 3.** In the authors' code the eight percentiles are computed and then typed by hand into the part that draws the figure. The same holds for the 12 numbers of Figure 2. Here a script computes them and passes them on.
- **The checks** (`code/run_all.py`, `code/targets.py`). The authors' numbers are read out of their files by script.

## 4. How it was checked

The model that made the translation ran these checks. `out/checks.txt` lists each one with its pair of numbers. The first part (from the prepared data) was run, compared and frozen before the second part (from the raw exports) was written.

- **Rule set before the first run.** The four spreads must round to 5.84, 3.86, 5.80 and 2.30. Result, from the raw exports: 5.842979, 3.855812, 5.797421 and 2.300728. Passed.
- **Counts.** 732 participants, 493 with AI and 239 without, 376 and 356 in the two sessions, 117,120 rounds, of which 275 ran out of time. All equal to the article.
- **The eight percentiles typed in the authors' code.** All equal at four decimals.
- **Table 2.** All 20 coefficients and 20 standard errors equal the authors' table and the printed table, at two decimals.
- **Figure 2.** All 12 numbers typed in the authors' code are equal at four decimals.
- **Measures of each participant.** Accuracy, confidence, net confidence and calibration in both blocks equal the authors' file for all 732 participants.
- **The data built from the raw exports.** All 117,120 rows and 23 columns equal the file that the authors' code for this step saves (numbers compared in single precision).
- **The prepared file that the authors' analysis starts from.** 18 of 23 columns are equal in every cell. Five background columns are not, and these five checks are reported as failed. In ethnicity, country of birth, language and student status, the platform's code for expired data is a blank in the prepared file. Total time differs by less than 0.00001 minutes. The authors' two files differ from each other in the same way. Table 2, Figure 2 and Figure 3 use none of the five.
- **Tests that must fail.** Two wrong versions of the last step were run to show that the rule can say no: another percentile rule (the default of numpy), and calibration left as it is. Neither passes the rule. Their values are not printed here, because the journal's terms cover the calculations of the paper only.
- **Planted errors.** Eight errors were put in copies of the code, one at a time. Each one was caught, seven by the checks and one because the program stopped.
- **Clean copy.** A run from a new folder gave identical output files.
- **Second check.** Another agent (Claude Opus 5.6), which did not build the translation, first wrote its own version in R from the raw exports. It gave 732 participants and spreads of 5.8430, 3.8558, 5.7974 and 2.3007. It used only 32 of the raw files, the answers and the approval lists: page times, image lists and the AI's predictions do not enter the main result. It then ran the raw part of our code in a folder that held only the 80 raw csv files, with neither of the two prepared files, and the four spreads were the same. They were also the same without the five background columns. Of five more planted errors, the four that change the sample, the measures or the regression were caught. The fifth, the days read in the opposite order, changes no result.

## 5. What it does not do

- It does not collect data again, and it does not rebuild the predictions of the AI for the images. They are inputs in the package.
- It does not cover Figure 1 or the online appendix: the balance of the groups, the split by whether the AI was right, the correction for measurement error and the other measures of skill.
- It does not draw the figures. It computes the numbers in Figures 2 and 3.
- It does not judge the design of the experiment or the counterfactual.

## 6. Choices the paper does not state

The full list is in `out/choices.tsv`. The ones that matter:

- **Percentile rule.** The article does not name one. We use the rule of the Stata command in the authors' code. Another common rule moves two of the four spreads by 0.03 and 0.07.
- **Sample.** The rules are in the authors' code: the first day of each participant, not the third group of the experiment, approved by the platform, last page reached. 1,058 participants are both in the answers and in the platform's list. Without the third group they are 799. Of these, 732 are approved by the platform and reached the last page.
- **The third group.** The exports also hold a third treatment group (259 participants), which the authors' code leaves out. It is left out here in the same way.
- **The puzzle score in the regression of Figure 3.** The authors' code uses accuracy, calibration and the puzzle score, like column (4) of Table 2. Equation (3) as printed shows accuracy and calibration. Without the puzzle score the four spreads are 5.76, 3.72, 5.75 and 2.08.
- **An answer of exactly 50 percent** counts as half right, as in the authors' code. Counted as wrong, it gives 7.40, 4.11, 7.40 and 2.60.
- **Repeated rows.** The authors' code keeps the first of repeated rows in file order. We keep that order, but there are no repeated rows, so the order changes nothing.

## 7. How to get the data

This repository holds no data, no row of a participant and no file of the authors or the journal. A reader gets the package from the journal under the journal's own terms: https://services.informs.org/dataset/download.php?doi=mnsc.2024.08994. The page asks for a name, an organization, an email address and agreement to its conditions. The file is `mnsc.2024.08994.zip` (279 MB), sha256 f396cc837eea99239c5f215fb7f4b49092879fd6b5457f4ac7fd55eb229ed474. `inputs/SOURCES.tsv` lists the 86 files used, with their checksums.

The raw exports hold identifiers of participants from the survey platform. Keep them private. Our program prints and writes only counts and results over participants.

The right answers of the 14 puzzles are not in this repository either. The program reads them from the authors' `rawdata/main.do`. This was changed after the second check, and a new run gave the same results.

## 8. How to run it

Python 3.11 with numpy 1.26.4, pandas 2.2.3 and scipy 1.13.1. The run takes a few seconds. Unpack the package, then from the folder `improved/`:

    python3 code/run_all.py <folder of the package, the one that holds data/ and rawdata/>

The command prints the checks and writes the results to `out`. It stops with a message if a file is missing. Five lines say FAIL: they are the five background columns described in section 4. The exit code is still 0, because these five do not count for it. This exception was added after the first run from the raw exports, when the five lines had failed. Any other failed check gives exit code 1. With `--tier1-only` the program starts from the prepared data and skips the raw exports.

## 9. Files

- `code/run_all.py`: runs everything and makes the checks. `code/tier2.py`: raw exports to data. `code/tier1.py`: data to results. `code/stata_like.py`: percentiles, regression and single precision as in Stata. `code/targets.py`: reads the authors' numbers from their files.
- `test/printed.tsv` and `test/printed_table2.tsv`: the numbers as printed in the article. `test/planted.sh`: the clean copy and the planted errors.
- `inputs/SOURCES.tsv`: files, address and checksums.
- `log/frozen.txt`: what was fixed before the first run. `log/tier1_frozen.txt`: the first part, frozen before the second. `log/tier1_first_run.txt` and `log/tier2_first_run.txt`: the first runs. `log/clean_copy_and_planted.txt`: the tests with copies.
- `out/checks.txt`: every check with its pair of numbers. `out/checks_tier1.txt`: the checks of the first part alone, as frozen.
- `out/tier1_*.tsv` and `out/tier2_*.tsv`: Table 2, Figure 2 and Figure 3 from the prepared data and from the raw exports. `out/tier2_counts.tsv`: how the sample is reached. `out/choices.tsv`: the choices.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
