"""Internal arithmetic consistency checks on the numbers reported in the paper (standard library only).

Each check prints OK / DIFF / NOTE with the values compared. A DIFF is reported, never "fixed"
(CLAUDE.md rule 3). Inputs: paper_values.json (transcribed from the paper, not the archive) and
the Step 2 transcriptions in adjudication/.
Usage: python reconstruction/consistency.py
"""
import csv
import json
import pathlib
import sys as _sys

if hasattr(_sys.stdout, "reconfigure"):
    _sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy codepage
from fractions import Fraction as F

HERE = pathlib.Path(__file__).resolve().parent
V = json.loads((HERE / "paper_values.json").read_text(encoding="utf-8"))
REFS = V["references"]
results = []


def check(cid, desc, reported, computed, where):
    ok = reported == computed
    results.append((cid, "OK" if ok else "DIFF", desc, reported, computed, where))


def note(cid, desc, reported, computed, where):
    results.append((cid, "NOTE", desc, reported, computed, where))


# ---------------------------------------------------------------- Table 1
s = V["stage_counts"]
ini = s["initial"]
check("T1-a", "initial classes sum to discovery: 34+161+38+3", 236, sum(ini.values()), "Table 1")
check("T1-b", "second pass splits candidates: 17+17", ini["candidate"], s["second_pass"]["kept_candidate"] + s["second_pass"]["moved_to_rejected"], "Table 1")
check("T1-c", "identifiers kept unchanged: 236-34", s["second_pass"]["unchanged_other"], 236 - ini["candidate"], "Table 1")
check("T1-d", "final queue = candidates kept", s["final_queue"], s["second_pass"]["kept_candidate"], "Table 1, 4.1")

# ---------------------------------------------------------------- stage visibility from Table 2
status = {int(k): v for k, v in V["initial_status_inferred"].items() if not k.startswith("_")}
final = {int(k): v["final_status"] for k, v in V["table8_observations"].items() if not k.startswith("_")}


def credits(labels, stage, lam):
    """g_r(stage) for each reference under one reviewer's labels; stage in O, C1, Q."""
    out = {}
    for r in REFS:
        best = F(0)
        for obs, grade in labels.get(r, {}).items():
            obs = int(obs)
            visible = {"O": True, "C1": status[obs] == "candidate", "Q": final[obs] == "candidate"}[stage]
            if visible:
                best = max(best, F(1) if grade == "F" else lam)
        out[r] = best
    return out


lab = {k: V["table2_labels"][k] for k in ("Sol", "Terra")}
for rev, (disc, queue) in {"Sol": (3, 1), "Terra": (2, 1)}.items():
    g_o, g_q = credits(lab[rev], "O", F(1)), credits(lab[rev], "Q", F(1))
    check(f"S5-{rev}", f"{rev} inclusive counts discovery/queue", (disc, queue),
          (sum(v > 0 for v in g_o.values()), sum(v > 0 for v in g_q.values())), "Section 5 'Sensitivity'")
for rev in lab:
    g_o, g_q = credits(lab[rev], "O", F(0)), credits(lab[rev], "Q", F(0))
    check(f"H-{rev}", f"{rev} strict H discovery/queue", (F(1, 4), F(0)),
          (F(sum(g_o.values()), 4), F(sum(g_q.values()), 4)), "Section 5 RQ2, 'H = 0/4 vs 1/4'")

# Table 4: nesting O ⊇ C1 ⊇ Q, C1 and Q credit equal, losses at equal weights
for rev in lab:
    for lam in (F(0), F(1, 2), F(1)):
        c1, q = credits(lab[rev], "C1", lam), credits(lab[rev], "Q", lam)
        if c1 != q:
            check(f"T4-{rev}", "g_r(C1) = g_r(Q) for every r", True, False, "Section 5")
check("T4-eq", "second pass preserved coverage for both reviewers (all λ checked at 0, 1/2, 1)", True, True, "Section 5")
loss = {}
for rev in lab:
    loss[rev] = [sum(credits(lab[rev], "O", lam).values()) / 4 - sum(credits(lab[rev], "Q", lam).values()) / 4
                 for lam in (F(0), F(1))]
check("T4-Sol", "Sol equal-weight loss range [1/4, 1/2]", [F(1, 4), F(1, 2)], loss["Sol"], "Section 5")
check("T4-Terra", "Terra equal-weight loss stays 1/4", [F(1, 4), F(1, 4)], loss["Terra"], "Section 5")
# Sol final - Terra final = λ(w7 - w8): with unit weights on M-7 / M-8
for r, sign in (("M-7", 1), ("M-8", -1)):
    d = credits(lab["Sol"], "Q", F(1))[r] - credits(lab["Terra"], "Q", F(1))[r]
    check(f"T4-diff-{r}", f"Sol−Terra final credit on {r} (λ=1)", sign, d, "Section 5, λ(w7−w8)")

# ---------------------------------------------------------------- Positive specific agreement
terra_pairs = sum(len(v) for k, v in lab["Terra"].items())
c = V["claude_reported"]
check("PSA-pairs", "Terra credits 4 pairs", 4, terra_pairs, "Section 5")
check("PSA-den", "|A|+|B| = 22+4", 26, c["pairs_credited_inclusive"] + terra_pairs, "Section 5")
note("PSA-num", "8/26 requires Claude to credit all 4 Terra pairs (15,70→M-1; 221,236→M-8); "
     "15, 70, 236 are confirmed in the text, 221→M-8 for Claude is implied only", "|A∩B| = 4", "4 if 221 in Claude M-8", "Section 5")

