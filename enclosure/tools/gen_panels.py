#!/usr/bin/env python3
"""Generate the Hammond 1593V end panels (KiCad 10 boards + DXF outlines).

Run from the repository root:

    python3 enclosure/tools/gen_panels.py

Every dimension is defined below with where it came from. Change a number here
and re-run; do not hand-edit the generated .kicad_pcb / .dxf files (or, if you
do, stop using this script). See enclosure/README.md for the assumptions.

Coordinates
-----------
Main board (pcb/esphome-pressure.kicad_pcb), KiCad frame: X right, Y down.
The 98 x 48 board spans X 107.431806..205.431806, Y 39.334843..87.334843.
The two end panels face the two long (98 mm) edges:

  * north edge, Y = 39.33  -> "power" panel  (J1 24VAC, J4 USB-C, J5 1-wire)
  * south edge, Y = 87.33  -> "sensor" panel (hose ports of the XGZP6899D)

Panel frame, looking at the panel from OUTSIDE the enclosure, lid up:
  u = horizontal, + to the viewer's right, 0 at the enclosure centreline
  z = height above the enclosure's inside floor
North panel (viewer faces +Y): u = -(X - XC).  South panel (viewer faces -Y): u = X - XC.
The KiCad panel files are drawn as seen from outside (F.SilkS = outside face).
"""
import json
import math
import os
import uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'enclosure')

# --------------------------------------------------------------------------
# Hammond 1593V (drawing "1593V", REV 29.06.2023, hammfg.com/files/parts/pdf/1593VGY.pdf)
PANEL_W = 97.94      # END PANEL, measured on drawing
PANEL_H = 29.94      # END PANEL, measured on drawing
PANEL_T = 1.80       # END PANEL thickness (we fab 1.6 mm FR4, see README)
PANEL_R = 0.5        # ASSUMED: corner radius is drawn but not dimensioned
INSIDE_H = 29.70     # SECTION G-G "INSIDE HEIGHT"
INSIDE_L = 48.67     # SECTION G-G "INSIDE LENGTH" (panel inner face to panel inner face, ASSUMED)
STANDOFF = 5.45      # SECTION G-G: PCB boss top above inside floor (matches board note
                     # "Headroom above 1.6 PCB top: 22.6" = 29.70 - 5.45 - 1.6)
PANEL_ZC = INSIDE_H / 2   # ASSUMED: panel centred on the inside height (0.12 into each slot)

# Main board
XC = (107.431806 + 205.431806) / 2   # board centred in the enclosure (holes 13.44 / 3.68 from edges)
MAIN_T = 1.6
MAIN_TOP = STANDOFF + MAIN_T         # 7.05 above inside floor
BOARD_N, BOARD_S = 39.334843, 87.334843
EDGE_GAP = (INSIDE_L - 48.0) / 2     # 0.335 board edge -> panel inner face (ASSUMED)

# Sensor module (modules/hybrid, interface-v3)
MODULE_GAP = 2.55    # card bottom above carrier top: 2.5 mm nuts / ~2.6 mm SFP (INTERFACE.md)
MODULE_T = 1.0
MODULE_TOP = MAIN_TOP + MODULE_GAP + MODULE_T   # 10.6 above inside floor
# module -> carrier: rotate 180 deg about the tongue shoulder.
# module shoulder (86.5, 76.2) sits at carrier (190.494805 + 2.925, 76.514843)
SH_X, SH_Y = 190.494805 + 2.925, 76.514843


def mod2main(x, y):
    return SH_X - (x - 86.5), SH_Y - (y - 76.2)


CLR = 0.4            # clearance around each part, per side

# --------------------------------------------------------------------------
# Edge-facing parts, from the board / footprints / KiCad 3D models

# Phoenix MC 1,5/x-G-3.81 horizontal header (J1, J5), footprint rot 180:
# body (F.Fab) local x -2.6 .. (n-1)*3.81 + 2.6, local y -1.2 .. 8.0; 3D model height 7.55.
MC_H = 7.55


