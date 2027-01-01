#!/usr/bin/env python3
"""Build Supplementary S1 (markdown -> docx via pandoc) from the repository's results.
Run from the repository root after ART41_R1_analysis.R and export_S1.R:  python3 src/build_S1.py OUT.md
The paper title printed under the heading is taken from the environment variable ART41_TITLE if it is set.
For the copy submitted to a double-anonymized review, set ART41_ANON=1: script names that contain the project code
are then replaced by neutral descriptions, so that the file does not point to the public repository."""
import pandas as pd, numpy as np, sys, os, importlib.util, warnings; warnings.filterwarnings("ignore")
PAPER_TITLE = os.environ.get("ART41_TITLE", "No Best Model, Only Best Matches: An fsQCA of container port governance and resilience to shocks")
OUT = sys.argv[1] if len(sys.argv) > 1 else "results/S1/Supplementary_S1.md"
ANON = os.environ.get("ART41_ANON", "") == "1"
SCRIPTS = ("scripts in `src/`: the fsQCA analysis script, `export_S1.R`, `july_variants.py`, `build_S1.py`" if ANON else
           "scripts `src/ART41_R1_analysis.R`, `src/export_S1.R`, `src/july_variants.py`, `src/build_S1.py`")
OUTCOME_CODE = ("the outcome script in `src/`" if ANON else "`src/art41_outcome.py`")
N = {"Rotterdam":"Rotterdam","Hamburg":"Hamburg","Antwerp":"Antwerp","Gdansk":"Gdańsk","Valencia":"Valencia","Piraeus":"Piraeus",
 "TangerMed":"Tanger Med","Mersin":"Mersin","Singapore":"Singapore","Shanghai":"Shanghai","Busan":"Busan","PortKlang":"Port Klang",
 "Colombo":"Colombo","JebelAli":"Jebel Ali","LA":"Los Angeles","NYNJ":"New York/NJ","Vancouver":"Vancouver","Santos":"Santos",
 "Cartagena":"Cartagena","Durban":"Durban","Lagos":"Lagos (Apapa)","Melbourne":"Melbourne"}
OUTN = {"Ycov":"resilience, COVID-19 window","Yred":"resilience, Red Sea window","Ycov_n":"fragility, COVID-19 window","Yred_n":"fragility, Red Sea window"}
def tilde(x): return str(x).replace("~", "\\~").replace("*", "·")
def names(cs):
    if not isinstance(cs, str): return ""
    return ", ".join(N.get(c.strip(), c.strip()) for c in cs.split(","))
def md(df, floatfmt=3):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f": df[c] = df[c].map(lambda v: "" if pd.isna(v) else f"{v:.{floatfmt}f}")
    # column widths for the Word version: pandoc reads them from the length of the dashes
    wid = [min(max([len(str(c))] + [len(str(v)) for v in df[c]]), 44) for c in df.columns]
    wid = [max(w, 6) for w in wid]
    # no column narrower than its longest header word (landscape Letter, 8.5 pt table text)
    tot = sum(wid)
    wid = [max(w, int(np.ceil((max(len(x) for x in str(c).split()) * 0.062 + 0.22) / 9.4 * tot))) for w, c in zip(wid, df.columns)]
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "".join("-" * w + "|" for w in wid) + "\n"
    return head + "".join("| " + " | ".join(map(str, r)) + " |\n" for r in df.values)
L = []; A = L.append
A("---\ntitle: \"Supplementary Material S1: Analysis details, robustness, and outcome measurement\"\n"
  "subtitle: \"" + PAPER_TITLE + "\"\n---\n")
A(("All tables are computed from the data and code of the replication package (codebook v2.9" if ANON else
   "All tables are generated from the replication package (codebook v2.9; `data/conditions_and_raw_outcomes_v4.csv`; " + SCRIPTS) + "). Notation: \\~X denotes the absence of condition X and · denotes logical AND. "
  "Thresholds throughout: raw consistency ≥ 0.80, PRI ≥ 0.70, frequency ≥ 1; twelve condition cells at exactly 0.50 recoded to 0.501. "
  "Rule numbers such as K22 and K24 refer to the dated rules of the codebook. "
  "Software: R 4.3.3, QCA 3.25, admisc 0.41; Python 3 (pandas).\n")

