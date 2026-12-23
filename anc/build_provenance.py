"""Write reconstruction/provenance.csv: every number in the paper with its class (CLAUDE.md rule 2).

class:
  recomputed     recomputed from mathematics or surviving material by code, and equal to the paper
  derived        follows from other numbers reported in the paper; passes a consistency check
  reported_only  the underlying data are lost; value kept as reported, cannot be re-verified
check: the script/check id that verifies it (stats.py, consistency.py id, make_figures.py,
       or adjudication/ transcription). Status column: agrees / DIFF / note.
Usage: python reconstruction/build_provenance.py
"""
import csv
import pathlib
import sys as _sys

if hasattr(_sys.stdout, "reconfigure"):
    _sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy codepage

HERE = pathlib.Path(__file__).resolve().parent
R, D, O = "recomputed", "derived", "reported_only"
AJ = "adjudication/reader2_taskA_final.csv"
CX = "adjudication/codex_trial_taskA.csv"

# id, value, location, version (both / v1.3 / v1.2), class, basis, check, status
ROWS = [
    # --- Abstract / Section 3: setting
    ("N01", "236", "Abstract; Table 1; passim", "both", O, "discoveries.json lost", "", ""),
    ("N02", "17", "Abstract; Table 1; passim (final candidates)", "both", O, "findings.json lost; consistent with 34−17", "T1-b,T1-d", "agrees"),
    ("N03", "4", "Abstract; passim (reference issues M-1, M-6, M-7, M-8)", "both", R, "surviving grading plan (recovered/from_claude_chat) and Sherlock report name the four Periphery issues", "", "agrees"),
    ("N04", "3 model reviewers / 2 observations", "Abstract", "both", O, "Sol/Terra/Claude labels lost; Table 2 transcribed", "", ""),
    ("N05", "53 run directories; 24 with top-level report", "Section 3", "both", O, "archive lost", "", ""),
    ("N06", "9 medium-severity issues", "Section 3", "both", R, "surviving Sherlock report 2026-09-15: issues M-1 to M-9, no High", "report text", "agrees"),
    ("N07", "15 September 2026; 27 Nov; 27–28 Nov; 28 Nov", "Section 3 dates", "both", O, "report date checkable in surviving report; grading plan 2026-11-27 survives; run dates from lost manifests", "", "partly checkable"),
    ("N08", "30 target files; commit a1d3480", "Section 4.1", "both", O, "run manifest lost", "", ""),
    # --- Table 1
    ("T1-1", "34 / 161 / 38 / 3", "Table 1 initial review", "both", O, "judged.json lost; sum checked", "T1-a", "agrees"),
    ("T1-2", "17 retained / 17 rejected / 202 unchanged", "Table 1 second pass", "both", D, "17+17=34, 236−34=202", "T1-b,T1-c", "agrees"),
    # --- Table 2 and stage results
    ("T2-1", "observation indices 15, 70, 139, 221, 235, 236 and their labels", "Table 2", "both", O, "reviewer outputs lost; transcribed into paper_values.json", "", ""),
    ("T8-1", "identifiers finding-… and statuses, group ranks 38/24/29/29", "Table 8 (v1.3 表7)", "both", O, "observations.json lost; transcribed", "", ""),
    ("R-01", "M-1 complete: 1 of 4 → 0 of 4 (queue-only)", "Section 5 RQ1", "both", D, "from Table 2 + statuses", "H-Sol,H-Terra", "agrees"),
    ("R-02", "Sol inclusive 3/4 discovery, 1/4 queue; Terra 2 and 1", "Section 5 'Sensitivity'", "both", D, "from Table 2 + statuses", "S5-Sol,S5-Terra", "agrees"),
    ("R-03", "batch positions 10, 9, 10; observations 89 and 180", "Section 5", "both", O, "batch prompts/responses lost", "B-sum", "sum agrees"),
    ("R-04", "4/1000 (P[sum ≥ 29])", "Section 5 (v1.2 only; removed in v1.3)", "v1.2", R, "exact enumeration of 10^3 position triples", "stats.py", "agrees"),
    ("R-05", "loss range 1/4–1/2 (Sol), 1/4 (Terra); λ(w7−w8)", "Section 5, Table 4", "both", D, "from Table 2 + statuses", "T4-*", "agrees"),
    ("R-06", "Table 4 formulas", "Table 4", "both", D, "recomputed symbolically from labels", "T4-eq,T4-Sol,T4-Terra", "agrees"),
    ("R-07", "Claude: complete 15, 70; inclusive 3/4; 2/4 w/o consequence-only; 136 M-6", "Section 5", "both", O, "Claude row-level labels lost", "", ""),
    ("R-08", "PSA = 1 (complete); 8/26 ≈ 0.31 (inclusive); 22 pairs; Terra 4", "Section 5", "both", O, "inputs (22 Claude pairs, |A∩B| = 4) are reported_only; only the arithmetic is rechecked by stats.py", "stats.py; PSA-*", "agrees (|A∩B|=4 needs Claude 221→M-8, implied)"),
    ("R-09", "Claude 17 observations credited to M-8; 165, 234 removed in second pass", "Section 5, 5.1", "both", O, "Claude labels lost", "", ""),
    # --- grouped review
    ("G-01", "149 groups; 96 single; 53 with 2–6", "Section 5.1", "both", O, "grouped run lost", "G-a,G-e", "sum agrees"),
    ("G-02", "19 priority, 31 contested; 76 low, 22 invalid, 1 unjudged", "Section 5.1", "both", O, "grouped run lost", "G-b,G-c", "sum agrees"),
    ("G-03", "50 queued groups; 88 observations", "Section 5.1, Table 6", "both", O, "grouped run lost", "G-d,T6-full", "agrees"),
    ("G-04", "Table 6: 20/37, 24/45, 29/53, 50/88 and credited issues", "Table 6", "both", D, "credited-issue columns recomputed from Table 2/8 ranks and Claude ranks 6/14; observation counts reported_only", "make_figures.py assert", "agrees"),
    ("G-05", "ranks 6 (obs 210), 14 (obs 136), 24, 29, 38", "Section 5.1, Figure 2", "both", O, "group ranks of Claude-only obs lost; Sol/Terra ranks in Table 8", "", ""),
    ("G-06", "5 of 17 original final candidates in grouped queue; 62 originally outside scope", "Sections 5, 5.1", "both", O, "grouped run lost", "G-f", "bounds agree"),
    ("F-01", "Figure 1", "Figure 1", "both", D, "Sol/Terra rows recomputed; Claude row transcribed", "make_figures.py", "matches original"),
    ("F-02", "Figure 2", "Figure 2", "both", D, "exact step curve recomputed from ranks", "make_figures.py", "matches original"),
    ("F-03", "Figure 3 (interval widths)", "Figure 3", "both", R, "Clopper–Pearson by bisection", "stats.py", "matches original"),
    # --- RQ2 and policy
    ("P-01", "report pages 5, 8–11, 47, 54, 59", "Tables 3, 5; text", "both", R, "surviving report: M-1 heading p8 (acknowledged); 'non-admin' and 'fabricated' p9; impact objection pp10-11; M-6 p47, M-7 p54, M-8 p59; p5 scope list", "report text", "agrees"),
    ("P-02", "policy page updated 20 Nov 2026, checked 8 Dec 2026", "Section 7, refs", "both", O, "web page as of date; no archived copy", "", ""),
    ("P-03", "H = 0/4 vs 1/4", "Section 5", "both", D, "from Table 2", "H-*", "agrees"),
    # --- Discussion / limitations
    ("L-01", "1.5 of 4 (memory index); Oracle 0 of 4", "Section 7", "both", D, "1 + 1/2; surviving grading plan/notes may contain Oracle score", "L-1.5", "agrees"),
    ("L-02", "Perennial issue 46: 15 Jun 2023, 23 Jun; Immunefi start 11 Oct 2023", "Section 7", "both", O, "sources not found online (references_check.md)", "", "REMOVED in Step 5"),
    ("L-03", "Polyester commit 86c7854; close 20 Dec 2026; results 13 Jan 2027", "Section 7", "both", O, "public contest page; re-checkable online", "", ""),
    ("L-04", "manifest digest prefix 909fa6426f03", "Section 7", "both", O, "frozen manifest lost; hash cannot be verified", "", "REMOVED in Step 5"),
    ("L-05", "supplement digest 55d411403e5d; 190 calls; USD 2.65; 164 findings; 20 groups", "Section 7 (v1.3)", "v1.3", O, "Polyester frozen outputs lost", "", "REMOVED in Step 5"),
    ("L-06", "3 critical / 10 high / 7 medium; 17 trusted-role; 2 critical withdrawal; 1 root cause in 2 groups; 18 contested = 10 + 8; 7 of 8", "Section 7 (v1.3)", "v1.3", O, "triage notes lost", "Py-*", "REMOVED in Step 5 (triage paragraph deleted)"),
    ("L-07", "15 references, 5/15 → 95% CI 0.12–0.62", "Section 7", "both", R, "Clopper–Pearson", "stats.py", "agrees"),
    ("L-08", "McNemar 6:0 → p = 0.031; 8:1 → p = 0.039", "Section 7 (v1.3)", "v1.3", R, "exact binomial", "stats.py", "agrees"),
    ("L-09", "'p < 0.05 only when at least six all favor one system'", "Section 7 (v1.2)", "v1.2", R, "enumeration of splits", "stats.py", "DIFF: false as stated (8:1 gives p=0.039); corrected in v1.3"),
    # --- Appendix A
    ("A-01", "158 planned checks, 152 usable, 5 truncated + 1 unusable", "Appendix A", "both", O, "grading notes lost (check recovered/from_claude_chat)", "A-checks", "sum agrees"),
    ("A-02", "ledger rows 5.306, 1.066, 3.099, 3.442, 2.501; outputs 17, 50, 11/0, 19/0, 35/0", "Table 7 (v1.3 表A1)", "both", O, "ledger lost", "", ""),
    ("A-03", "ledger total ≈ USD 16.13, 11 rows, 11 empty human-time fields, 3 calls missing usage", "Appendix A", "both", O, "listed rows sum 15.414; other 6 rows unverifiable", "A-ledger", "note"),
    ("A-04", "5-item Arc report; three operational reviews; zero cash receipts", "Appendix A", "both", O, "archive lost", "", ""),
    # --- Appendix B
    ("B-01", "SHA-256 prefixes b8b0f484c2d0, cd0427bc0883, 89c4d7a9debe, 05c077e8649d", "Appendix B", "both", O, "hashed files lost; cannot be verified", "", "REMOVED in Step 5"),
    # --- Appendix C
    ("C-01", "Oracle 0/4 ×3 configs; Pool 0/2; diagnostic 3/3, 0/2 controls; 30k-token soft limit", "Appendix C, Table 9", "both", O, "control runs lost; surviving grading plan may corroborate", "", ""),
    # --- v1.3 human adjudication
    ("H-01", "packet of 24 = 6 + 6 + 12; seed 20261211", "Section 4.2 (v1.3)", "v1.3", D, "6 from Table 8; seed and key lost", "P-24,P-6", "sum agrees; seed unverifiable"),
    ("H-02", "Reader 2: obs 15 complete (partial in first scoring), obs 70 partial 'cap issue'", "Section 5 (v1.3)", "v1.3", R, "Reader 2 photos; A10=15 stated in paper, A05=70 high-confidence mapping", AJ, "agrees"),
    ("H-03", "Reader 1: obs 15 and 70 complete", "Section 5 (v1.3)", "v1.3", R, "Reader 1 labels = AI trial (paper); trial xlsx A05, A10 complete", CX, "agrees"),
    ("H-04", "both readers: 139, 235 → M-7; 221, 236 → M-8", "Section 5 (v1.3)", "v1.3", R, "depends on inferred mapping A16=139, A20=235, A01=221, A12=236", AJ, "agrees under mapping"),
    ("H-05", "both readers credited all six Claude-only obs, each to Claude's issue", "Section 5 (v1.3)", "v1.3", O, "sealed key lost", AJ, "REMOVED in Step 5 (could not be reproduced from photos)"),
    ("H-06", "Reader 2 credited 5 of 12 controls; Reader 1 2", "Section 5 (v1.3)", "v1.3", R, "transcription: 17 and 14 credited items", "R2-controls,R1-controls", "agrees"),
    ("H-07", "agreement 15/11/10 (κ 0.51/0.28/0.21); 20/15/14 (κ 0.76); 17 (κ 0.63); first scoring 15/10/9 (κ 0.50/0.22/0.15); other-issue 14/10/10", "Section 5 (v1.3)", "v1.3", O, "needs full model labels and sealed key", "", "REMOVED in Step 5 (needs lost key and labels)"),
    ("H-08", "Reader 2: obs 36, 37 complete M-8; 'fairly complete' ×3", "Sections 4.2, 5 (v1.3)", "v1.3", R, "transcription A11, A21 (mapping {A11,A21}={36,37} inferred)", "R2-fc", "agrees"),
    ("H-09", "three items named two candidate issues", "Section 4.2 (v1.3)", "v1.3", R, "transcription finds 5 (A02, A03, A07, A18, A20)", "R2-double", "REVISED in Step 5 to 5 (from photos)"),
    ("H-10", "AI trial 2/12/10; Task B 6 premises, 5/5", "Section 4.2, 5 (v1.3)", "v1.3", R, "surviving xlsx/docx", "Trial-split", "agrees"),
    ("H-11", "Reader 2 Task B: 4 premises, 3 supported, 1 conflicts (p. 9), confidence 4/5", "Section 5 (v1.3)", "v1.3", R, "photo 2f32aa…jpg", "adjudication/reader2_taskB.csv", "agrees"),
    ("H-12", "'gave the same answer for the other three' (B1)", "Section 5 (v1.3)", "v1.3", R, "photo: provider-control column all 否; trigger column differs (LP, swapper)", "adjudication/reader2_taskB.csv", "REVISED in Step 5 (wording narrowed)"),
    ("H-13", "two excluded returns; Reader 1 agreed with trial on all 24", "Section 4.2 (v1.3)", "v1.3", O, "excluded returns and Reader 1 sheet not among survivors", "", ""),
]


def main():
    with open(HERE / "provenance.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "value", "location", "version", "class", "basis", "check", "status"])
        w.writerows(ROWS)
    from collections import Counter
    c = Counter(r[4] for r in ROWS)
    print(f"{len(ROWS)} rows:", dict(c))
    print("DIFF:", [r[0] for r in ROWS if "DIFF" in r[7]])


if __name__ == "__main__":
    main()
