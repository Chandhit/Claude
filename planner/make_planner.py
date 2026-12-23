#!/usr/bin/env python3
"""A4 printable 2027 planner, laid out after the MUJI A6 monthly/weekly diary.

Needs: pip install reportlab pypdf ; apt-get install fonts-urw-base35
Run:   python3 make_planner.py      ->  planner-2027-A4.pdf
       python3 make_planner.py a5   ->  planner-2027-A5-fold.pdf
       python3 make_planner.py a5-pages  ->  planner-2027-A5-in-order.pdf
The A5 fold file is A4 landscape: print double-sided, flip on SHORT edge, take the
sheets four at a time, fold each set in half, and stack the 11 folded sections.
Odd pages are right-hand pages; every spread is an even page plus the next odd one.
"""
import calendar
import datetime as dt
import io
import os
import sys
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter, Transformation
from festivals import FESTIVALS

YEAR = 2027
PAGES = 176                   # same as MUJI: 88 sheets
SECTION = 16                  # A5 pages per folded section (4 sheets of A4)
MODE = sys.argv[1] if len(sys.argv) > 1 else "a4"      # a4, a5 (fold) or a5-pages
A5_FOLD, A5 = MODE == "a5", MODE.startswith("a5")
# the in-order A5 planner starts early, from the week of 23 December 2026
START = dt.date(2026, 12, 23) if MODE == "a5-pages" else dt.date(YEAR, 1, 1)
SCALE = 0.5 ** 0.5 if A5 else 1
GRID_MM = 5 / SCALE           # always 5 mm on paper
MONTH_FEST, WEEK_FEST = (9.4, 11) if A5 else (7.5, 8.5)
INNER, OUTER = 12, 8          # binding-side and outside margins, mm
W, H = 210, 297
FONTS = "/usr/share/fonts"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"planner-{YEAR}-{ {'a4': 'A4', 'a5': 'A5-fold', 'a5-pages': 'A5-in-order'}[MODE] }.pdf")

INK, SOFT, SUN = HexColor("#4a4a4a"), HexColor("#6e6e6e"), HexColor("#a9a9a9")
RULE, GRID, RED = HexColor("#8f8f8f"), HexColor("#cfcfca"), HexColor("#b5484a")
PAPER, COVER, COVER_INK = HexColor("#ffffff"), HexColor("#c5c4c2"), HexColor("#f4f4f2")
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
CAL = calendar.Calendar(0)

for name, f in (("Sans", "Regular"), ("Sans-Bold", "Bold")):
    face = pdfmetrics.EmbeddedType1Face(f"{FONTS}/type1/urw-base35/NimbusSans-{f}.afm",
                                        f"{FONTS}/X11/Type1/NimbusSans-{f}.pfb")
    pdfmetrics.registerTypeFace(face)
    pdfmetrics.registerFont(pdfmetrics.Font(name, face.name, "WinAnsiEncoding"))

buf = io.BytesIO()
c = canvas.Canvas(buf, pagesize=(A4[0] * SCALE, A4[1] * SCALE))
c.scale(SCALE, SCALE)
c.setTitle(f"{YEAR} Monthly and Weekly Planner (A4)")
page = 1


def text(x, y, s, size, color=INK, align="l", font="Sans", light=0.0, bg=PAPER, space=0):
    """Draw at x,y mm from the top left (baseline). light thins the strokes."""
    s = str(s)
    w = pdfmetrics.stringWidth(s, font, size) + space * (len(s) - 1)
    px = x * mm - {"l": 0, "c": w / 2, "r": w}[align]
    t = c.beginText(px, (H - y) * mm)
    t.setFont(font, size)
    t.setCharSpace(space)
    t.setFillColor(color)
    if light:
        c.setLineWidth(size * light)
        t.setStrokeColor(bg)
        t.setTextRenderMode(2)
    t.textOut(s)
    t.setTextRenderMode(0)
    c.drawText(t)


def line(x1, y1, x2, y2, w=0.4, color=RULE, dash=None):
    c.setStrokeColor(color)
    c.setLineWidth(w)
    c.setDash(*dash) if dash else c.setDash()
    c.line(x1 * mm, (H - y1) * mm, x2 * mm, (H - y2) * mm)
    c.setDash()


