# No Best Model, Only Best Matches — replication package (revision R1)

Replication package for *No Best Model, Only Best Matches: An fsQCA of container port governance and resilience to shocks* (fsQCA; 22 container ports; COVID-19 and Red Sea windows). Manuscript under review at *Research in Transportation Business & Management*, VSI "Port Governance – Reloaded".

**Version 1.2.0 (January 2027)** completes the package that was promised in the submitted manuscript and corrects four coding/analysis items disclosed in the revision (Gdańsk C5, codebook K18; directional expectations for fragility, K19; measurement windows, K22 — the submitted text misstated the windows actually used; the Mersin Red Sea cell, K24 — a pre-existing 2023 decline measured against the 2022 base was reported as Red Sea fragility; see `data/snapshots/README.md` and codebook §B.7–B.9). Version 1.1.0 (July 2026) contained the codebook, four pilot coding sheets, one data snapshot and the analysis script only.

## Contents

```
codebook/
  codebook_v2.9_EN.md          locked coding rules (English edition of v2.6 used for all coding) + revision entries K17–K24
  codebook_v2.6_TR.md          original Turkish working version (July 2026), kept for audit
coding_sheets/
  <port>.md                    22 case coding sheets: every cell with value, source, date, one-line rationale
  exposure_coding.md           remote conditions E_C, E_R: indicators D, Q, Z per port, with sources
  TR_originals/                Turkish working files (July 2026), kept for audit
data/
  conditions_and_raw_outcomes_v4.csv   22 x (C1..C5 as coded, pre tie-break) + trough depth and half-life per shock (A1 windows K22 + K24) — PRIMARY
  conditions_and_raw_outcomes_v3.csv   A1 windows without K24 (audit); v2 = outcome cells of the submitted version (de facto windows)
  window_variants/             outcome tables under alternative windows (J0 de facto, A2-A5, F1-F3), with/without K24, and the Nov 2026 re-pull
  snapshots/july2026/          frozen IMF PortWatch daily series behind Table 4.1 (44 files, SHA-256 register; see snapshots/README.md)
  exposure/                    OxCGRT snapshot note, UN Comtrade raw JSON (154 queries, checksummed), derived tables
src/
  art41_outcome.py             outcome engine v5.3 (snapshot-first; YoY same-ISO-week ratio, 4-week rolling mean; K22 windows, K24 rule)
  outcome_rules.py             shared metric rules (K22/K23/K24) used by july_variants.py and nov_vintage.py
  july_variants.py, grid.py, july_repro.py, nov_vintage.py   window reconstruction and window/vintage sensitivity (K22, K23)
  run_all_snapshots.py         batch runner for 22 ports x 2 shocks (Shanghai = port1188 + port2027)
  e_covid.py, fetch_comtrade.py, compute_Q.py   exposure indicators
  ART41_R1_analysis.R          complete fsQCA analysis: calibration, necessity, sufficiency, robustness, two-step
results/                       outputs of ART41_R1_analysis.R and of the outcome engine
  outcome_logs/                44 runs of the outcome engine (log, metrics JSON, weekly CSV); index.csv lists port and input file
docs/                          exposure pre-registration (rules fixed before data retrieval); design document and two pilot notes (Turkish working files, July 2026, kept for audit)
```

## Reproduce

```bash
# outcome metrics from frozen snapshots (deterministic)
python3 src/art41_outcome.py --portid Rotterdam --shock S1 --snapshot data/snapshots/july2026/Rotterdam_COVID.csv
# full fsQCA analysis (R 4.3.3, QCA 3.25, admisc 0.41)
Rscript src/ART41_R1_analysis.R
# Supplementary S1 tables, figures 1-5 and graphical abstract
Rscript src/export_S1.R && python3 src/build_S1.py
python3 src/make_figure_workflow.py && python3 src/make_figure2_map.py && python3 src/make_figure_method.py && python3 src/make_figures.py && python3 src/make_graphical_abstract.py results/figures
```

## Notes on provenance

- Governance conditions were coded as of end-2019 by a single coder under the locked codebook; the coding sheets record the source for every cell. The replication of the July 2026 PortWatch pulls in November 2026 is documented in `data/snapshots/README.md`, including any differences caused by PortWatch's retroactive revisions.
- The exposure conditions were added at revision; their rules were fixed and archived (`docs/exposure_rules_v1.md`) before any data were retrieved, and the two subsequent amendments (anchor source; Z definition) are logged with their reasons in the codebook (K17a, K17c). On 1 January 2027 the Turkish summary at the top of that file was removed, and the Turkish marker word at its three decision points was translated. Rules and numbers are unchanged.
- The run logs in `results/outcome_logs/` were produced on 1 January 2027 from the 44 frozen series with an English-language copy of `src/art41_outcome.py`; the calculations are the same. `src/art41_outcome.py` itself gives the same values in all 44 runs. Depth and half-life match `data/conditions_and_raw_outcomes_v4.csv`; the logs give depth to two decimals and the data file to one.
- **Coder line.** The coder line of 18 coding sheets reads "author, with AI coding assistance; author sign-off". The Turkish working files of six of these ports (Busan, Colombo, Jebel Ali, Port Klang, Shanghai, and Singapore) name an AI assistant as coder, with the author's approval. The codebook mentions a "coding assistant", and its Turkish versions count the assistant among the coders. Correction by the author, 1 January 2027: the AI tool named in these records was used to find sources and check references. The author assigned every score.

