import os, sys, zipfile, shutil, tempfile, datetime, xml.dom.minidom, re, json
sys.path.insert(0, os.path.dirname(__file__))
from load import load
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

tmp = Path(tempfile.mkdtemp(dir=os.environ.get("TMPDIR")))
AI = {"answer": ""}
ns = load(["column_name", "_xml_text", "SheetError", "xml_attr", "cell_place", "area_places", "shift_formula", "sheet_layout",
           "date_styles", "sheet_date", "xlsx_add_row", "shortcut_target", "row_values", "row_words", "write_row",
           "undo_note", "UNDO"], {"DATA_DIR": tmp / "data", "log_error": lambda w: __import__("traceback").print_exc(),
                                  "short_text": lambda p: AI["answer"]})
add = ns["xlsx_add_row"]; Err = ns["SheetError"]
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)

def look(path):
    wb = openpyxl.load_workbook(path)
    out = {}
    for ws in wb.worksheets:
        out[ws.title] = {"cells": {c.coordinate: (c.value, c.number_format, c.font.b, c.fill.fgColor.rgb, c.alignment.horizontal)
                                   for row in ws.iter_rows() for c in row},
                         "widths": {k: v.width for k, v in ws.column_dimensions.items()},
                         "merged": sorted(str(r) for r in ws.merged_cells.ranges),
                         "tables": {t.name: t.ref for t in ws.tables.values()}, "freeze": ws.freeze_panes}
    return out

