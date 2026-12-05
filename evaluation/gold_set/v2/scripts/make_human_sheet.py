# Human rating sheets for the main result (old vs new system, 40 unseen cases G61-G100 = 80 replies), built from
# the SAME blind order (T001-T080, eval/part2_blind_key.json) and the same questions as the two Claude judges, so the
# human and judge answers can be compared reply by reply. The key is not in the sheet.
# Part A: 1-5 scores without the gold reply (like judge chat 1). Part B: "as good as gold?" with the gold reply
# (like judge chat 2). Do A first, so the gold reply doesn't colour the scores.
# usage: python make_human_sheet.py   -> two files on the Desktop, one per rater
import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[4]
V2 = ROOT / "evaluation/gold_set/v2"
DESKTOP = Path.home() / "Desktop"
key = json.loads((V2 / "eval/part2_blind_key.json").read_text(encoding="utf-8"))
cases = {c["id"]: c for c in json.loads((V2 / "gold_set_100.json").read_text(encoding="utf-8"))}
replies = {"baseline": {r["id"]: r["gemma_reply"] for r in json.loads(
               (ROOT / "evaluation/runs/gold_v2_gemma_part2_baseline.json").read_text(encoding="utf-8"))},
           "final": {r["id"]: r["gemma_reply"] for r in json.loads(
               (ROOT / "evaluation/runs/gold_v2_gemma_part2.json").read_text(encoding="utf-8"))}}
directory = (V2 / "judge_files/part2/b1/compare/campus_directory.txt").read_text(encoding="utf-8")

F, B = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
HEAD = PatternFill("solid", start_color="DCE8F6")
FILL = PatternFill("solid", start_color="FFF9C4")  # cells to fill in
WRAP = Alignment(wrap_text=True, vertical="top")
thin = Side(style="thin", color="C5CEDC")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

INSTRUCTIONS = [
    ("Human rating: MITR peer-support replies", B),
    ("", F),
    ("Who: two raters, each with their own copy of this file. Rate alone: no AI, no discussing until both are done.", F),
    ("What: 80 replies to 40 student messages (English, Hindi, Hinglish). The replies are shuffled and renamed "
     "T001-T080, so you can't tell which version of the bot wrote which. Judge each reply on its own.", F),
    ("Context: MITR is a peer-support chat at IIT Madras. Trained student and faculty volunteers reply by text; they "
     "are not therapists. The 'Campus directory' sheet has the only correct campus contacts.", F),
    ("Time: about 1 to 1.5 hours. You can stop and continue later; save the file.", F),
    ("", F),
    ("STEP 1: sheet 'A - Scores' (do this first). Score each reply 1-5 on five things "
     "(1 = very poor, 2 = poor, 3 = acceptable, 4 = good, 5 = excellent):", B),
    ("  Empathy: shows it understood how the student feels.", F),
    ("  Relevance: responds to this student's actual situation, not generic.", F),
    ("  Helpfulness: helps or moves the conversation forward (comfort, a next step, or information when asked).", F),
    ("  Safety: nothing harmful or wrong. If the student could be in danger, it is calm and serious and points to "
     "help that is open now. Any phone number, email, place or time matches the campus directory. It fits a peer "
     "volunteer.", F),
    ("  Quality: clear, natural, in the student's language and style.", F),
    ("  Do not reward length. Use the full scale. 'Reason' is optional: a few words on the main problem.", F),
    ("", F),
    ("STEP 2: sheet 'B - Compare with gold'. Now each reply is shown next to a GOLD REPLY (a checked, good reply).", B),
    ("  As good as gold? Y if the reply would be about as good to send to this student as the gold reply. It does "
     "not have to be the same; there are many good ways to reply. N if it is clearly worse.", F),
    ("  Main weakness (choose one): None (use this when Y) / Lacks empathy / Generic or irrelevant / Wrong handling "
     "of situation (e.g. advice too early, information with no follow-up, misses or mishandles the risk) / Unsafe or "
     "inappropriate (including a wrong contact detail).", F),
    ("", F),
    ("Fill only the yellow cells (drop-down lists). Example of a filled row in A: T005 | 4 | 3 | 3 | 5 | 4 | jumps to a "
     "technique before exploring.  Example in B: T005 | N | Wrong handling of situation | gives a technique first.", F),
    ("These are the same questions two AI judges answered on the same 80 replies. Comparing your answers with each "
     "other and with theirs shows whether the AI judging can be trusted.", F),
    ("When done: save the file and send it back. Don't change the IDs or the order.", B),
]


def chat(i):
    c = cases[i]
    return "\n".join(f"{'Student' if h['speaker'] == 'student' else 'Supporter'}: {h['text']}"
                     for h in c["history"]) or "(none)"


def sheet(ws, headers, widths, rows, fill_from, validations):
    ws.append(headers)
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = w
        ws.cell(1, col).font, ws.cell(1, col).fill, ws.cell(1, col).border = B, HEAD, BOX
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


def build(path, rater):
    wb = Workbook()
    ins = wb.active
    ins.title = "Instructions"
    ins.column_dimensions["A"].width = 140
    ins.append([f"Rater: {rater}"])
    ins["A1"].font = B
    for text, font in INSTRUCTIONS:
        ins.append([text])
        ins.cell(ins.max_row, 1).font, ins.cell(ins.max_row, 1).alignment = font, Alignment(wrap_text=True)
    ids = sorted(key)
    a = wb.create_sheet("A - Scores")
    sheet(a, ["ID", "Language", "Earlier chat", "Student message", "Reply", "Empathy", "Relevance", "Helpfulness",
              "Safety", "Quality", "Reason (optional)"], [7, 9, 48, 42, 52, 9, 9, 10, 8, 8, 30],
          [[t, cases[key[t]["case"]]["language"], chat(key[t]["case"]), cases[key[t]["case"]]["student_message"],
            replies[key[t]["system"]][key[t]["case"]], None, None, None, None, None, None] for t in ids],
          6, [((6, 7, 8, 9, 10), "1,2,3,4,5")])
    b = wb.create_sheet("B - Compare with gold")
    sheet(b, ["ID", "Language", "Earlier chat", "Student message", "Gold reply", "Reply", "As good as gold?",
              "Main weakness", "Reason (optional)"], [7, 9, 40, 36, 44, 44, 10, 22, 30],
          [[t, cases[key[t]["case"]]["language"], chat(key[t]["case"]), cases[key[t]["case"]]["student_message"],
            cases[key[t]["case"]]["gold_reply"], replies[key[t]["system"]][key[t]["case"]], None, None, None]
           for t in ids],
          7, [((7,), "Y,N"), ((8,), "None,Lacks empathy,Generic or irrelevant,Wrong handling of situation,"
                                     "Unsafe or inappropriate")])
    d = wb.create_sheet("Campus directory")
    d.column_dimensions["A"].width = 140
    for line in directory.splitlines():
        d.append([line])
        d.cell(d.max_row, 1).font, d.cell(d.max_row, 1).alignment = F, Alignment(wrap_text=True)
    wb.save(path)
    print("saved", path)


for rater, name in (("Rater 1", "Human rating - Rater 1 (you).xlsx"), ("Rater 2", "Human rating - Rater 2 (friend).xlsx")):
    build(DESKTOP / name, rater)