def mc_header(at_x, at_y, n):
    x0, x1 = at_x - ((n - 1) * 3.81 + 2.6), at_x + 2.6   # rot 180 flips x
    front_y = at_y - 8.0
    return x0, x1, front_y


J1 = mc_header(131.6825, 44.4575, 2)
J5 = mc_header(185.126806, 44.447343, 3)
J5_PINS = [185.126806 - i * 3.81 for i in range(3)]   # pin 1..3 = 3V, SIG, GND (board silk)
# GCT USB4105 (J4), rot 180 at (165.189306, 42.902343): body 8.94 x 7.35, 3.31 high
USB_X = 165.189306
USB_ZC = MAIN_TOP + 3.31 / 2
USB_CUT_W, USB_CUT_H = 12.8, 7.0     # clears a USB-C plug overmold of 12.35 x 6.5 (spec max)

# XGZP6899D (U2 on hybrid at 108.5, 73.2, rot 0; 3 mm off the centreline toward the hose
# side so the barbs reach through the panel): ports leave the -Y side of the body,
# P1 (HP) at local x +2, P2 (LP) at local x -2, tips at local y -12.5.
# Port axis heights above the module top, from modules/hybrid/6899.STEP: P1 1.1, P2 6.9;
# barb max dia 3.0, tube dia 2.2.
U2_Y = 73.2
P1 = mod2main(108.5 + 2, U2_Y - 12.5)
P2 = mod2main(108.5 - 2, U2_Y - 12.5)
P1_Z = MODULE_TOP + 1.1
P2_Z = MODULE_TOP + 6.9
HOSE_HOLE_D = 5.0    # for 2 x 4 mm silicone tube pushed through onto the barb

# SDP810 (U1 on hybrid at 108.5, 76.2): tube ports point UP (datasheet fig. 2), at local
# (+-6.3, -4.5); High = +6.3 (datasheet fig. 2 vs fig. 3, verify), Low = -6.3.
SDP_HIGH = mod2main(108.5 + 6.3, 76.2 - 4.5)
SDP_LOW = mod2main(108.5 - 6.3, 76.2 - 4.5)
SDP_TOP = MODULE_TOP + 10.25 + 13.5

# --------------------------------------------------------------------------
# KiCad writer

KX0, KY0 = 100.0, 80.0   # KiCad position of the panel's top-left corner


def kxy(u, z):
    """panel (u, z) -> KiCad (x, y)"""
    return (round(KX0 + PANEL_W / 2 + u, 6),
            round(KY0 + (PANEL_ZC + PANEL_H / 2) - z, 6))