def next_page():
    global page
    c.showPage()
    page += 1
    if page <= PAGES:                         # otherwise save() adds a stray page
        c.scale(SCALE, SCALE)


def edges():
    """Left and right content edges for the current page."""
    return (INNER, W - OUTER) if page % 2 else (OUTER, W - INNER)


def grid_page():
    for i in range(1, int(W / GRID_MM - .01) + 1):
        line(i * GRID_MM, 0, i * GRID_MM, H, 0.3, GRID)
    for i in range(1, int(H / GRID_MM - .01) + 1):
        line(0, i * GRID_MM, W, i * GRID_MM, 0.3, GRID)
    next_page()


def mini(x, y, year, month, cw, rh, size, sunday, title, title_size, title_gap, box=None):
    """Small month calendar; box is a date whose week gets outlined."""
    text(x if len(title) > 2 else x, y, title, title_size, INK)
    y += title_gap
    for i, d in enumerate("MTWTFSS"):
        text(x + cw * (i + .5), y, d, size, sunday if i == 6 else SOFT, "c")
    y += rh * 1.05
    for week in CAL.monthdatescalendar(year, month):
        for i, d in enumerate(week):
            if d.month == month:
                text(x + cw * (i + .5), y, d.day, size, sunday if i == 6 else INK, "c")
        if box in week:
            c.setStrokeColor(SOFT)
            c.setLineWidth(.4)
            c.rect((x - .6) * mm, (H - y - .9) * mm, (cw * 7 + 1.2) * mm, rh * .98 * mm)
        y += rh


def cover():
    c.setFillColor(COVER)
    c.rect(0, 0, *A4, stroke=0, fill=1)
    text(W * .876, H * .52, YEAR, 72, COVER_INK, "r", light=.02, bg=COVER, space=1.5)
    next_page()


