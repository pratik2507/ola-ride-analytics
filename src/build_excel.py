"""Build the Excel dashboard (formulas, not pasted values).   Run:  python src/build_excel.py"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from run import ROOT, build

RUST, INK, MUTED = "B5482A", "1F1E1A", "6B675F"
F = lambda **k: Font(name="Arial", **{"size": 10, "color": INK, **k})
HEAD = PatternFill("solid", fgColor="F1ECE6")
LINE = Border(bottom=Side(style="thin", color="D8D4C8"))
VEHICLES = ["Auto", "Bike", "Mini", "Prime Sedan", "Prime SUV"]


def table_head(ws, row, col, names):
    for i, n in enumerate(names):
        c = ws.cell(row, col + i, n); c.font = F(bold=True, color=MUTED); c.fill = HEAD; c.border = LINE
        c.alignment = Alignment(horizontal="left" if i == 0 else "right", wrap_text=True, vertical="center")


def put(ws, ref, value, fmt=None, **font):
    ws[ref] = value; ws[ref].font = F(**font)
    if fmt: ws[ref].number_format = fmt


def chart(kind, title, ws, values, cats, anchor, w=17.5, h=7.6, fmt="#,##0"):
    ch = kind(); ch.title = title; ch.title.overlay = False; ch.legend = None; ch.roundedCorners = False
    ch.width, ch.height = w, h
    ch.add_data(values, titles_from_data=True); ch.set_categories(cats)
    ch.x_axis.delete = ch.y_axis.delete = False; ch.y_axis.number_format = fmt
    ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6E2DA", w=6350))
    s = ch.series[0]
    if kind is BarChart:
        ch.gapWidth = 40; s.graphicalProperties.solidFill = RUST
    else:
        s.graphicalProperties.line.solidFill = RUST; s.graphicalProperties.line.width = 25000; s.smooth = False
    ws.add_chart(ch, anchor)


def main() -> None:
    con = build()
    data = pd.read_sql("""SELECT month, vehicle_type, hour, COUNT(*) AS bookings, SUM(is_completed) AS completed,
                                 COALESCE(SUM(fare), 0) AS revenue, ROUND(COALESCE(SUM(distance_km), 0), 1) AS km
                          FROM v_rides GROUP BY month, vehicle_type, hour ORDER BY month, vehicle_type, hour""", con)
    reasons = pd.read_sql("""SELECT month, vehicle_type, cancelled_by, cancel_reason, COUNT(*) AS rides FROM v_rides
                             WHERE cancelled_by IS NOT NULL GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 3, 4""", con)
    wb = Workbook(); ws = wb.active; ws.title = "Dashboard"
    d, c, n = wb.create_sheet("Data"), wb.create_sheet("Cancellations"), wb.create_sheet("Notes")
    for sheet, df, widths in ((d, data, [11, 14, 8, 11, 11, 11, 11]), (c, reasons, [11, 14, 14, 26, 9])):
        table_head(sheet, 1, 1, list(df.columns))
        for r, row in enumerate(df.itertuples(index=False), 2):
            for k, v in enumerate(row, 1):
                sheet.cell(r, k, v).font = F()
        for k, w in enumerate(widths, 1): sheet.column_dimensions[get_column_letter(k)].width = w
        sheet.freeze_panes = "A2"; sheet.auto_filter.ref = sheet.dimensions
    last, clast = len(data) + 1, len(reasons) + 1
    months = sorted(data.month.unique())

    ws.sheet_view.showGridLines = False
    for k, w in zip("ABCDEFGHIJKLMN", [2, 24, 17, 16, 17, 16, 3, 14, 13, 13, 13, 13, 13, 2]): ws.column_dimensions[k].width = w
    put(ws, "B1", "Ola ride analytics, 2025", size=18, bold=True); ws.row_dimensions[1].height = 30
    put(ws, "B2", "Synthetic booking data. Change the two yellow cells: every number and chart follows.", color=MUTED)
    for ref, label, val in (("B4", "Vehicle type", "All"), ("B5", "Month", "All")):
        put(ws, ref, label, bold=True)
        cell = ws["C" + ref[1]]; cell.value = val; cell.font = F(bold=True, color="0000FF"); cell.fill = PatternFill("solid", fgColor="FFF2B3"); cell.alignment = Alignment(horizontal="center")
    for lst, ref in ((["All"] + VEHICLES, "C4"), (["All"] + months, "C5")):
        dv = DataValidation(type="list", formula1='"' + ",".join(lst) + '"', allow_blank=False); ws.add_data_validation(dv); dv.add(ref)

    VEH, MON = 'IF($C$4="All","*",$C$4)', 'IF($C$5="All","*",$C$5)'
    rng = lambda col: f"Data!${col}$2:${col}${last}"
    total = lambda col, veh=VEH, mon=MON, hr="": f"SUMIFS({rng(col)},{rng('B')},{veh},{rng('A')},{mon}{hr})"

    kpis = [("Bookings", f"={total('D')}", "#,##0"), ("Completed rides", f"={total('E')}", "#,##0"),
            ("Completion rate", "=IF(B8=0,0,C8/B8)", "0.0%"), ("Revenue (₹)", f"={total('F')}", "#,##0"),
            ("Average fare (₹)", "=IF(C8=0,0,E8/C8)", "#,##0.0")]
    for k, (name, f, fmt) in enumerate(kpis):
        col = "BCDEF"[k]
        put(ws, f"{col}7", name, color=MUTED, size=9); put(ws, f"{col}8", f, fmt, size=16, bold=True)
        ws[f"{col}7"].alignment = ws[f"{col}8"].alignment = Alignment(horizontal="left")
        ws[f"{col}8"].border = LINE
    ws.row_dimensions[8].height = 26

    table_head(ws, 10, 2, ["Hour", "Bookings", "Completed", "Revenue (₹)", "Avg fare (₹)"])
    for h in range(24):
        r = 11 + h; hr = f",{rng('C')},{h}"
        put(ws, f"B{r}", f"{h:02d}:00"); put(ws, f"C{r}", f"={total('D', hr=hr)}", "#,##0"); put(ws, f"D{r}", f"={total('E', hr=hr)}", "#,##0")
        put(ws, f"E{r}", f"={total('F', hr=hr)}", "#,##0"); put(ws, f"F{r}", f"=IF(D{r}=0,0,E{r}/D{r})", "#,##0.0")
    table_head(ws, 36, 2, ["Month", "Bookings", "Completed", "Revenue (₹)", "Avg fare (₹)"])
    for k, m in enumerate(months):
        r = 37 + k
        put(ws, f"B{r}", m)
        for col, src in (("C", "D"), ("D", "E"), ("E", "F")): put(ws, f"{col}{r}", f"={total(src, mon=f'$B{r}')}", "#,##0")
        put(ws, f"F{r}", f"=IF(D{r}=0,0,E{r}/D{r})", "#,##0.0")
    table_head(ws, 50, 2, ["Vehicle type", "Bookings", "Completion", "Revenue (₹)", "Revenue share"])
    for k, v in enumerate(VEHICLES):
        r = 51 + k
        put(ws, f"B{r}", v); put(ws, f"C{r}", f"={total('D', veh=f'$B{r}')}", "#,##0")
        put(ws, f"D{r}", f"=IF(C{r}=0,0,{total('E', veh=f'$B{r}')}/C{r})", "0.0%")
        put(ws, f"E{r}", f"={total('F', veh=f'$B{r}')}", "#,##0"); put(ws, f"F{r}", f"=IF(SUM($E$51:$E$55)=0,0,E{r}/SUM($E$51:$E$55))", "0.0%")
    table_head(ws, 57, 2, ["Cancellation reason", "By", "Rides", "Share"])
    top = reasons.groupby(["cancelled_by", "cancel_reason"]).rides.sum().sort_values(ascending=False).index
    for k, (who, why) in enumerate(top):
        r = 58 + k
        put(ws, f"B{r}", why); put(ws, f"C{r}", who); ws[f"C{r}"].alignment = Alignment(horizontal="right")
        cr = lambda col: f"Cancellations!${col}$2:${col}${clast}"
        put(ws, f"D{r}", f"=SUMIFS({cr('E')},{cr('B')},{VEH},{cr('A')},{MON},{cr('C')},$C{r},{cr('D')},$B{r})", "#,##0")
        put(ws, f"E{r}", f"=IF(SUM($D$58:$D$67)=0,0,D{r}/SUM($D$58:$D$67))", "0.0%")
    put(ws, "B49", "Vehicle table follows the month filter only. Month table follows the vehicle filter only.", size=9, color=MUTED)

    R = lambda col, a, b: Reference(ws, min_col=col, min_row=a, max_row=b)
    chart(BarChart, "Bookings by hour", ws, R(3, 10, 34), R(2, 11, 34), "H7")
    chart(LineChart, "Average fare by hour (₹)", ws, R(6, 10, 34), R(2, 11, 34), "H22")
    chart(LineChart, "Revenue by month (₹)", ws, R(5, 36, 48), R(2, 37, 48), "H37")
    chart(BarChart, "Revenue by vehicle type (₹)", ws, R(5, 50, 55), R(2, 51, 55), "H52")

    n.column_dimensions["A"].width = 110
    for r, (t, b) in enumerate([("About this workbook", True), ("Source: data/raw/*.csv in this repository, cleaned by sql/02_clean.sql. The data is synthetic and does not describe Ola's real business.", False),
                                ("Data sheet: one row per month, vehicle type and hour. Cancellations sheet: one row per month, vehicle type and reason.", False),
                                ("Completion rate = completed rides / all bookings. Average fare = revenue / completed rides.", False),
                                ("Rebuild with: python src/build_excel.py", False)], 1):
        n.cell(r, 1, t).font = F(bold=b, size=13 if b else 10); n.cell(r, 1).alignment = Alignment(wrap_text=True)
    ws.page_setup.orientation = "portrait"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    (ROOT / "excel").mkdir(exist_ok=True)
    wb.save(ROOT / "excel" / "ola_dashboard.xlsx")


if __name__ == "__main__":
    main()