class Board:
    def __init__(self, name):
        self.name = name
        self.items = []
        self.shapes = []     # Edge.Cuts primitives in panel coords, for DXF
        self.n = 0

    def uid(self):
        self.n += 1
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f'esphome-pressure/enclosure/{self.name}/{self.n}'))

    @staticmethod
    def stroke(w, t='default'):
        return f'\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type {t})\n\t\t)\n'

    def line(self, a, b, layer='Edge.Cuts', w=0.1, t='default'):
        (x1, y1), (x2, y2) = kxy(*a), kxy(*b)
        self.items.append(f'\t(gr_line\n\t\t(start {x1:g} {y1:g})\n\t\t(end {x2:g} {y2:g})\n'
                          + self.stroke(w, t) + f'\t\t(layer "{layer}")\n\t\t(uuid "{self.uid()}")\n\t)\n')
        if layer == 'Edge.Cuts':
            self.shapes.append(('line', a, b))

    def arc(self, c, r, a0, a1, layer='Edge.Cuts', w=0.1):
        """arc centred at panel point c from angle a0 to a1 (deg, CCW in panel/u-z frame)"""
        am = (a0 + a1) / 2
        p = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in (a0, am, a1)]
        (x1, y1), (xm, ym), (x2, y2) = (kxy(*q) for q in p)
        self.items.append(f'\t(gr_arc\n\t\t(start {x1:g} {y1:g})\n\t\t(mid {xm:g} {ym:g})\n\t\t(end {x2:g} {y2:g})\n'
                          + self.stroke(w) + f'\t\t(layer "{layer}")\n\t\t(uuid "{self.uid()}")\n\t)\n')
        if layer == 'Edge.Cuts':
            self.shapes.append(('arc', c, r, a0, a1))

    def circle(self, c, d, layer='Edge.Cuts', w=0.1):
        (x, y) = kxy(*c)
        self.items.append(f'\t(gr_circle\n\t\t(center {x:g} {y:g})\n\t\t(end {round(x + d / 2, 6):g} {y:g})\n'
                          + self.stroke(w) + f'\t\t(fill no)\n\t\t(layer "{layer}")\n\t\t(uuid "{self.uid()}")\n\t)\n')
        if layer == 'Edge.Cuts':
            self.shapes.append(('circle', c, d / 2))

    def rrect(self, u0, z0, u1, z1, r, layer='Edge.Cuts', w=0.1):
        r = min(r, (u1 - u0) / 2, (z1 - z0) / 2)
        e = 1e-9
        if (u1 - u0) - 2 * r > e:
            self.line((u0 + r, z0), (u1 - r, z0), layer, w)
            self.line((u1 - r, z1), (u0 + r, z1), layer, w)
        if (z1 - z0) - 2 * r > e:
            self.line((u1, z0 + r), (u1, z1 - r), layer, w)
            self.line((u0, z1 - r), (u0, z0 + r), layer, w)
        if r > 0:
            self.arc((u1 - r, z0 + r), r, 270, 360, layer, w)
            self.arc((u1 - r, z1 - r), r, 0, 90, layer, w)
            self.arc((u0 + r, z1 - r), r, 90, 180, layer, w)
            self.arc((u0 + r, z0 + r), r, 180, 270, layer, w)

    def text(self, s, u, z, size=1.5, thick=0.25, layer='F.SilkS', bold=False, justify=None, mirror=False):
        x, y = kxy(u, z)
        j = []
        if justify:
            j.append(justify)
        if mirror:
            j.append('mirror')
        jj = f'\t\t\t(justify {" ".join(j)})\n' if j else ''
        b = '\t\t\t\t(bold yes)\n' if bold else ''
        s = s.replace('"', '\\"').replace('\n', '\\n')
        self.items.append(f'\t(gr_text "{s}"\n\t\t(at {x:g} {y:g} 0)\n\t\t(layer "{layer}")\n\t\t(uuid "{self.uid()}")\n'
                          f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t\t(thickness {thick})\n{b}\t\t\t)\n{jj}\t\t)\n\t)\n')

    # ---- panel helpers
    def outline(self):
        z0 = PANEL_ZC - PANEL_H / 2
        self.rrect(-PANEL_W / 2, z0, PANEL_W / 2, z0 + PANEL_H, PANEL_R)

    def reference_lines(self):
        """Dwgs.User: PCB / module surfaces, for review"""
        for z, label in ((MAIN_TOP, 'main PCB top'), (STANDOFF, 'main PCB bottom'),
                         (0.0, 'inside floor'), (INSIDE_H, 'inside lid')):
            self.line((-PANEL_W / 2 - 1, z), (-PANEL_W / 2 + 6, z), 'Dwgs.User', 0.05)
            self.text(f'{label} z={z:.2f}', -PANEL_W / 2 - 1.5, z, 0.8, 0.1, 'Dwgs.User', justify='right')

    def save(self, title, comments):
        lines = []
        lines.append('(kicad_pcb\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n'
                     '\t(general\n\t\t(thickness 1.6)\n\t\t(legacy_teardrops no)\n\t)\n\t(paper "A4")\n')
        lines.append(f'\t(title_block\n\t\t(title "{title}")\n\t\t(company "esphome-pressure")\n'
                     + ''.join(f'\t\t(comment {i + 1} "{c}")\n' for i, c in enumerate(comments)) + '\t)\n')
        lines.append(LAYERS)
        lines.append(SETUP.replace('@AUX@', f'{KX0:g} {KY0 + PANEL_H:g}'))
        lines.append('\t(net 0 "")\n')
        lines += self.items
        lines.append('\t(embedded_fonts no)\n)\n')
        d = os.path.join(OUT, self.name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.name + '.kicad_pcb'), 'w', newline='\n') as f:
            f.write(''.join(lines))
        self.save_dxf(os.path.join(d, self.name + '-outline.dxf'))
        self.save_svg(os.path.join(d, self.name + '-outline.svg'))
        write_project(d, self.name, title)

    # ---- DXF (R12, mm, origin = panel bottom-left corner seen from outside, Y up)
    def _dxf_xy(self, p):
        return p[0] + PANEL_W / 2, p[1] - (PANEL_ZC - PANEL_H / 2)

    def save_dxf(self, path):
        out = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009', '9', '$INSUNITS', '70', '4',
               '0', 'ENDSEC', '0', 'SECTION', '2', 'TABLES', '0', 'TABLE', '2', 'LAYER', '70', '1',
               '0', 'LAYER', '2', 'OUTLINE', '70', '0', '62', '7', '6', 'CONTINUOUS',
               '0', 'ENDTAB', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
        f = lambda v: f'{v:.4f}'
        for s in self.shapes:
            if s[0] == 'line':
                (x1, y1), (x2, y2) = self._dxf_xy(s[1]), self._dxf_xy(s[2])
                out += ['0', 'LINE', '8', 'OUTLINE', '10', f(x1), '20', f(y1), '30', '0', '11', f(x2), '21', f(y2), '31', '0']
            elif s[0] == 'arc':
                (x, y) = self._dxf_xy(s[1])
                out += ['0', 'ARC', '8', 'OUTLINE', '10', f(x), '20', f(y), '30', '0', '40', f(s[2]),
                        '50', f(s[3] % 360), '51', f(s[4] % 360 if s[4] % 360 else 360)]
            else:
                (x, y) = self._dxf_xy(s[1])
                out += ['0', 'CIRCLE', '8', 'OUTLINE', '10', f(x), '20', f(y), '30', '0', '40', f(s[2])]
        out += ['0', 'ENDSEC', '0', 'EOF']
        with open(path, 'w', newline='\r\n') as fh:
            fh.write('\n'.join(out) + '\n')

    def save_svg(self, path):
        """Outline preview (same frame as the DXF, 1 unit = 1 mm)."""
        m = 2
        W, H = PANEL_W + 2 * m, PANEL_H + 2 * m
        sy = lambda y: H - m - y
        el = []
        for s in self.shapes:
            if s[0] == 'line':
                (x1, y1), (x2, y2) = self._dxf_xy(s[1]), self._dxf_xy(s[2])
                el.append(f'<line x1="{x1 + m:.3f}" y1="{sy(y1):.3f}" x2="{x2 + m:.3f}" y2="{sy(y2):.3f}"/>')
            elif s[0] == 'arc':
                c, r, a0, a1 = s[1], s[2], s[3], s[4]
                p0 = self._dxf_xy((c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0))))
                p1 = self._dxf_xy((c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1))))
                el.append(f'<path d="M {p0[0] + m:.3f} {sy(p0[1]):.3f} A {r} {r} 0 0 0 {p1[0] + m:.3f} {sy(p1[1]):.3f}"/>')
            else:
                (x, y) = self._dxf_xy(s[1])
                el.append(f'<circle cx="{x + m:.3f}" cy="{sy(y):.3f}" r="{s[2]}"/>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * 4:.0f}" height="{H * 4:.0f}" '
               f'viewBox="0 0 {W:.2f} {H:.2f}">\n<rect width="100%" height="100%" fill="white"/>\n'
               f'<g fill="none" stroke="black" stroke-width="0.15">\n' + '\n'.join(el) + '\n</g>\n</svg>\n')
        with open(path, 'w', newline='\n') as fh:
            fh.write(svg)