# S1.1 raw metrics
f = pd.read_csv("data/window_variants/cond_JUL_A1_acute_full.csv").set_index("port")
t = pd.DataFrame({"Port": [N[p] for p in f.index],
  "COVID-19 depth %": [("no decline" if v < 0 else f"{v:.1f}") for v in f.depth_cov], "COVID-19 half-life (wk)": f.hl_cov.values,
  "COVID-19 low point": [t if d >= 0 else "n/a" for t, d in zip(f.trough_cov, f.depth_cov)],
  "Red Sea depth %": [("no decline" if v < 0 else f"{v:.1f}") + (" ᵃ" if k else "") for v, k in zip(f.depth_red, f.k24_red)],
  "Red Sea half-life (wk)": f.hl_red.values, "Red Sea low point": [t if d >= 0 else "n/a" for t, d in zip(f.trough_red, f.depth_red)],
  "Ratio before the window (Red Sea)": f.pre_red.map(lambda v: f"{v:.2f}").values})
A("# S1.1 Raw outcome metrics\n\n**Table S1.1. Depth, half-life, and low-point week.** Container vessel calls, year-on-year ratio to the same ISO week of the reference year "
  "(2019 for the COVID-19 window; 2022 for the Red Sea window), four-week moving average. "
  "Windows: 1 Jan–30 Sep 2020 and 19 Nov 2023–18 Nov 2024 (codebook rule K22). Low point = Monday of the ISO week.\n\n" + md(t) +
  "\n*ᵃ Rule on earlier declines applied (codebook rule K24); values without the rule: Mersin 32.0% / 6 wk; Colombo 4.4% / 1 wk. Negative depths (no decline) enter the loss score as zero. "
  "Durban’s ratio before the window (2.74) reflects the October 2022 Transnet strike in the reference year; the rule does not apply because its low point falls in the eighth week of the window.*\n")
# Returns to 95% of the reference level: existing output of the outcome code (recovery_first_touch, recovery_sustained_4wk)
spec = importlib.util.spec_from_file_location("eng", "src/art41_outcome.py"); eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
def ret95(port, tag, sk):
    d = pd.read_csv(f"data/snapshots/july2026/{port}_{tag}.csv"); d["date"] = pd.to_datetime(d["date"], errors="coerce")
    sh = eng.SHOCKS[sk]; w = eng.add_yoy(eng.weekly(d), "portcalls_container", sh["yoy_ref_year"], [])
    m = eng.metrics_yoy(w, sh, "portcalls_container"); end = pd.Timestamp(sh["window"][1])
    def cell(x):
        if x["weeks_from_trough"] is None: return "not reached"
        return f"{x['weeks_from_trough']} ({x['week']})" + (" ᵇ" if pd.Timestamp(x["week"]) > end else "")
    return cell(m["recovery_first_touch"]), cell(m["recovery_sustained_4wk"])
r95 = [(N[p],) + ret95(p, "COVID", "S1") + ret95(p, "RedSea", "S2") for p in f.index]
A("\n**Returns to 95% of the reference level.** Weeks from the low point until the four-week moving average of the ratio first reaches 0.95 (first return), "
  "and until the first week from which it stays at or above 0.95 for four consecutive weeks (sustained return); the Monday of that week is given in parentheses. "
  + ("Both are computed from the same frozen series. " if ANON else
     "Both are outputs of the outcome code (" + OUTCOME_CODE + ": `recovery_first_touch` and `recovery_sustained_4wk`) on the same frozen series. ") +
  "They are reported for information and do not enter the outcome. A value of 0 means that the ratio at the low point was already at or above 0.95. For a port with no decline, the date is the week of the lowest ratio in the window.\n\n"
  + md(pd.DataFrame(r95, columns=["Port", "COVID-19 first return (wk)", "COVID-19 sustained return (wk)", "Red Sea first return (wk)", "Red Sea sustained return (wk)"])) +
  "\n*ᵇ The return falls after the end of the window; the search continues to the end of the frozen series. "
  "For Mersin in the Red Sea window, the return is measured against the 2022 reference level, not against the level before the window.*\n")