def valid(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip(): return False
        for n in z.namelist():
            if n.endswith((".xml", ".rels")): xml.dom.minidom.parseString(z.read(n))
        for n in z.namelist():
            if re.match(r"xl/worksheets/.*\.xml$", n):
                nums = [int(x) for x in re.findall(r'<row r="(\d+)"', z.read(n).decode())]
                if nums != sorted(set(nums)): return False
                for r, body in re.findall(r'<row r="(\d+)"[^>]*?(?<!/)>(.*?)</row>', z.read(n).decode(), re.S):
                    refs = re.findall(r'<c r="([A-Z]+)(\d+)"', body)
                    cols = [ns["cell_place"](a + b)[0] for a, b in refs]
                    if any(b != r for a, b in refs) or cols != sorted(set(cols)): return False
    return True

def parts(path):
    with zipfile.ZipFile(path) as z: return {n: z.read(n) for n in z.namelist()}

def others_same(a, b, changed):
    x, y = parts(a), parts(b)
    return list(x) == list(y) and sorted(n for n in x if x[n] != y[n]) == sorted(changed), sorted(n for n in x if x[n] != y[n])

def only_new(before, after, sheet, row):
    """Every cell that was there before is unchanged, apart from those on the new row."""
    bad = []
    for title, s in before.items():
        for k, v in s["cells"].items():
            if title == sheet and int(re.sub("[A-Z]", "", k)) == row: continue
            if after[title]["cells"].get(k) != v: bad.append((title, k, v, after[title]["cells"].get(k)))
        for key in ("widths", "merged", "freeze"):
            if s[key] != after[title][key]: bad.append((title, key, s[key], after[title][key]))
    return bad

# ---- a rent sheet: title merged, formulas, running total, table, formats, second sheet, widths
def build(path, table=True):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Rent 2026"
    ws["A1"] = "Rent ledger"; ws.merge_cells("A1:F1"); ws["A1"].font = Font(b=True); ws["A1"].alignment = Alignment(horizontal="center")
    ws.append(["Unit", "Date", "Amount", "Fee", "Net", "Running total"])
    for c in ws[2]: c.font = Font(b=True); c.fill = PatternFill("solid", fgColor="FFCCEEFF")
    for i, (u, amt) in enumerate(((1, 900), (2, 875)), 3):
        ws.append([u, datetime.date(2026, 12, i), amt, 10, f"=C{i}-D{i}", f"=E{i}" if i == 3 else f"=F{i-1}+E{i}"])
        ws[f"B{i}"].number_format = "mm/dd/yyyy"
        for col in "CDEF": ws[f"{col}{i}"].number_format = '"$"#,##0.00'
    ws.column_dimensions["A"].width = 8; ws.column_dimensions["B"].width = 14; ws.column_dimensions["F"].width = 18
    ws.freeze_panes = "A3"
    if table:
        t = Table(displayName="Rent", ref="A2:F4"); t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(t)
    other = wb.create_sheet("Notes"); other["A1"] = "keep me"; other["B2"] = "=SUM('Rent 2026'!C3:C4)"; other.column_dimensions["A"].width = 30
    wb.save(path)

f = tmp / "rent sheet.xlsx"; build(f); orig = tmp / "orig.xlsx"; shutil.copy(f, orig)
with zipfile.ZipFile(f) as z: lay = ns["sheet_layout"](z)
check("header found under a merged title", list(lay["header"].values()) == ["Unit", "Date", "Amount", "Fee", "Net", "Running total"], lay["header"])
check("formula columns found, target row 5", lay["calculated"] == {4, 5} and lay["target"] == 5, (lay["calculated"], lay["target"]))
row = add(f, ["3", "12/25/2026", "950", "10", "", ""])
b, a = look(orig), look(f)
c = a["Rent 2026"]["cells"]
check("row 5 added", row == 5)
check("values as numbers and a real date", (c["A5"][0], c["C5"][0], c["D5"][0], c["B5"][0]) == (3, 950, 10, datetime.datetime(2026, 12, 25)),
      (c["A5"][0], c["B5"][0], c["C5"][0]))
check("formulas copied down, running total too", (c["E5"][0], c["F5"][0]) == ("=C5-D5", "=F4+E5"), (c["E5"][0], c["F5"][0]))
check("number formats copied", all(c[k + "5"][1] == c[k + "4"][1] for k in "ABCDEF"), [c[k + "5"][1] for k in "ABCDEF"])
check("every other cell, width, merge, sheet unchanged", not only_new(b, a, "Rent 2026", 5), only_new(b, a, "Rent 2026", 5))
check("table grew to the new row", a["Rent 2026"]["tables"] == {"Rent": "A2:F5"}, a["Rent 2026"]["tables"])
good, diff = others_same(orig, f, ["xl/worksheets/sheet1.xml", "xl/tables/table1.xml"])
check("only sheet1 and the table part changed, the rest byte for byte", good, diff)
check("autofilter ref matches table", b'<autoFilter ref="A2:F5"' in parts(f)["xl/tables/table1.xml"])
check("zip and XML valid, rows in order", valid(f))
add(f, ["4", "today", "1,200.50", "", "x", "y"])
c = look(f)["Rent 2026"]["cells"]
check("second add: row 6, today as date, thousands as number",
      (c["A6"][0], c["C6"][0], c["D6"][0], c["E6"][0], c["F6"][0]) == (4, 1200.5, None, "=C6-D6", "=F5+E6") and isinstance(c["B6"][0], datetime.datetime),
      [c[k + "6"][0] for k in "ABCDEF"])
check("still valid", valid(f) and look(f)["Rent 2026"]["tables"] == {"Rent": "A2:F6"})

# ---- as Excel writes it: shared strings, shared formulas, spans, dimension, first sheet not named sheet1
def excel_like(path, rows_xml, strings, dim="A1:C3", extra="", first="worksheets/sheet7.xml"):
    M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"; R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    build(path, table=False)
    with zipfile.ZipFile(path) as z: old = {n: z.read(n) for n in z.namelist()}
    old["xl/workbook.xml"] = f'<workbook xmlns="{M}" xmlns:r="{R}"><sheets><sheet name="Zed" sheetId="7" r:id="rId9"/><sheet name="Other" sheetId="1" r:id="rId1"/></sheets></workbook>'.encode()
    old["xl/_rels/workbook.xml.rels"] = old["xl/_rels/workbook.xml.rels"].replace(b"</Relationships>", f'<Relationship Id="rId9" Type="{R}/worksheet" Target="{first}"/></Relationships>'.encode())
    old["xl/" + first] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="{M}"><dimension ref="{dim}"/><sheetData>{rows_xml}</sheetData>{extra}</worksheet>'.encode()
    old["xl/sharedStrings.xml"] = (f'<sst xmlns="{M}">' + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>").encode()
    with zipfile.ZipFile(path, "w") as z:
        for n, d in old.items(): z.writestr(n, d)
def sheet_xml(path, n="xl/worksheets/sheet7.xml"): return parts(path)[n].decode()

x = tmp / "excel.xlsx"
excel_like(x, '<row r="1" spans="1:3"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="C1" t="s"><v>2</v></c></row>'
              '<row r="2" spans="1:3" ht="20" customHeight="1"><c r="A2" s="1" t="s"><v>3</v></c><c r="B2"><v>5</v></c><c r="C2"><f t="shared" ref="C2:C3" si="0">B2*$B$2+LEN("A1")</f><v>25</v></c></row>'
              '<row r="3" spans="1:3"><c r="A3" t="s"><v>3</v></c><c r="B3"><v>6</v></c><c r="C3"><f t="shared" si="0"/><v>30</v></c></row>',
           ["Item", "Qty", "Cost", "nail"])
shutil.copy(x, orig)
add(x, ["screw &amp; <co>", "007", ""])
s = sheet_xml(x)
check("first sheet found through the workbook, not by name", '<row r="4"' in s and "keep me" not in s)
check("shared formula worked out and shifted, quotes and $ kept", '<f ca="1">B4*$B$2+LEN("A1")</f>' in s, s[-400:])
check("dimension updated", '<dimension ref="A1:C4"/>' in s)
check("text escaped, leading zero stays text", "screw &amp;amp; &lt;co&gt;" in s and '>007</t>' in s, s[-400:])
good, diff = others_same(orig, x, ["xl/worksheets/sheet7.xml"]); check("only that sheet changed", good, diff)
check("valid", valid(x))

# totals
t = tmp / "totals.xlsx"
def totals_book(blank):
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["Name", "Amount"]); ws.append(["a", 5]); ws.append(["b", 6])
    if blank: ws.append([None, None])
    n = ws.max_row + (1)
    ws.cell(n, 1, "Total"); ws.cell(n, 2, f"=SUM(B2:B{n-1})"); wb.save(t)
    return n
totals_book(False); before = t.read_bytes()
try: add(t, ["c", "7"]); check("totals row right under the data: refused", False)
except Err as e: check("totals row right under the data: refused, file untouched", "totals" in str(e) and t.read_bytes() == before, str(e))
n = totals_book(True)
ws_row = add(t, ["c", "7"]); w = openpyxl.load_workbook(t).active
check("blank row above the total is used, total kept", ws_row == 4 and w["B4"].value == 7 and w["B5"].value == "=SUM(B2:B4)", (ws_row, w["B5"].value))

# pre-filled formulas down the sheet
q = tmp / "template.xlsx"; wb = openpyxl.Workbook(); ws = wb.active; ws.append(["Qty", "Price", "Total"]); ws.append([1, 2, "=A2*B2"])
for i in range(3, 30): ws.cell(i, 3, f"=A{i}*B{i}"); ws.cell(i, 1).number_format = "0.00"
wb.save(q)
r = add(q, ["3", "4", ""]); w = openpyxl.load_workbook(q).active
check("formulas pre-filled further down are not data: row 3 used, its formula kept",
      r == 3 and (w["A3"].value, w["B3"].value, w["C3"].value, w["A3"].number_format) == (3, 4, "=A3*B3", "0.00"), (r, w["C3"].value))
check("valid", valid(q))

# no header
h = tmp / "nohead.xlsx"; wb = openpyxl.Workbook(); ws = wb.active; ws.append([1, 10.5]); ws.append([2, 11]); wb.save(h)
with zipfile.ZipFile(h) as z: lay = ns["sheet_layout"](z)
check("no header: none claimed", lay["header"] == {} and lay["columns"] == [0, 1], lay["header"])
add(h, ["3", "12", "extra"]); w = openpyxl.load_workbook(h).active
check("no header: row 3 in order, extra carries on right", [c.value for c in w[3]] == [3, 12, "extra"], [c.value for c in w[3]])
check("valid", valid(h))
# empty sheet
e = tmp / "empty.xlsx"; openpyxl.Workbook().save(e)
r = add(e, ["rent", "950"]); w = openpyxl.load_workbook(e).active
check("empty sheet: row 1", r == 1 and [c.value for c in w[1]] == ["rent", 950], r)
check("valid", valid(e))
# header only
h2 = tmp / "headonly.xlsx"; wb = openpyxl.Workbook(); ws = wb.active; ws.append(["Client", "Paid"]); ws["A1"].font = Font(b=True); wb.save(h2)
add(h2, ["Kim", "20"]); w = openpyxl.load_workbook(h2).active
check("header only: row 2, not styled like the heading", (w["A2"].value, w["B2"].value, w["A2"].font.b) == ("Kim", 20, False))
# nothing to add
try: add(h2, ["", ""]); check("nothing to add is refused", False)
except Err: check("nothing to add is refused", True)
# merged cells on the next row
m = tmp / "merged.xlsx"; wb = openpyxl.Workbook(); ws = wb.active; ws.append(["A", "B"]); ws.append(["x", "y"]); ws.merge_cells("A3:B3"); wb.save(m)
try: add(m, ["1", "2"]); check("merged next row refused", False)
except Err as err: check("merged next row refused", "merged" in str(err))
# read only file stands in for a locked one
ro = tmp / "locked.xlsx"; shutil.copy(h2, ro)
import builtins
real = builtins.open
def nope(p, mode="r", *a, **k):
    if str(p) == str(ro) and "+" in mode: raise PermissionError(13, "locked")
    return real(p, mode, *a, **k)
builtins.open = nope
said = ns["write_row"](ro, ["z", "1"], "z")
builtins.open = real
check("open in Excel: says so plainly", "open in Excel" in said, said)
check("no temp files left", not list(tmp.glob("*.tmp")))
said = ns["write_row"](h2, ["Lee", "30"], "Client: Lee, Paid: 30")
kind, kept, where = ns["UNDO"][-1]
shutil.copy(kept, where)
check("undo copy puts the old file back", said.startswith("Added to headonly.xlsx") and openpyxl.load_workbook(h2).active.max_row == 2, said)

# ---- words into columns
rv = ns["row_values"]; header = {0: "Unit", 1: "Date", 2: "Amount", 3: "Net"}
AI["answer"] = 'Here: ["3", "12/25/2026", 950, ""]'
check("AI list used", rv("unit 3 paid 950 today", header, {3}) == ["3", "12/25/2026", "950", ""], rv("unit 3 paid 950 today", header, {3}))
for bad in ("", "no idea", '["1","2"]', '[["a"],"b","c","d"]', '["","","",""]', "[oops"):
    AI["answer"] = bad
    got = rv("3, today, 950", header, {3})
    check("bad AI answer %r falls back to commas" % bad, got == ["3", "today", "950", ""], got)
AI["answer"] = ""
check("thousands comma is not a split", rv("3, today, 1,200", header, {3}) == ["3", "today", "1,200", ""], rv("3, today, 1,200", header, {3}))
check("too many parts stay together", rv("a, b, c, d, e", {0: "A", 1: "B"}, set()) == ["a", "b, c, d, e"])
check("no header: one per comma", rv("a, b, c", {}, set()) == ["a", "b", "c"])
sf = ns["shift_formula"]
for src, want in (("SUM($C$2:C5)", "SUM($C$2:C6)"), ("Sheet2!A1+'My A1'!B$2", "Sheet2!A2+'My A1'!B$2"), ("Rent[@Amount]*LOG10(A1)", "Rent[@Amount]*LOG10(A2)"),
                  ('IF(A9="B7","",A9)', 'IF(A10="B7","",A10)'), ("AB1!C3+SUM(A:A)", "AB1!C4+SUM(A:A)")):
    check("shift " + src, sf(src, 1) == want, sf(src, 1))
print("%d/%d END" % (sum(ok), len(ok)))