LAYERS = '''\t(layers
\t\t(0 "F.Cu" signal)
\t\t(2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive")
\t\t(11 "B.Adhes" user "B.Adhesive")
\t\t(13 "F.Paste" user)
\t\t(15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen")
\t\t(7 "B.SilkS" user "B.Silkscreen")
\t\t(1 "F.Mask" user)
\t\t(3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings")
\t\t(19 "Cmts.User" user "User.Comments")
\t\t(21 "Eco1.User" user "User.Eco1")
\t\t(23 "Eco2.User" user "User.Eco2")
\t\t(25 "Edge.Cuts" user)
\t\t(27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard")
\t\t(29 "B.CrtYd" user "B.Courtyard")
\t\t(35 "F.Fab" user)
\t\t(33 "B.Fab" user)
\t)
'''

SETUP = '''\t(setup
\t\t(stackup
\t\t\t(layer "F.SilkS"
\t\t\t\t(type "Top Silk Screen")
\t\t\t)
\t\t\t(layer "F.Paste"
\t\t\t\t(type "Top Solder Paste")
\t\t\t)
\t\t\t(layer "F.Mask"
\t\t\t\t(type "Top Solder Mask")
\t\t\t\t(thickness 0.01)
\t\t\t)
\t\t\t(layer "F.Cu"
\t\t\t\t(type "copper")
\t\t\t\t(thickness 0.035)
\t\t\t)
\t\t\t(layer "dielectric 1"
\t\t\t\t(type "core")
\t\t\t\t(thickness 1.51)
\t\t\t\t(material "FR4")
\t\t\t\t(epsilon_r 4.5)
\t\t\t\t(loss_tangent 0.02)
\t\t\t)
\t\t\t(layer "B.Cu"
\t\t\t\t(type "copper")
\t\t\t\t(thickness 0.035)
\t\t\t)
\t\t\t(layer "B.Mask"
\t\t\t\t(type "Bottom Solder Mask")
\t\t\t\t(thickness 0.01)
\t\t\t)
\t\t\t(layer "B.Paste"
\t\t\t\t(type "Bottom Solder Paste")
\t\t\t)
\t\t\t(layer "B.SilkS"
\t\t\t\t(type "Bottom Silk Screen")
\t\t\t)
\t\t\t(copper_finish "None")
\t\t\t(dielectric_constraints no)
\t\t)
\t\t(pad_to_mask_clearance 0)
\t\t(allow_soldermask_bridges_in_footprints no)
\t\t(tenting
\t\t\t(front yes)
\t\t\t(back yes)
\t\t)
\t\t(covering
\t\t\t(front no)
\t\t\t(back no)
\t\t)
\t\t(plugging
\t\t\t(front no)
\t\t\t(back no)
\t\t)
\t\t(capping no)
\t\t(filling no)
\t\t(aux_axis_origin @AUX@)
\t\t(grid_origin @AUX@)
\t\t(pcbplotparams
\t\t\t(layerselection 0x00000000_00000000_55555555_5755f5ff)
\t\t\t(plot_on_all_layers_selection 0x00000000_00000000_00000000_00000000)
\t\t\t(disableapertmacros no)
\t\t\t(usegerberextensions no)
\t\t\t(usegerberattributes yes)
\t\t\t(usegerberadvancedattributes yes)
\t\t\t(creategerberjobfile yes)
\t\t\t(dashed_line_dash_ratio 12)
\t\t\t(dashed_line_gap_ratio 3)
\t\t\t(svgprecision 4)
\t\t\t(plotframeref no)
\t\t\t(mode 1)
\t\t\t(useauxorigin no)
\t\t\t(pdf_front_fp_property_popups yes)
\t\t\t(pdf_back_fp_property_popups yes)
\t\t\t(pdf_metadata yes)
\t\t\t(pdf_single_document no)
\t\t\t(dxfpolygonmode yes)
\t\t\t(dxfimperialunits no)
\t\t\t(dxfusepcbnewfont yes)
\t\t\t(psnegative no)
\t\t\t(psa4output no)
\t\t\t(plot_black_and_white yes)
\t\t\t(sketchpadsonfab no)
\t\t\t(plotpadnumbers no)
\t\t\t(hidednponfab no)
\t\t\t(sketchdnponfab yes)
\t\t\t(crossoutdnponfab yes)
\t\t\t(subtractmaskfromsilk no)
\t\t\t(outputformat 1)
\t\t\t(mirror no)
\t\t\t(drillshape 0)
\t\t\t(scaleselection 1)
\t\t\t(outputdirectory "gerber")
\t\t)
\t)
'''