an = pd.DataFrame({"Outcome": ["Loss, COVID-19", "Loss, Red Sea"]})
lc = (f.depth_cov.clip(lower=0) * f.hl_cov); lr = (f.depth_red.clip(lower=0) * f.hl_red)
an["P90 (full non-membership)"] = [lc.quantile(.9), lr.quantile(.9)]; an["P50 (crossover)"] = [lc.quantile(.5), lr.quantile(.5)]; an["P10 (full membership)"] = [lc.quantile(.1), lr.quantile(.1)]
A("**Calibration anchors.** Resilience-loss score = max(0, depth) × half-life; resilience calibrated by the direct method with descending anchors.\n\n" + md(an, 2))
cm = pd.read_csv("results/calibrated_matrix_R1.csv", index_col=0)
A("\n**Calibrated memberships (after tie-break).** Ycov and Yred are resilience in the COVID-19 and Red Sea windows (Y_COVID and Y_RedSea in Table 4.1); "
  "Ycov_B and Yred_B are the additive outcome score (S1.9); E_C and E_R are the exposure conditions (Section 3.7).\n\n" + md(pd.DataFrame({"Port": [N[p] for p in cm.index], **{c: cm[c].values for c in ["C1","C2","C3","C4","C5","Ycov","Yred","Ycov_B","Yred_B","E_C","E_R"]}})))

# S1.2 truth tables
A("\n# S1.2 Truth tables\n\nObserved rows only (twelve of thirty-two logically possible configurations; diversity ratio 0.375). OUT = 1 marks rows meeting both thresholds.\n")
for o in ["Ycov", "Yred", "Ycov_n", "Yred_n"]:
    tt = pd.read_csv(f"results/S1/truth_table_{o}.csv"); tt["cases"] = tt.cases.map(names)
    tt = tt.rename(columns={"row": "Row", "incl": "Cons.", "cases": "Cases"})
    A(f"\n**Table S1.2-{['Ycov','Yred','Ycov_n','Yred_n'].index(o)+1}. Outcome: {OUTN[o]}.**\n\n" + md(tt))

# S1.3 solutions
s = pd.read_csv("results/S1/solutions.csv")
A("\n# S1.3 Solutions: conservative, parsimonious, and intermediate\n\nIntermediate solutions use the directional expectations of Table 2.2 "
  "(resilience: C1, C2, C3, C5 present, C4 absent; fragility: the complements, codebook rule K19). Labels C1P\\*/M\\* identify alternative models where minimization is ambiguous.\n")
for o in ["Ycov", "Yred", "Ycov_n", "Yred_n"]:
    x = s[s.outcome == o].copy(); x["term"] = x.term.map(tilde); x["cases"] = x.cases.map(names)
    x = x[["type", "model", "term", "inclS", "PRI", "covS", "cases"]].rename(columns={"type":"Solution","model":"Model","term":"Term","inclS":"Cons.","covS":"Raw cov.","cases":"Cases (membership > 0.5)"})
    A(f"\n**{(OUTN[o][0].upper() + OUTN[o][1:])}.**\n\n" + md(x))

# S1.4 necessity
ns = pd.read_csv("results/S1/necessity_single.csv"); ns["condition"] = ns.condition.map(tilde)
w = ns.pivot(index="condition", columns="outcome", values="inclN")[["Ycov","Yred","Ycov_n","Yred_n"]]
r = ns.pivot(index="condition", columns="outcome", values="RoN")[["Ycov","Yred","Ycov_n","Yred_n"]]
tab = pd.DataFrame({"Condition": w.index})
for o in ["Ycov","Yred","Ycov_n","Yred_n"]: tab[f"{OUTN[o]} (consistency / RoN)"] = [f"{a:.3f} / {b:.3f}" for a, b in zip(w[o], r[o])]
A("\n# S1.4 Necessity\n\n**Single conditions.** No condition reaches 0.90; consistency ≥ 0.80 with low RoN reflects skewed memberships (C2 > 0.5 in 77% of cases, \\~C4 in 86%).\n\n" + md(tab))
sup = pd.read_csv("results/S1/necessity_supersubset.csv"); sup["expression"] = sup.expression.map(lambda v: tilde(v).replace("+", " + "))
A("\n**Single conditions and disjunctions with consistency ≥ 0.85 and coverage ≥ 0.50 (superSubset).**\n\n" + md(sup.assign(outcome=sup.outcome.map(OUTN)).rename(columns={"outcome":"Outcome","expression":"Expression","inclN":"Consistency","covN":"Coverage"})))