def three_years():
    x0, x1 = edges()
    pitch = (x1 - x0 + 2) / 6
    for k, yr in enumerate((YEAR - 1, YEAR, YEAR + 1)):
        top = 21 + k * 92.5
        text(x0, top, yr, 23, INK, light=.03)
        line(x0, top + 3, x1, top + 3)
        for m in range(12):
            mini(x0 + pitch * (m % 6), top + 11 + 34.5 * (m // 6), yr, m + 1,
                 4.25, 3.6, 6.8, RED, calendar.month_name[m + 1], 8.5, 4.4)
    next_page()


def year_plan():
    for half in (0, 6):
        x0, x1 = edges()
        top, head, row, num = 14.2, 8.6, 8.62, 7
        bottom = top + head + 31 * row
        cw = (x1 - x0 - num) / 6
        if half == 0:
            text(x0, top - 1.8, YEAR, 23, INK, light=.03)
        for y in (top, top + head, bottom):
            line(x0, y, x1, y)
        for x in [x0] + [x0 + num + cw * i for i in range(7)]:
            line(x, top, x, bottom)
        for d in range(1, 32):
            y = top + head + row * d
            if d < 31:
                line(x0, y, x1, y, .35, RULE, (.6, 1.1))
            text(x0 + num - 1.8, y - 3.1, d, 7.5, SOFT, "r")
            for i in range(6):
                m = half + i + 1
                if d <= calendar.monthrange(YEAR, m)[1]:
                    wd = dt.date(YEAR, m, d).weekday()
                    text(x0 + num + cw * i + 1.4, y - 3.1, "MTWTFSS"[wd], 7.5, RED if wd == 6 else SOFT)
        for i in range(6):
            text(x0 + num + cw * (i + .5), top + 5.9, half + i + 1, 12.5, INK, "c")
        next_page()


def wrap(s, size, width):
    lines = []
    for w in s.split():
        if lines and pdfmetrics.stringWidth(lines[-1] + " " + w, "Sans", size) <= width * mm:
            lines[-1] += " " + w
        else:
            lines.append(w)
    return lines


def month_spread(year, month):
    weeks = CAL.monthdatescalendar(year, month)
    top, row = 19, 45
    for side in (0, 1):
        x0, x1 = edges()
        cw = (x1 - x0) / 4
        cols = [None, 0, 1, 2] if side == 0 else [3, 4, 5, 6]
        if side == 0:
            text(x0, 16.2, month, 43, INK, light=.025)
            off = pdfmetrics.stringWidth(str(month), "Sans", 43) / mm + 3
            text(x0 + off, 16.2, calendar.month_name[month], 16, INK, light=.02)
            if year != YEAR:                  # tell it apart from the same month in YEAR
                text(x0 + off, 9.3, year, 11, SOFT)
        for i in range(5):
            line(x0 + cw * i, top, x0 + cw * i, top + 6 * row)
        for r in range(7):
            # the blank notes column on the left has no inner rules
            line(x0 + (cw if side == 0 and 0 < r < 6 else 0), top + r * row, x1, top + r * row)
        for i, wd in enumerate(cols):
            if wd is None:
                continue
            x = x0 + cw * i
            text(x + cw / 2, 16.2, DAYS[wd], 12, SUN if wd == 6 else INK, "c", "Sans-Bold")
            for r, week in enumerate(weeks):
                d = week[wd]
                if d.month != month:
                    continue
                y = top + r * row
                text(x + 2.2, y + 7.8, d.day, 19, SUN if wd == 6 else INK, light=.02)
                yy = y + 5
                for f in FESTIVALS.get(d, []):
                    for ln in wrap(f, MONTH_FEST, cw - 13.5):
                        text(x + 12.5, yy, ln, MONTH_FEST, RED)
                        yy += MONTH_FEST * .43
                    yy += .8
        next_page()


def week_spread(mon):
    x0, x1 = edges()
    top, row = 37, 36.6
    text(x0 + 1, 34.2, mon.month, 34, INK, light=.025)
    off = pdfmetrics.stringWidth(str(mon.month), "Sans", 34) / mm + 4
    text(x0 + 1 + off, 34.2, f"week {mon.isocalendar()[1]}", 16.5, INK, light=.02)
    nxt = (mon.replace(day=1) + dt.timedelta(32)).replace(day=1)
    for k, first in enumerate((mon.replace(day=1), nxt)):
        mini(x1 - 78.5 + 42 * k, 7, first.year, first.month, 5.2, 4, 7.6, SUN,
             str(first.month), 11, 4.6, mon if k == 0 else None)
    for i in range(7):
        d, y = mon + dt.timedelta(i), top + i * row
        ink = SUN if i == 6 else INK
        line(x0 + 1, y, x1, y)
        for tick in (17, 77, 137):
            c.setFillColor(INK)
            c.circle((x0 + tick) * mm, (H - y) * mm, .7, stroke=0, fill=1)
        cx = x0 + 7
        text(cx, y + 15.8, d.day, 22.5, ink, "c", light=.025)
        line(cx - 4.9, y + 17.3, cx + 4.9, y + 17.3, .4, SUN if i == 6 else RULE)
        text(cx, y + 22.6, DAYS[i], 11.5, ink, "c", light=.015)
        text(x0 + 18.5, y + 5, " · ".join(FESTIVALS.get(d, [])), WEEK_FEST, RED)
    next_page()
    grid_page()


cover()
next_page()                                   # inside front cover, blank
three_years()
year_plan()
for m in range(START.month if START.year < YEAR else 13, 13):
    month_spread(START.year, m)
for m in range(1, 13):
    month_spread(YEAR, m)
mon = START - dt.timedelta(START.weekday())
while mon.year <= YEAR:
    week_spread(mon)
    mon += dt.timedelta(7)
first_notes = page
while page <= PAGES:                          # grid note pages to the end
    grid_page()
c.save()

if A5_FOLD:
    src = PdfReader(buf).pages
    out = PdfWriter()
    half = A4[1] / 2
    for base in range(0, PAGES, SECTION):
        for s in range(0, SECTION // 2, 2):
            # front then back of one sheet, as (left, right) page numbers in the section
            for left, right in ((SECTION - s, 1 + s), (2 + s, SECTION - 1 - s)):
                side = out.add_blank_page(A4[1], A4[0])
                side.merge_page(src[base + left - 1])
                side.merge_transformed_page(src[base + right - 1], Transformation().translate(half, 0))
    out.compress_identical_objects()
    for side in out.pages:
        side.compress_content_streams()
    out.add_metadata({"/Title": f"{YEAR} Monthly and Weekly Planner (A5, fold)"})
    out.write(OUT)
else:
    with open(OUT, "wb") as f:
        f.write(buf.getvalue())
print(OUT, PAGES, "pages; notes start on", first_notes)
