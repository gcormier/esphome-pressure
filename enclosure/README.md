# Enclosure: Hammond 1593V end panels

The main board (`pcb/`) fits a **Hammond 1593V** (105 x 60 x 35 mm ABS box). The part number
needs a colour suffix when you order: 1593VBK (black), 1593VGY (grey) or 1593VTBU (translucent
blue). The box comes with two blank 1.8 mm end panels and two cover screws. This folder replaces
those blank panels with PCB-fabbed faceplates that have the cutouts the board needs.

| Folder | Panel | Fits |
|---|---|---|
| [`panel-power/`](panel-power) | J1 24VAC terminal, J4 USB-C, J5 1-wire temperature terminal (3V / SIG / GND) | every build |
| [`panel-sensor/`](panel-sensor) | Two hose holes (HP, LP) for the **XGZP6899D** module variant | XGZP6899D builds |

For an **SDP810** build, use the stock Hammond panel on the sensor end. The SDP810's hose barbs
point **up** and come out through the lid, not through an end panel (see below).

Each panel folder has the KiCad project (`.kicad_pro/.kicad_pcb/.kicad_sch`, KiCad 10 format,
no components), `<panel>-outline.dxf` (outline and cutouts only, mm, origin at the bottom-left
corner as seen from outside, Y up) for CNC, laser or 3D printing, and `<panel>-outline.svg`
(a preview of the same outline).

![power panel outline](panel-power/panel-power-outline.svg)
![sensor panel outline](panel-sensor/panel-sensor-outline.svg)

Both outlines are drawn **as seen from outside the box**. F.Silkscreen is the outside face.
Dwgs.User in the KiCad files shows the part bodies, the PCB and module levels and the source
notes, for review.

## Hardware

| What | Part |
|---|---|
| Enclosure | Hammond 1593V (pick the colour: 1593VBK / VGY / VTBU) |
| PCB screws | 4 x #4 x 1/4" self-tapping, Hammond **1593ATS50** (pack of 50) |
| Cover screws | 2 x #4 x 3/4" self-tapping, supplied with the box (spares: 1593QS100 / 1593QS100BK) |
| Panels | 2 x this folder's PCBs, 1.6 mm FR4 (or the stock panel on the sensor end, see above) |
| Hoses (XGZP6899D) | 2 x silicone tube, 2 mm ID / 4 mm OD, pushed onto the 3 mm barbs where they stick out through the panel |

## Fabrication

`.github/workflows/fabrication-enclosure.yml` runs `gcormier/kicad-jobs` `kicad-fabrication.yaml`
once per `enclosure/*/*.kicad_pro`, like the modules workflow does. That job reads
`kibot.yaml` and `kibot-render.yaml` from the panel's folder. Outputs: gerbers, a JLCPCB zip
(in `JLCPCB/`), a KiBot DXF of Edge.Cuts, a PDF drawing, a STEP file and a render. To release one
panel, tag it `<panel>-v<N>`, for example `panel-power-v1`.

(`pcb/kibot-panel.yaml` and `fabrication-panel.yml` panelize the **main board** 2 x 3 for
assembly. Despite the name, they never built the old faceplates. Those were hand-plotted, with
their gerbers committed under `pcb/enclosurepanel/`.)

Order the panels as **1.6 mm FR4**, any mask colour, no copper features, no drills. Every
hole is routed on Edge.Cuts. The stock Hammond panel is 1.8 mm, so a 1.6 mm panel sits slightly
loose in its slot. Don't order 2.0 mm: the slot width is not on the drawing.

The panels are generated: edit `tools/gen_panels.py` and run
`python3 enclosure/tools/gen_panels.py` from the repo root. Every dimension in that script
comes with a note on where it came from.

## Dimensions and their source

Enclosure numbers come from Hammond's drawing **1593V, REV 29.06.2023**
(<https://www.hammfg.com/files/parts/pdf/1593VGY.pdf>, page 1 "1593V" and page 2
"1593V PCB", REV 18.07.2023). Board numbers come from `pcb/esphome-pressure.kicad_pcb` and
`modules/hybrid/hybrid.kicad_pcb`. Part heights come from the 3D models (KiCad library STEP files,
`modules/hybrid/*.STEP`) and the datasheets.