# S1.5 robustness
rob = pd.read_csv("results/robustness_table.csv")
LAB = {"baseline": "Baseline (acute-phase windows, rule on earlier declines)",
       "Durban C4 = 0.78": "Durban C4 0.89 → 0.78", "Durban C4 = 0.67": "Durban C4 0.89 → 0.67",
       "Cartagena C1 = 0.50": "Cartagena C1 0.30 → 0.50", "Cartagena C1 = 0.70": "Cartagena C1 0.30 → 0.70",
       "tie-break 0.499": "Tie-break 0.499", "outcome anchors P85/P50/P15": "Outcome anchors 85/50/15", "outcome anchors P75/P50/P25": "Outcome anchors 75/50/25",
       "calibration B (additive)": "Additive outcome score",
       "A1 without K24 (Mersin 32.0/6, Colombo 4.4/1)": "Without the rule on earlier declines (Mersin 32.0% / 6 wk, Colombo 4.4% / 1 wk)",
       "J0: de facto submitted windows, no K24 (= submitted Table 4.1)": "Alternative windows (24 Feb–4 Oct 2020; 26 Nov 2023–26 Sep 2024), no rule on earlier declines (= Table 4.1 as first submitted; see S1.6)",
       "J0: de facto submitted windows, K24": "Alternative windows (24 Feb–4 Oct 2020; 26 Nov 2023–26 Sep 2024), with the rule on earlier declines",
       "A2: A1 + ISO-week 51-53/1 masked": "Holiday mask (ISO weeks 51–53 and 1 set aside)",
       "A4: Red Sea start 1 Dec 2023": "Red Sea start 1 Dec 2023", "A3: Red Sea start 15 Dec 2023": "Red Sea start 15 Dec 2023",
       "A5: Red Sea window 6 months (to 18 May 2024)": "Red Sea window 6 months (to 18 May 2024)",
       "F1: full windows (to 31 Dec 2021 / 1 Oct 2023-30 Jun 2025)": "Full windows (1 Jan 2020–31 Dec 2021; 1 Oct 2023–30 Jun 2025)",
       "F2: F1 + holiday mask": "Full windows + holiday mask", "F3: F1 with Red Sea start 19 Nov 2023": "Full windows, Red Sea start 19 Nov 2023",
       "V1: A1 + K24 on the Nov 2026 PortWatch re-pull": "November 2026 PortWatch re-pull (acute-phase windows, rule on earlier declines)"}
assert set(rob.perturbation) == set(LAB), set(rob.perturbation) ^ set(LAB)
rob["perturbation"] = rob.perturbation.map(LAB)
rob = rob.rename(columns={"perturbation":"Perturbation","covid_path":"Pandemic four-port path","covid_path2":"Pandemic Shanghai–Singapore term","covid_solution":"Pandemic solution",
                          "redsea_path":"Red Sea Durban path","redsea_path2":"Red Sea Hamburg–Antwerp–Vancouver term","redsea_solution":"Red Sea solution"})
for c in ["Pandemic solution", "Red Sea solution"]: rob[c] = rob[c].map(lambda v: tilde(v).replace("+", " + "))
A("\n# S1.5 Robustness (full table)\n\nEach cell: consistency / PRI / raw coverage of the term, recomputed with the outcome recalibrated under the perturbation; solution = conservative minimization; "
  "“none explained” means that no row passes the thresholds.\n\n" + md(rob))