SCH = '''(kicad_sch
\t(version 20260306)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "@UUID@")
\t(paper "A4")
\t(title_block
\t\t(title "@TITLE@")
\t\t(comment 1 "Mechanical only: no components. Board generated by enclosure/tools/gen_panels.py")
\t)
\t(lib_symbols)
\t(sheet_instances
\t\t(path "/"
\t\t\t(page "1")
\t\t)
\t)
\t(embedded_fonts no)
)
'''


def write_project(d, name, title):
    tpl = os.path.join(ROOT, 'modules', 'skeleton', 'skeleton.kicad_pro')
    with open(tpl) as f:
        pro = json.load(f)
    pro['meta']['filename'] = name + '.kicad_pro'
    for s in pro['schematic'].get('top_level_sheets', []):
        s['filename'] = name + '.kicad_sch'
        s['name'] = name
    with open(os.path.join(d, name + '.kicad_pro'), 'w', newline='\n') as f:
        json.dump(pro, f, indent=2)
        f.write('\n')
    with open(os.path.join(d, name + '.kicad_sch'), 'w', newline='\n') as f:
        f.write(SCH.replace('@UUID@', str(uuid.uuid5(uuid.NAMESPACE_URL, f'esphome-pressure/enclosure/{name}/sch')))
                .replace('@TITLE@', title))