### Read directly from a drawing or a file

| Item | Value | Source |
|---|---|---|
| End panel | 97.94 x 29.94 mm, 1.80 thick | Hammond, END PANEL |
| Inside height / inside length / inside width | 29.70 / 48.67 / 98.35 | Hammond, sections G-G and F-F |
| PCB boss top above the inside floor | 5.45 | Hammond, section G-G. Matches the board note "Headroom above 1.6 PCB top: 22.6" (29.70 - 5.45 - 1.6) |
| Max PCB / screw holes | 98 x 48, holes 13.44 / 3.68 in from the edges | Hammond page 2; the main board matches exactly |
| Main board | X 107.43..205.43, Y 39.33..87.33, 1.6 thick | main board Edge.Cuts |
| J1 MC 1,5/2-G-3.81 | body 9.01 wide, 7.55 high; front 2.88 mm past the board edge | footprint F.Fab + KiCad STEP |
| J5 MC 1,5/3-G-3.81 | body 12.82 wide, 7.55 high; front 2.89 mm past the board edge | footprint F.Fab + KiCad STEP |
| J5 pin order | pin 1 = 3V, 2 = SIG, 3 = GND | main board silkscreen |
| J4 GCT USB4105 | 8.94 x 3.31 shell, front 0.10 mm past the board edge | footprint F.Fab + KiCad STEP |
| Module position | tongue shoulder at X 193.42, module runs toward -X, centreline Y 76.51 | J6 and the H5/H7/H8/H9 nuts on the main board |
| XGZP6899D ports | P1 (HP) / P2 (LP) at module-local x +2 / -2, 1.1 / 6.9 above the module top, barb dia 3.0, tips 12.5 from the body centre | hybrid footprint F.Fab + `6899.STEP` |
| SDP810 ports | point straight up, tips 10.25 + 13.5 above the module top, barb dia 5.2 | Sensirion SDP8xx datasheet fig. 2, `SDP810.step` |

### Derived (resulting cutout positions)

All heights (z) are above the enclosure's inside floor. u is measured from the enclosure
centreline, + to the right when you look at the panel from outside.

| Cutout | u (centre) | z (centre) | Size |
|---|---|---|---|
| Power: J5 1-wire | -24.885 | 10.825 | 13.62 x 8.35 (body + 0.4 per side), R0.5 |
| Power: J4 USB-C | -8.757 | 8.705 | 12.8 x 7.0 stadium (clears the USB-C spec max plug overmold, 12.35 x 6.5) |
| Power: J1 24VAC | +26.654 | 10.825 | 9.81 x 8.35 (body + 0.4 per side), R0.5 |
| Sensor: P1 HP | +12.988 | 11.70 | dia 5.0 |
| Sensor: P2 LP | +16.988 | 17.50 | dia 5.0 |

Main PCB top is at z = 7.05 and the module top at z = 10.6.

## Assumptions to check (not verified)

1. **Panel corner radius 0.5 mm.** The drawing shows rounded corners but gives no number.
   0.5 is an estimate from the drawing scale.
2. **Panel centred on the inside height.** Its bottom edge is taken to sit 0.12 mm below the
   inside floor (29.94 vs 29.70). The drawing doesn't dimension the panel slot. If the slot
   is deeper at the bottom, every cutout moves by the same amount.
3. **Board edge to panel inner face = 0.335 mm.** This is (48.67 - 48) / 2, taking "inside
   length" as the distance between panel faces, with the board centred by its screw holes. This
   number decides how far parts poke through:
   - J1 and J5 end up **0.75 mm proud of the outside face**, so the plugs mate outside the box.
     That is why their cutouts are close-fitting rectangles.
   - The USB-C receptacle face ends up **2.0 mm behind the outside face**, so the plug overmold
     has to enter the panel. That is why its cutout is large.
   - The XGZP6899D barb tips end up **2.55 mm proud of the outside face** (U2 sits 3 mm off the
     module centreline toward this panel), so the hose goes onto the barb from outside the box.