loo = pd.read_csv("results/leave_one_out.csv"); loo["dropped"] = loo.dropped.map(N)
A("\n**Leave-one-out (outcome recalibrated on 21 cases).**\n\n" + md(loo.rename(columns={"dropped":"Case removed","covid_path":"Pandemic four-port path","covid_path2":"Pandemic Shanghai–Singapore",
  "redsea_path":"Red Sea Durban path","redsea_path2":"Red Sea Hamburg–Antwerp–Vancouver"})))

# S1.6 window reconstruction
v2 = pd.read_csv("data/conditions_and_raw_outcomes_v2.csv").set_index("port"); v3 = pd.read_csv("data/conditions_and_raw_outcomes_v3.csv").set_index("port")
rows = []
for tag, lab in [("F1_full_noK24", "Stated in the text as first submitted (1 Jan 2020–31 Dec 2021; 1 Oct 2023–30 Jun 2025)"), ("J0_exact_noK24", "Actually used, recovered (24 Feb–4 Oct 2020; 26 Nov 2023–26 Sep 2024)"), ("A1_acute_noK24", "Acute phase, used in the paper (1 Jan–30 Sep 2020; 19 Nov 2023–18 Nov 2024)")]:
    g = pd.read_csv(f"data/window_variants/cond_JUL_{tag}.csv").set_index("port")
    rows.append([lab, f"{((g.depth_cov==v2.depth_cov)&(g.hl_cov==v2.hl_cov)).sum()} / 22", f"{((g.depth_red==v2.depth_red)&(g.hl_red==v2.hl_red)).sum()} / 22"])
A("\n# S1.6 Measurement windows: reconstruction and changed cells\n\nThe frozen July 2026 series (44 series; SHA-256 identical to the July result register) were re-run under alternative windows, without the rule on earlier declines. "
  "The windows of 24 Feb–4 Oct 2020 and 26 Nov 2023–26 Sep 2024 reproduce Table 4.1 of the manuscript as first submitted (July 2026); "
  "they were recovered by a grid search over window bounds (" + ("" if ANON else "`src/grid.py`; ") + "codebook rule K22).\n\n"
  + md(pd.DataFrame(rows, columns=["Windows", "COVID-19 cells reproducing Table 4.1 as first submitted", "Red Sea cells reproducing Table 4.1 as first submitted"])))
ch = []
for p in v2.index:
    for sh, dc, hc in (("COVID-19", "depth_cov", "hl_cov"), ("Red Sea", "depth_red", "hl_red")):
        if (v2.loc[p, dc], v2.loc[p, hc]) != (v3.loc[p, dc], v3.loc[p, hc]):
            v4 = f.loc[p]
            ch.append([N[p], sh, f"{v2.loc[p, dc]:.1f} / {int(v2.loc[p, hc])}", f"{v3.loc[p, dc]:.1f} / {int(v3.loc[p, hc])}", f"{v4[dc]:.1f} / {int(v4[hc])}"])
A(f"\n**Port–shock cells that change ({len(ch)}).** depth % / half-life (weeks).\n\n" + md(pd.DataFrame(ch, columns=["Port", "Shock", "First submitted (windows actually used)", "Acute-phase windows", "Acute-phase windows with the rule on earlier declines"])))