## Reading notes

The codebook, the coding sheets, and the exposure files are dated records, and some entries describe an earlier state. For the points below, the manuscript and the result files give the final state.

1. **Rotterdam, C4a.** The coding sheet counts the 2004 corporatization as the one reform, although the fixed window starts in 2005. Without it, C4 would be 0.55 instead of 0.33. Three of the four terms in Table 4.3 would keep their baseline values, among them the four-port pandemic path (0.844 / 0.731) and the Durban path (0.990 / 0.964). The fourth, the Hamburg–Antwerp–Vancouver term, would become C1·C2·C3·C5 (0.841 / 0.729) and would also cover Los Angeles.
2. **COVID-19 window.** Codebook C.1 and `docs/exposure_rules_v1.md` name 2020Q1 to 2021Q4, the window stated in the first submission. The final window is 1 January to 30 September 2020 (rule K22, codebook B.7; manuscript Section 3.5).
3. **PRI threshold.** Codebook C.3 and `docs/exposure_rules_v1.md` give 0.75 "as in the main analysis". The main analysis uses a consistency of 0.80 and a PRI of 0.70 (manuscript Section 3.6). The results for exposure alone, 0.617 / 0.455 and 0.672 / 0.497, are below all of these values.
4. **Windows of the first submission.** Codebook B.7, `data/snapshots/README.md`, Supplementary S1.6, and a comment in `src/art41_outcome.py` credit `src/grid.py` with finding these windows. The candidate dates stored in that script do not include the two start dates, 24 February 2020 and 26 November 2023. Its best match is 41 of the 44 entries of the July register for COVID-19 and 39 of 44 for the Red Sea. The windows themselves are tested in `src/july_variants.py` (variant `J0_exact`), which reproduces all 44 values of the first submission. For the Red Sea, every end date from 19 August to 29 September 2024 gives the same 22 values.
5. **Anchors for pandemic exposure.** `docs/exposure_rules_v1.md` and `src/e_covid.py` contain the first anchors (70 / 55 / 40). They placed all 22 ports above the crossover and were replaced by percentiles of the world distribution (75.67 / 60.49 / 41.48; rule K17a). The stored tables use the final anchors. With these values, `calib()` in `src/e_covid.py` returns the stored membership of all 22 ports.
6. **Trade share Q for New York.** The exposure sheet and a comment in `src/ART41_R1_analysis.R` list this value as pending and call the results identical at 0.40 and 0.70. Q was not computed for the New York customs district. `data/exposure/exposure_table.csv` leaves the cell empty, and the R script sets E_R to 0.40. Supplementary S1.8 gives the exact test: consistency and PRI change from 0.672 / 0.497 to 0.660 / 0.480, and one resilient port joins the exposed group (manuscript Sections 3.7 and 4.6).
7. **Lane indicator D.** The exposure sheet lists a check against a named service for each port as pending. The check was not carried out (manuscript Section 5.7).
8. **Test–retest.** Codebook D.1 plans this check. It was not carried out (manuscript Section 3.4).
9. **Planned checks without output.** This repository holds no output for three checks named in the codebook, and the manuscript does not report them: pandemic exposure from sub-national stringency series (C.1), C4c recoded with a 2019–2023 window for the Red Sea shock (Note #7), and consistency thresholds of 0.75 and 0.85 (D.3).
10. **Source checks.** Some coding sheets contain source checks of 3 November 2026 marked "flagged for author review". Each of these entries states that the score does not change. The recalculation of C4b that the Santos sheet calls pending is recorded in the entry below it (K21), which confirms the score of 0.33.
11. **Cross-references.** Some sheets cite the record of rule K14 as Section F of the codebook; in v2.9 it is Section G. The records cite manuscript sections by the numbering of earlier drafts. The choice of container calls is now in Section 3.5. The exposure rules and the note on transshipment hubs are in Section 3.7.
12. **Software and inputs.** Codebook D names the R package SetMethods. The revised analysis does not use it; only the July script in `src/archive/` loads it. The partner lists behind Q are in `src/compute_Q.py`. The national averages of the 185 countries are not stored; codebook C.1 gives the percentiles taken from them. "Script v5" in the sheets is the version of July 2026. Release v1.0.0 contains its state of 7 July 2026, which uses the windows stated in the first submission and does not reproduce the July table. The script that produced that table was not archived (codebook B.7). The final version is v5.3.
13. **Label K23.** Comments in `src/july_variants.py` and `src/outcome_rules.py` use the label K23 for the holiday mask, which applies only to variants A2 and F2. Rule K23 is the data-anomaly mask (codebook B.8).

## Licence

Code: MIT. Data, codebook and coding sheets: CC-BY-4.0.