4. **Module height:** the module card bottom is 2.55 mm above the carrier top. INTERFACE.md gives
   2.5 mm nuts and about 2.6 mm from the SFP STEP; 2.55 is the midpoint. That gives a module top
   at z = 10.6. Stack tolerance (nuts, SFP seating, sensor reflow) is why the hose holes are 5.0
   mm for a 4 mm OD tube.
5. **Module orientation:** components face up, rotated 180 degrees from the module's own file
   (SFP_Plug at 180 on the module, SFP+ at 0 on the carrier), not mirrored. This puts the
   XGZP6899D ports toward the sensor panel, which looks like the intent.
6. **XGZP6899D port heights come from the vendor STEP model.** The datasheet drawing is hard to
   read, and the model puts P1's 3 mm barb 0.4 mm below the module's top face. Check against a
   real part.
7. **USB cutout size.** 12.8 x 7.0 assumes a worst-case plug overmold. A slim cable would
   fit a smaller hole. Shrink it if you prefer looks.
8. **SDP810 High/Low assignment.** Datasheet fig. 2 and fig. 3 look 180 degrees apart, which
   puts High at footprint x +6.3. Not checked on a part.
9. **Not checked with KiCad.** `kicad-cli` was not available where these files were generated,
   so DRC and plots have not run yet. CI (`fabrication-enclosure.yml`) is the first real
   KiCad run. Check its DRC output and open the boards in KiCad 10 before ordering. The script
   does check that every Edge.Cuts contour is closed.

## SDP810 builds: hoses go through the lid

The SDP810 (tube-connection version) has its barbs on the face opposite its pins, so on the
module they point straight up. The barb tips sit at z = 10.6 + 10.25 + 13.5 = **34.35**. The lid
is 29.70 on the inside and about 32.35 on the outside (35 overall, 2.65 walls), so **the stock
lid will not close over an SDP810 module**. Drill two holes in the lid. The barbs (dia 5.2)
then stick out about 2 mm, and the hoses go on from outside:

| Port | Board X, Y | From the enclosure centre (along 98 mm, toward the sensor panel) |
|---|---|---|
| High (verify, see assumption 8) | 165.12, 81.01 | +8.69, +17.68 |
| Low | 177.72, 81.01 | +21.29, +17.68 |

"+" along the 98 mm axis is toward the SFP connector end (board +X). Suggested hole: dia 6.0 for
the barb alone, or a bigger hole if the hose has to pass through. These positions are not checked
on a real box.

**Drill template:** [`lid-sdp810/lid-sdp810.pdf`](lid-sdp810/lid-sdp810.pdf) (also `.svg`, and
`.dxf` with origin at the lid centre, Y up). Print it at 100 %; the 100 mm bar on the page
checks the scale. Both holes fall inside the lid's label inlay (92 x 51 x 0.75 deep, centred,
drawing TOP VIEW). So cut the template on the solid inlay line and drop it into the recess. It
registers itself. Turn it so "SENSOR PANEL SIDE" faces the sensor panel and "SFP / MODULE END"
faces the module end, then centre-punch and drill. The HIGH/LOW labels inherit assumption 8.
Regenerate the template with `python3 enclosure/tools/gen_lid_template.py`; it reads the hole
positions from `gen_panels.py`. The PDF needs reportlab. Another option is a module that
mounts the SDP810 lower or tilted.

## Assembly order

The XGZP6899D barbs enter the sensor panel, and the J1/J5 headers pass through the power panel.
So the panels go on with the board, not after it:

1. Plug the module into J6 and screw it down (the SFP slides in along the board, which it can't
   do with the sensor panel already on).
2. Slide the power panel over J1/J4/J5 and the sensor panel over the two barbs.
3. Lower the board and both panels into the base together, so the panels drop into their slots.
   Fit the 4 PCB screws.
4. Fit the lid and the 2 cover screws.

The old 1593K faceplates in `pcb/enclosurepanel/` are obsolete.