# S1.7 pre-shock rule
pre = pd.DataFrame({"Port": [N[p] for p in f.index], "Ratio before the window (8 wk)": f.pre_red.map(lambda v: f"{v:.3f}").values,
  "Differs from 1 by more than 0.15": ["yes" if abs(v - 1) > 0.15 else "" for v in f.pre_red], "Low-point week in window (0 = first week)": [ (pd.Timestamp(t) - pd.Timestamp("2023-11-19")).days // 7 for t in f.trough_red],
  "Rule applied": ["yes" if k else "" for k in f.k24_red]})
A("\n# S1.7 Rule on earlier declines\n\nRule (codebook rule K24): if the mean ratio over the eight weeks before the window differs from 1 by more than 0.15 **and** the low point falls in the first four weeks of the window (weeks 0–3 in the table), "
  "depth and half-life are measured against the level before the window. Red Sea window shown; the rule cannot be applied to the COVID-19 window, which starts on 1 January 2020 (2019 is the first year of the data, so no ratio exists for the weeks before the window).\n\n" + md(pre))
df = pd.read_csv("data/snapshots/july2026/Mersin_RedSea.csv"); df["date"] = pd.to_datetime(df["date"])
wk = eng.add_yoy(eng.weekly(df), "portcalls_container", 2022, [])
wk = wk[(wk.week_start >= "2023-09-04") & (wk.week_start <= "2024-03-11")]
A("\n**Mersin, weekly container calls and ratio to the same ISO week of 2022 (September 2023–March 2024).** The window opens on 19 November 2023.\n\n" +
  md(pd.DataFrame({"Week (Monday)": wk.week_start.dt.date.astype(str).values, "Container calls": wk.portcalls_container.astype(int).values,
                   "Ratio to 2022": wk.portcalls_container_yoy.values, "Four-week moving average": wk.portcalls_container_yoy_r4.values})))
q = df.assign(q=df.date.dt.to_period("Q")).groupby("q").portcalls_container.mean().loc["2022Q1":"2024Q4"]
A("\n**Mersin, mean daily container calls by quarter.**\n\n" + md(pd.DataFrame({"Quarter": q.index.astype(str), "Mean daily container calls": q.values}), 1))

# S1.8 two-step
ctx = pd.read_csv("results/two_step_contexts.csv"); ctx["port"] = ctx.port.map(N)
A("\n# S1.8 Exposure (two-step) contexts\n\nE_C: OxCGRT stringency, national mean for 1 March–31 December 2020, calibrated on world-distribution anchors (75.67 / 60.49 / 41.48). E_R: rule-based index of lane dependence, trade share, and location (D, Q, Z; codebook Section C). "
  "Fragility = 1 − calibrated resilience.\n\n" + md(ctx.rename(columns={"port":"Port","frag_covid":"Fragility, COVID-19","frag_redsea":"Fragility, Red Sea","ctx_C":"Stringency context","ctx_R":"Rerouting context"}), 2))
A("\n*Step 1: E_C → \\~Y consistency 0.617, PRI 0.455; necessity 0.762, RoN 0.588. E_R → \\~Y consistency 0.672, PRI 0.497; necessity 0.563, RoN 0.808. "
  "Six-condition conservative solution for Red Sea-window fragility: \\~C1·\\~C2·\\~C3·C4·C5·\\~E_R. Minimizations within the exposure groups are not reported (case-to-condition benchmark; codebook rule K17d). "
  "New York–New Jersey E_R at 0.70 instead of 0.40: E_R → \\~Y 0.660 / 0.480; the exposed group then has nine ports, of which five are fragile; no other change.*\n")

# S1.9 / S1.10
A("\n# S1.9 Additive outcome score\n\nAdditive score (Ycov_B, Yred_B) = 0.5 (1 − normalized depth) + 0.5 (1 − normalized half-life), calibrated at the 10th / 50th / 90th percentiles. "
  "Results are in the “Additive outcome score” row of S1.5: the Durban path holds (0.933 / 0.717 / 0.202); the four-port pandemic path falls below the PRI threshold (0.828 / 0.691 / 0.602); "
  "the Hamburg–Antwerp–Vancouver term does not survive (0.779 / 0.662). The additive score lets a deep but short fall offset a shallow but long one, which is why the "
  "product (the area of the resilience triangle) is the main definition.\n")
A("\n# S1.10 Data vintage\n\nAll 22 ports × 2 shocks were re-pulled from the PortWatch API on 3 November 2026. Of 60,566 overlapping port-days, three differ "
  "(Singapore 30 Oct 2024; Shanghai 3 Jan 2024 and 7 Feb 2025), none on a low point or a half-life path. Under the acute-phase windows with the rule on earlier declines, the November data reproduce all 44 outcome cells"
  + ("" if ANON else " (`data/window_variants/cond_NOV2026_A1_acute.csv`)") + ".\n")
open(OUT, "w").write("\n".join(L)); print("written", OUT)
