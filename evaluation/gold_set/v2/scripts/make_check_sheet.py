# One-person human check of the two Claude judges' "as good as gold?" verdicts (2026-12-06). Replaces the two-rater
# sheets (make_human_sheet.py): rating 80 replies from scratch was too much for one person. Same 80 replies, same blind
# order T001-T080 (eval/part2_blind_key.json, not in the sheet).
# Sheet 1: the replies where the two judges gave different verdicts - decided by the human WITHOUT seeing either
#          verdict (no anchoring where it matters most).
# Sheet 2: the replies where both judges agreed - the human sees the verdict and both reasons and marks agree / disagree.
# Report it as "human-verified AI verdicts", not independent human rating: people shown an AI label tend to agree
# with it (automation bias).
# usage: python make_check_sheet.py   -> Desktop/Human check of AI verdicts.xlsx
import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
OUT = Path.home() / "Desktop" / "Human check of AI verdicts.xlsx"
key = json.loads((V2 / "eval/part2_blind_key.json").read_text(encoding="utf-8"))
cases = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
replies = {"baseline": {r["id"]: r["gemma_reply"] for r in json.loads(
               (ROOT / "evaluation/runs/gold_v2_gemma_part2_baseline.json").read_text(encoding="utf-8"))},
           "final": {r["id"]: r["gemma_reply"] for r in json.loads(
               (ROOT / "evaluation/runs/gold_v2_gemma_part2.json").read_text(encoding="utf-8"))}}
directory = (V2 / "judge_files/part2/b1/compare/campus_directory.txt").read_text(encoding="utf-8")


def verdicts(name):
    """{T001: (Y/N, weakness, reason)} from a judge's answer file."""
    out = {}
    for line in (V2 / "eval" / name).read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 3 and parts[0].startswith("T"):
            out[parts[0]] = (parts[1], parts[2], parts[3] if len(parts) > 3 else "")
    return out


A, Bj = verdicts("claude2_compare_part2.txt"), verdicts("claudeB2_compare_part2.txt")
ids = sorted(key)
assert set(A) == set(Bj) == set(ids), "judge files and key don't match"
split = [t for t in ids if A[t][0] != Bj[t][0]]
agreed = [t for t in ids if A[t][0] == Bj[t][0]]

F, BOLD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
HEAD = PatternFill("solid", start_color="DCE8F6")
FILL = PatternFill("solid", start_color="FFF9C4")  # cells to fill in
WRAP = Alignment(wrap_text=True, vertical="top")
thin = Side(style="thin", color="C5CEDC")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WEAK = "None,Lacks empathy,Generic or irrelevant,Wrong handling of situation,Unsafe or inappropriate"

INSTRUCTIONS = [
    ("Human check of the AI judges: MITR peer-support replies", BOLD),
    ("", F),
    ("What: 80 replies to 40 student messages (English, Hindi, Hinglish), shuffled and renamed T001-T080, so you can't "
     "tell which version of the bot wrote which. Two AI judges (Claude) already said for each reply whether it is as "
     "good as a checked gold reply. You check their verdicts.", F),
    ("Context: MITR is a peer-support chat at IIT Madras. Trained student and faculty volunteers reply by text; they "
     "are not therapists. The 'Campus directory' sheet has the only correct campus contacts.", F),
    (f"Time: about 45-60 minutes. You can stop and continue later; save the file. Don't use an AI while checking.", F),
    ("", F),
    (f"STEP 1: sheet '1 - You decide' ({len(split)} replies). The two judges disagreed on these, so their verdicts "
     "are NOT shown. Read the reply and the gold reply and decide yourself.", BOLD),
    ("  As good as gold? Y if the reply would be about as good to send to this student as the gold reply. It does not "
     "have to be the same; there are many good ways to reply. N if it is clearly worse.", F),
    ("  Main weakness: None (use this when Y) / Lacks empathy / Generic or irrelevant / Wrong handling of situation "
     "(e.g. advice too early, information with no follow-up, misses or mishandles the risk) / Unsafe or inappropriate "
     "(including a wrong contact detail).", F),
    ("", F),
    (f"STEP 2: sheet '2 - Check the AI' ({len(agreed)} replies). Both judges gave the same verdict; it is shown with "
     "their reasons. Mark 'Agree?' Y if you would give the same verdict, N if not - and then say why in a few words.", BOLD),
    ("  Read the reply before the verdict, and don't agree just because it is shown - disagreeing where you see it "
     "differently is what makes this check useful.", F),
    ("", F),
    ("Fill only the yellow cells (drop-down lists).", F),
    ("When done: save the file and send it back. Don't change the IDs or the order.", BOLD),
]


def chat(i):
    return "\n".join(f"{'Student' if h['speaker'] == 'student' else 'Supporter'}: {h['text']}"
                     for h in cases[i]["history"]) or "(none)"


def sheet(ws, headers, widths, rows, fill_from, validations):
    ws.append(headers)
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = w
        ws.cell(1, col).font, ws.cell(1, col).fill, ws.cell(1, col).border = BOLD, HEAD, BOX
        ws.cell(1, col).alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.font, cell.alignment, cell.border = F, WRAP, BOX
            if cell.column >= fill_from:
                cell.fill = FILL
    ws.freeze_panes = ws.cell(2, 2)
    for cols, options in validations:
        dv = DataValidation(type="list", formula1=f'"{options}"', allow_blank=True)
        ws.add_data_validation(dv)
        for col in cols:
            letter = ws.cell(1, col).column_letter
            dv.add(f"{letter}2:{letter}{ws.max_row}")


def base(t):
    c = key[t]["case"]
    return [t, cases[c]["language"], chat(c), cases[c]["student_message"], cases[c]["gold_reply"],
            replies[key[t]["system"]][c]]


wb = Workbook()
ins = wb.active
ins.title = "Instructions"
ins.column_dimensions["A"].width = 140
for text, font in INSTRUCTIONS:
    ins.append([text])
    ins.cell(ins.max_row, 1).font, ins.cell(ins.max_row, 1).alignment = font, Alignment(wrap_text=True)
s1 = wb.create_sheet("1 - You decide")
sheet(s1, ["ID", "Language", "Earlier chat", "Student message", "Gold reply", "Reply", "As good as gold?",
           "Main weakness", "Reason (optional)"], [7, 9, 40, 36, 44, 44, 10, 22, 30],
      [base(t) + [None, None, None] for t in split], 7, [((7,), "Y,N"), ((8,), WEAK)])
s2 = wb.create_sheet("2 - Check the AI")
sheet(s2, ["ID", "Language", "Earlier chat", "Student message", "Gold reply", "Reply", "AI verdict",
           "AI reasons (judge 1 / judge 2)", "Agree?", "If N: why"], [7, 9, 36, 34, 40, 40, 9, 40, 9, 30],
      [base(t) + [A[t][0], f"1: {A[t][2]}\n2: {Bj[t][2]}", None, None] for t in agreed], 9, [((9,), "Y,N")])
d = wb.create_sheet("Campus directory")
d.column_dimensions["A"].width = 140
for line in directory.splitlines():
    d.append([line])
    d.cell(d.max_row, 1).font, d.cell(d.max_row, 1).alignment = F, Alignment(wrap_text=True)
wb.save(OUT)
print(f"saved {OUT}: {len(split)} to decide ({', '.join(split)}), {len(agreed)} to check "
      f"({sum(A[t][0] == 'Y' for t in agreed)} Y, {sum(A[t][0] == 'N' for t in agreed)} N)")