def common(b, side):
    b.outline()
    b.reference_lines()
    # hidden (inside face) order-number placeholder, like the old faceplates
    b.text('JLCJLCJLCJLC', 0, 3.0, 1.0, 0.15, 'B.SilkS', mirror=True)
    b.text(f'Hammond 1593V end panel ({side}), {PANEL_W} x {PANEL_H} (stock panel {PANEL_T} thick), viewed from outside',
           0, PANEL_ZC - PANEL_H / 2 - 3, 1.0, 0.15, 'Dwgs.User')
    b.text('Source: hammfg.com 1593V drawing REV 29.06.2023. Generated by enclosure/tools/gen_panels.py - see enclosure/README.md',
           0, PANEL_ZC - PANEL_H / 2 - 5, 1.0, 0.15, 'Dwgs.User')


def power_panel():
    b = Board('panel-power')
    common(b, 'power / USB / 1-wire side')
    u = lambda X: -(X - XC)
    zb, zt = MAIN_TOP - CLR, MAIN_TOP + MC_H + CLR
    report = {}
    for ref, (x0, x1, front), lab in (('J1', J1, '24VAC'), ('J5', J5, None)):
        u0, u1 = sorted((u(x0), u(x1)))
        b.rrect(u0 - CLR, zb, u1 + CLR, zt, 0.5)
        b.rrect(u0, MAIN_TOP, u1, MAIN_TOP + MC_H, 0, 'Dwgs.User', 0.05)   # part outline
        report[ref] = (round(u0, 3), round(u1, 3), front)
        if lab:
            b.text(lab, (u0 + u1) / 2, zt + 2.2, 1.5, 0.25, bold=True)
    # J5: 1-wire temperature probe, pin labels over each pin
    u0, u1 = sorted((u(J5[0]), u(J5[1])))
    b.text('1-WIRE TEMP', (u0 + u1) / 2, zt + 4.6, 1.5, 0.25, bold=True)
    for X, lab in zip(J5_PINS, ('3V', 'SIG', 'GND')):
        b.text(lab, u(X), zt + 1.9, 1.0, 0.18)
    # J4 USB-C: stadium sized for the plug overmold
    uc = u(USB_X)
    w, h = USB_CUT_W, USB_CUT_H
    b.rrect(uc - w / 2, USB_ZC - h / 2, uc + w / 2, USB_ZC + h / 2, h / 2)
    b.rrect(uc - 4.47, MAIN_TOP, uc + 4.47, MAIN_TOP + 3.31, 0, 'Dwgs.User', 0.05)
    b.text('USB', uc, USB_ZC + h / 2 + 2.2, 1.5, 0.25, bold=True)
    # name + revision between USB and J1
    b.text('esphome-pressure', 9.6, 22.0, 1.2, 0.2, bold=True)
    b.text('<<hash>>', 9.6, 19.6, 1.0, 0.15)
    b.save('esphome-pressure power end panel (Hammond 1593V)',
           ['Faces the J1/J4/J5 edge of the main board (board Y=39.33)',
            'Cutouts = part body + 0.4 mm; USB = 12.8 x 7.0 plug-overmold clearance'])
    return report