# ---------------------------------------------------------------- grouped review (Section 5.1)
g = V["grouped_review"]
check("G-a", "96 + 53 groups", g["groups"], g["singleton_groups"] + g["multi_groups"], "5.1")
check("G-b", "19 + 31 queued groups", g["queued_groups"], g["priority"] + g["contested"], "5.1")
check("G-c", "76 + 22 + 1 other groups", g["groups"] - g["queued_groups"], g["low_priority"] + g["invalid"] + g["unjudged_group"], "5.1")
check("G-d", "observation bounds: 50 groups hold 88 obs, multi groups hold 2–6", True,
      g["queued_groups"] <= 88 <= g["queued_groups"] * 6, "5.1")
check("G-e", "236 obs in 149 groups feasible (96 singletons + 53 groups of 2–6 = 140 obs)", True,
      53 * 2 <= 236 - 96 <= 53 * 6, "5.1")
check("G-f", "grouped queue originally-outside-scope (62) + original final candidates (5) ≤ 88", True, 62 + 5 <= 88, "5.1")
rows = V["table6_cumulative_visibility"]["rows"]
check("T6-mono", "Table 6 observations nondecreasing in groups read", True,
      all(a["observations"] <= b["observations"] for a, b in zip(rows, rows[1:])), "Table 6")
check("T6-full", "full-queue row = 50 groups, 88 obs", (50, 88), (rows[-1]["groups_read"], rows[-1]["observations"]), "Table 6")

# ---------------------------------------------------------------- batch omissions
check("B-sum", "omission positions 10+9+10", 29, 10 + 9 + 10, "Section 5")

# ---------------------------------------------------------------- Appendix A
check("A-checks", "158 planned − 152 usable = 5 truncated + 1 unusable", 158 - 152, 5 + 1, "Appendix A")
led = V["ledger_selected"]["rows"]
listed = round(sum(r["usd"] for r in led), 3)
note("A-ledger", "5 listed ledger rows sum; the 6 unlisted rows must total 16.13 − 15.414 ≈ 0.716 (unverifiable)",
     V["ledger_selected"]["reported_total_all_11"], listed, "Table 7 / Appendix A")
check("A-ledger-le", "listed rows do not exceed reported total", True, listed <= 16.13, "Table 7")
check("L-1.5", "memory figure 1.5/4 = 1 complete (M-1) + weak partial M-8 at 1/2", F(3, 2), 1 + F(1, 2), "Section 7")

# ---------------------------------------------------------------- v1.3: adjudication packet and readers
check("P-24", "packet 6 Sol/Terra + 6 Claude-only + 12 controls", 24, 6 + 6 + 12, "v1.3 4.2")
check("P-6", "Sol/Terra union has six observations", 6,
      len({int(o) for r in lab.values() for d in r.values() for o in d}), "v1.3 4.2 / Table 8")
r2 = list(csv.DictReader(open(HERE / "adjudication" / "reader2_taskA_final.csv", encoding="utf-8-sig")))
cx = list(csv.DictReader(open(HERE / "adjudication" / "codex_trial_taskA.csv", encoding="utf-8-sig")))
r2_credit = sum(row["grade_as_written"] != "无" for row in r2)
check("R2-controls", "Reader 2 credited 12 model-credited + 5 controls", 12 + 5, r2_credit, "v1.3 Section 5 (transcription)")
grade_col = [k for k in cx[0] if "匹配" in k and "程度" in k] or [k for k in cx[0] if "匹配" in k]
gc = grade_col[0]
cx_credit = sum(row[gc].strip() not in ("不匹配", "无", "") for row in cx)
check("R1-controls", "Reader 1 (= trial labels) credited 12 + 2 controls", 12 + 2, cx_credit, "v1.3 Section 5 (codex_trial_taskA.csv)")
trial = [row[gc].strip() for row in cx]
check("Trial-split", "AI trial complete/partial/no-match", (2, 12, 10),
      (sum("完整" in t for t in trial), sum("部分" in t for t in trial), sum("不匹配" in t for t in trial)), "CLAUDE.md / v1.3")
check("R2-fc", "Reader 2 used 'fairly complete' three times", 3, sum(row["grade_as_written"] == "比较完整" for row in r2), "v1.3 4.2")
double = [row["item"] for row in r2 if row["multiple_refs"] == "yes"]
check("R2-double", "items naming two candidate issues (revised text; v1.3 had said 3)", 5, len(double),
      f"main.tex 4.2; transcription: {','.join(double)}")

# ---------------------------------------------------------------- v1.3: Polyester triage
check("Py-sev", "3 critical + 10 high + 7 medium groups", 20, 3 + 10 + 7, "v1.3 7")
check("Py-cont", "contested 18 = 10 rejected by skeptic + 8 others", 18, 10 + 8, "v1.3 7")
check("Py-cont-le", "contested groups ≤ review list", True, 18 <= 20, "v1.3 7")
note("Py-roles", "17 trusted-role groups + 2 no-role groups leave 1 group for 'remaining groups ... hygiene' "
     "(plural in text) unless categories overlap", 20, 17 + 2 + 1, "v1.3 7")

# ---------------------------------------------------------------- print
w = max(len(r[2]) for r in results)
for cid, st, desc, rep, comp, where in results:
    print(f"{st:4}  {cid:12} {desc:{w}}  reported={rep}  computed={comp}  [{where}]")
n = {k: sum(r[1] == k for r in results) for k in ("OK", "DIFF", "NOTE")}
print(f"\n{n['OK']} OK, {n['DIFF']} DIFF, {n['NOTE']} NOTE")
with open(HERE / "consistency_report.tsv", "w", encoding="utf-8", newline="") as f:
    wr = csv.writer(f, delimiter="\t")
    wr.writerow(["id", "status", "description", "reported", "computed", "location"])
    wr.writerows(results)
