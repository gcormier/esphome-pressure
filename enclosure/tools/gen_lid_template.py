#!/usr/bin/env python3
"""Drill template for the two SDP810 hose holes in the Hammond 1593V lid.

Writes enclosure/lid-sdp810/lid-sdp810.{svg,dxf,pdf}, all 1:1 in mm, as seen from
OUTSIDE the box looking down on the lid (same view as the KiCad front view of the main board:
board +X = right = SFP/module end, board +Y = down = sensor panel side).

Lid numbers come from Hammond drawing 1593V REV 29.06.2023, TOP VIEW and SECTION G-G:
  outer 105.00 x 60.00, label inlay 92.00 x 51.00 x 0.75 deep, centred.
Both holes fall inside the inlay, so the template is cut on the inlay line and dropped
into the recess: it registers itself, no measuring.

Hole positions come from gen_panels.py (SDP_HIGH / SDP_LOW, board centred in the box).
The PDF needs reportlab; the SVG and DXF don't.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gen_panels import SDP_HIGH, SDP_LOW, XC, BOARD_N, BOARD_S, OUT  # noqa: E402

LID_L, LID_W = 105.0, 60.0      # drawing, TOP VIEW
INLAY_L, INLAY_W = 92.0, 51.0   # drawing, TOP VIEW (centred), 0.75 deep (SECTION G-G)
HOLE_D = 6.0                    # barb dia 5.2 + clearance; see enclosure/README.md
YC = (BOARD_N + BOARD_S) / 2

# Hole offsets from the lid centre, + right (SFP end), + down (sensor panel side)
HOLES = [('HIGH', SDP_HIGH[0] - XC, SDP_HIGH[1] - YC),
         ('LOW', SDP_LOW[0] - XC, SDP_LOW[1] - YC)]

for _, dx, dy in HOLES:
    assert abs(dx) + HOLE_D / 2 < INLAY_L / 2 and abs(dy) + HOLE_D / 2 < INLAY_W / 2, \
        'hole leaves the inlay; the drop-in registration no longer works'

DIR = os.path.join(OUT, 'lid-sdp810')
NAME = 'lid-sdp810'

# A4 portrait; everything sits inside the Letter area too, so either prints at 100 %.
PAGE_W, PAGE_H = 210.0, 297.0
CX, CY = PAGE_W / 2, 90.0       # lid centre on the page


def svg():
    o = []
    a = o.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W}mm" height="{PAGE_H}mm" '
      f'viewBox="0 0 {PAGE_W} {PAGE_H}" font-family="Helvetica, Arial, sans-serif">')
    a(f'<rect width="{PAGE_W}" height="{PAGE_H}" fill="white"/>')
    # lid outline (reference only; the ends are rounded caps on the real part)
    a(f'<rect x="{CX - LID_L / 2}" y="{CY - LID_W / 2}" width="{LID_L}" height="{LID_W}" rx="2" '
      f'fill="none" stroke="#999" stroke-width="0.25" stroke-dasharray="2 1.5"/>')
    # inlay = cut line
    a(f'<rect x="{CX - INLAY_L / 2}" y="{CY - INLAY_W / 2}" width="{INLAY_L}" height="{INLAY_W}" '
      f'fill="none" stroke="black" stroke-width="0.3"/>')
    # centre marks
    a(f'<path d="M{CX - 3} {CY}h6M{CX} {CY - 3}v6" stroke="#999" stroke-width="0.2"/>')
    for name, dx, dy in HOLES:
        x, y = CX + dx, CY + dy
        a(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{HOLE_D / 2}" fill="none" stroke="black" stroke-width="0.3"/>')
        a(f'<path d="M{x - 4.5:.3f} {y:.3f}h9M{x:.3f} {y - 4.5:.3f}v9" stroke="black" stroke-width="0.15"/>')
        a(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="0.4" fill="black"/>')
        a(f'<text x="{x:.3f}" y="{y - 11:.3f}" font-size="2.6" text-anchor="middle">{name}</text>')
        a(f'<text x="{x:.3f}" y="{y - 8.4:.3f}" font-size="1.7" text-anchor="middle">x {dx:+.2f}</text>')
        a(f'<text x="{x:.3f}" y="{y - 6.2:.3f}" font-size="1.7" text-anchor="middle">y {dy:+.2f}</text>')
    # side labels (inside the inlay so they survive the cut)
    a(f'<text x="{CX}" y="{CY - INLAY_W / 2 + 4}" font-size="2.6" text-anchor="middle">'
      f'POWER PANEL SIDE (USB, 24VAC)</text>')
    a(f'<text x="{CX - 25}" y="{CY + INLAY_W / 2 - 2.5}" font-size="2.6" text-anchor="middle">'
      f'SENSOR PANEL SIDE</text>')
    a(f'<text transform="translate({CX + INLAY_L / 2 - 3} {CY}) rotate(90)" font-size="2.6" '
      f'text-anchor="middle">SFP / MODULE END</text>')
    a(f'<text x="{CX - INLAY_L / 2 + 3}" y="{CY - 14}" font-size="2.2">SDP810 lid template, 1593V</text>')
    a(f'<text x="{CX - INLAY_L / 2 + 3}" y="{CY - 11}" font-size="1.8">Seen from outside (top). '
      f'Cut on the solid line,</text>')
    a(f'<text x="{CX - INLAY_L / 2 + 3}" y="{CY - 8.4}" font-size="1.8">drop into the label recess, '
      f'centre-punch, drill Ø{HOLE_D:g}.</text>')
    a(f'<text x="{CX - INLAY_L / 2 + 3}" y="{CY - 5.8}" font-size="1.8">Offsets in mm from lid '
      f'centre (+ right, + down).</text>')
    # scale check
    sx, sy = CX - 50, CY + LID_W / 2 + 12
    a(f'<path d="M{sx} {sy}h100M{sx} {sy - 2}v4M{sx + 50} {sy - 2}v4M{sx + 100} {sy - 2}v4" '
      f'stroke="black" stroke-width="0.3"/>')
    a(f'<text x="{CX}" y="{sy + 5}" font-size="2.6" text-anchor="middle">'
      f'Print at 100 % (no scaling). This bar must measure 100.0 mm.</text>')
    a(f'<text x="{CX}" y="{CY - LID_W / 2 - 3}" font-size="2" fill="#777" text-anchor="middle">'
      f'dashed: lid outer 105 x 60 (reference)   solid: label inlay 92 x 51 (cut line)</text>')
    a('</svg>')
    return '\n'.join(o) + '\n'


def dxf():
    """R12 DXF, origin = lid centre, Y up (so the sensor panel side is -Y)."""
    ents = []

    def line(x0, y0, x1, y1, layer):
        ents.append(f'0\nLINE\n8\n{layer}\n10\n{x0:.4f}\n20\n{y0:.4f}\n11\n{x1:.4f}\n21\n{y1:.4f}')

    def rect(w, h, layer):
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        for i in range(4):
            line(*pts[i], *pts[(i + 1) % 4], layer)

    rect(LID_L, LID_W, 'LID_OUTLINE_REF')
    rect(INLAY_L, INLAY_W, 'INLAY')
    for _, dx, dy in HOLES:
        ents.append(f'0\nCIRCLE\n8\nHOLES\n10\n{dx:.4f}\n20\n{-dy:.4f}\n40\n{HOLE_D / 2:.4f}')
    return ('0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n'
            '0\nSECTION\n2\nENTITIES\n' + '\n'.join(ents) + '\n0\nENDSEC\n0\nEOF\n')


def pdf(path):
    try:
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas
    except ImportError:
        print('reportlab not installed: skipped the PDF')
        return False
    # Direct reportlab drawing (y up, so flip the SVG y)
    c = canvas.Canvas(path, pagesize=(PAGE_W * mm, PAGE_H * mm))
    c.setTitle('1593V lid drill template, SDP810')

    def P(x, y):
        return x * mm, (PAGE_H - y) * mm

    c.setLineWidth(0.25 * mm)
    c.setStrokeGray(0.6)
    c.setDash(2 * mm, 1.5 * mm)
    c.roundRect(*P(CX - LID_L / 2, CY + LID_W / 2), LID_L * mm, LID_W * mm, 2 * mm)
    c.setDash()
    c.setStrokeGray(0)
    c.setLineWidth(0.3 * mm)
    c.rect(*P(CX - INLAY_L / 2, CY + INLAY_W / 2), INLAY_L * mm, INLAY_W * mm)
    c.setStrokeGray(0.6)
    c.setLineWidth(0.2 * mm)
    c.line(*P(CX - 3, CY), *P(CX + 3, CY))
    c.line(*P(CX, CY - 3), *P(CX, CY + 3))
    c.setStrokeGray(0)

    def txt(x, y, s, size, anchor='middle', gray=0):
        c.setFillGray(gray)
        c.setFont('Helvetica', size / 0.3528)  # mm -> pt
        X, Y = P(x, y)
        {'middle': c.drawCentredString, 'start': c.drawString}[anchor](X, Y, s)
        c.setFillGray(0)

    for name, dx, dy in HOLES:
        x, y = CX + dx, CY + dy
        c.setLineWidth(0.3 * mm)
        c.circle(*P(x, y), HOLE_D / 2 * mm)
        c.setLineWidth(0.15 * mm)
        c.line(*P(x - 4.5, y), *P(x + 4.5, y))
        c.line(*P(x, y - 4.5), *P(x, y + 4.5))
        c.circle(*P(x, y), 0.4 * mm, stroke=0, fill=1)
        txt(x, y - 11, name, 2.6)
        txt(x, y - 8.4, f'x {dx:+.2f}', 1.7)
        txt(x, y - 6.2, f'y {dy:+.2f}', 1.7)
    txt(CX, CY - INLAY_W / 2 + 4, 'POWER PANEL SIDE (USB, 24VAC)', 2.6)
    txt(CX - 25, CY + INLAY_W / 2 - 2.5, 'SENSOR PANEL SIDE', 2.6)
    c.saveState()
    c.translate(*P(CX + INLAY_L / 2 - 3, CY))
    c.rotate(-90)
    c.setFont('Helvetica', 2.6 / 0.3528)
    c.drawCentredString(0, 0, 'SFP / MODULE END')
    c.restoreState()
    lx = CX - INLAY_L / 2 + 3
    txt(lx, CY - 14, 'SDP810 lid template, 1593V', 2.2, 'start')
    txt(lx, CY - 11, 'Seen from outside (top). Cut on the solid line,', 1.8, 'start')
    txt(lx, CY - 8.4, f'drop into the label recess, centre-punch, drill Ø{HOLE_D:g}.', 1.8, 'start')
    txt(lx, CY - 5.8, 'Offsets in mm from lid centre (+ right, + down).', 1.8, 'start')
    sx, sy = CX - 50, CY + LID_W / 2 + 12
    c.setLineWidth(0.3 * mm)
    c.line(*P(sx, sy), *P(sx + 100, sy))
    for k in (0, 50, 100):
        c.line(*P(sx + k, sy - 2), *P(sx + k, sy + 2))
    txt(CX, sy + 5, 'Print at 100 % (no scaling). This bar must measure 100.0 mm.', 2.6)
    txt(CX, CY - LID_W / 2 - 3,
        'dashed: lid outer 105 x 60 (reference)   solid: label inlay 92 x 51 (cut line)', 2, gray=0.45)
    c.showPage()
    c.save()
    return True


if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True)
    s = svg()
    with open(os.path.join(DIR, NAME + '.svg'), 'w') as f:
        f.write(s)
    with open(os.path.join(DIR, NAME + '.dxf'), 'w') as f:
        f.write(dxf())
    pdf(os.path.join(DIR, NAME + '.pdf'))
    for name, dx, dy in HOLES:
        print(f'{name}: {dx:+.3f} right, {dy:+.3f} toward sensor panel, from lid centre')