def sensor_panel():
    b = Board('panel-sensor')
    common(b, 'XGZP6899D hose side')
    u = lambda X: X - XC
    # module card (L42, shoulder at SH_X, running toward -X) for review
    b.rrect(u(SH_X - 42.5), MODULE_TOP - MODULE_T, u(SH_X), MODULE_TOP, 0, 'Dwgs.User', 0.05)
    b.text(f'module card z={MODULE_TOP - MODULE_T:.2f}..{MODULE_TOP:.2f}', u(SH_X - 42.5) - 0.5, MODULE_TOP - 0.5,
           0.8, 0.1, 'Dwgs.User', justify='right')
    for (X, _), z, lab in ((P1, P1_Z, 'HP'), (P2, P2_Z, 'LP')):
        b.circle((u(X), z), HOSE_HOLE_D)
        b.circle((u(X), z), 3.0, 'Dwgs.User', 0.05)    # barb max dia
    # labels: HP left of P1, LP right of P2 (P1 is at smaller u)
    b.text('HP', u(P1[0]) - HOSE_HOLE_D / 2 - 1.0, P1_Z, 1.5, 0.25, bold=True, justify='right')
    b.text('LP', u(P2[0]) + HOSE_HOLE_D / 2 + 1.0, P2_Z, 1.5, 0.25, bold=True, justify='left')
    b.text('PRESSURE', (u(P1[0]) + u(P2[0])) / 2, P2_Z + HOSE_HOLE_D / 2 + 2.2, 1.2, 0.2, bold=True)
    b.text('esphome-pressure', -20.0, 16.0, 1.2, 0.2, bold=True)
    b.text('<<hash>>', -20.0, 13.6, 1.0, 0.15)
    b.save('esphome-pressure sensor end panel (Hammond 1593V)',
           ['Faces the module edge of the main board (board Y=87.33)',
            'Hose holes for the XGZP6899D module variant; SDP810 ports exit through the lid'])


if __name__ == '__main__':
    rep = power_panel()
    sensor_panel()
    print(f'panel {PANEL_W} x {PANEL_H}, z centre {PANEL_ZC:.3f}; main top z {MAIN_TOP:.2f}, module top z {MODULE_TOP:.2f}')
    print(f'board edge -> panel inner face {EDGE_GAP:.3f}, outer face {EDGE_GAP + PANEL_T:.3f}')
    for ref, (u0, u1, front) in rep.items():
        print(f'{ref}: u {u0} .. {u1}, z {MAIN_TOP:.2f} .. {MAIN_TOP + MC_H:.2f}, '
              f'front {BOARD_N - front:.3f} past board edge')
    print(f'J4 USB: u {-(USB_X - XC):.3f}, z centre {USB_ZC:.3f}')
    for n, (X, Y), z in (('P1 HP', P1, P1_Z), ('P2 LP', P2, P2_Z)):
        print(f'{n}: u {X - XC:.3f}, z {z:.2f}, tip {Y - BOARD_S:.3f} past board edge')
    for n, (X, Y) in (('SDP810 High', SDP_HIGH), ('SDP810 Low', SDP_LOW)):
        print(f'{n}: board ({X:.3f}, {Y:.3f}) = {X - XC:+.3f} from centre along 98 mm, '
              f'{Y - (BOARD_N + BOARD_S) / 2:+.3f} toward sensor panel; barb tip z {SDP_TOP:.2f} '
              f'(lid inside {INSIDE_H}, outside {INSIDE_H + 2.65:.2f})')
