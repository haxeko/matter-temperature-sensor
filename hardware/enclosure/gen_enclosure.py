#!/usr/bin/env python3
"""
Wall-mount enclosure for TH-SENSOR-H2W-123 Rev A with one CR123A standing
beside the board (CadQuery 2.x). CELL_RIGHT selects the side of the cell
(right since 2026-12-02, at the user's request; the board keeps its
orientation: antenna up, SW1 and the SHT40 tongue down).

Coordinates (mm), device as mounted on a wall, seen from the front:
  X  left -> right      board and cell side by side (CELL_RIGHT)
  Y  bottom -> top      SW1 and the SHT40 tongue at the bottom, antenna at the top
  Z  wall -> room       back face on the wall at Z = 0

Two printed parts:
  base   back plate screwed to the wall; carries the battery cradle (contact
         slots, saddles, wire grooves) and the PCB rails/fences. The board has
         no mounting holes, so it rests on rails and is held from the front by
         pads on the cover.
  cover  one shell: round over the battery, lowered to the board height on the
         other side, joined by a large concave curve; soft edges everywhere. It
         slides over the base and is fixed by two M2 x 6 self-tapping screws
         from below. Integrated flexure button for SW1, thin LED window over
         D3, vents next to the SHT40 tongue.

Outputs (next to this script): cover/base STEP + STL, an assembly STEP with
dummy PCB, module and cell, PNG previews, and an interference report.

Run: python3 gen_enclosure.py     (needs cadquery; matplotlib + numpy-stl for PNGs)
"""
import json
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

# ---------------------------------------------------------------- parameters
T = 1.8            # cover wall thickness
TE = 2.0           # cover end walls (top/bottom faces)
SLAB = 2.5         # base plate thickness
FIT = 0.2          # clearance base <-> cover

# board (hardware/wroom123/kicad/th_sensor_h2w123.kicad_pcb, KiCad x 100..124.8, y 60..97.3)
PCB_W, PCB_H, PCB_T = 24.8, 37.3, 1.6
ANT = 6.0          # module antenna beyond the top board edge
MODULE_H = 3.35    # ESP32-H2-WROOM-02C 3.2 mm + tolerance
STANDOFF = 2.0     # gap behind the board (BT1 wire joints, bare pads)
YB0 = 6.5          # board bottom edge (room below for the screw bosses)
CELL_RIGHT = True  # cell on the right of the board (seen from the front)
GAP_CB = 0.4       # cell bore to board edge
GAP_WALL = 1.9     # board edge to the inner wall on the other side

# cell: CR123A, IEC CR17345: diameter 17.0, length 34.5 (Panasonic datasheet)
CELL_D, CELL_L = 17.0, 34.5
CELL_GAP = 0.4     # radial clearance in the cover
CELL_LIFT = 0.6    # cell above the base plate
CELL_BAY = 39.1    # contact face to contact face (cell + plate + compressed spring)

# shape
RT = 10.0          # concave transition radius (battery -> board part)
RR = 5.0           # front edge radius on the board side
RE = 2.5           # fillet on the edges of the top/bottom faces

# derived
ZB = SLAB + STANDOFF            # board back
ZF = ZB + PCB_T                 # board front
Z_IN = ZF + MODULE_H + 0.55     # inner ceiling over the board
HF = Z_IN + T                   # outer height of the board part
R_IN = CELL_D / 2 + CELL_GAP    # cell bore radius in the cover
R1 = R_IN + T                   # outer radius of the round part
ZC = SLAB + CELL_LIFT + CELL_D / 2
W = T + 2 * R_IN + GAP_CB + PCB_W + GAP_WALL + T    # overall width
# The profile is drawn with the cell on the left ("canonical", XC_L) and mirrored
# about X = W / 2 when CELL_RIGHT; every board-related position uses the final XB0.
XC_L = R1
if CELL_RIGHT:
    XC = W - R1
    XB0 = T + GAP_WALL
else:
    XC = R1
    XB0 = T + 2 * R_IN + GAP_CB
Y_TOP_IN = YB0 + PCB_H + ANT + 0.5
H = Y_TOP_IN + TE               # overall height


def kx(x):                      # KiCad -> enclosure
    return XB0 + (x - 100.0)


def ky(y):
    return YB0 + (97.3 - y)


# -------------------------------------------------------------- outer profile
def transition():
    """Tangent points of the concave fillet between the cell circle and the flat front."""
    zf_c = HF + RT
    dx = math.sqrt((R1 + RT) ** 2 - (zf_c - ZC) ** 2)
    xf = XC_L + dx
    ang = math.atan2(zf_c - ZC, xf - XC_L)
    t = (XC_L + R1 * math.cos(ang), ZC + R1 * math.sin(ang))
    return xf, zf_c, ang, t


XF, ZFC, ANG, TP = transition()


def outer_profile():
    """Canonical XZ profile (cell on the left) on the XY workplane (x = X, y = Z)."""
    def pol(cx, cy, r, a):
        return (cx + r * math.cos(a), cy + r * math.sin(a))

    a_fil0, a_fil1 = -math.pi / 2, ANG - math.pi        # fillet arc around (XF, ZFC), short way
    a_big0, a_big1 = ANG, math.pi                       # cell arc around (XC, ZC)
    wp = (cq.Workplane("XY").moveTo(0, 0).lineTo(W, 0).lineTo(W, HF - RR)
          .threePointArc(pol(W - RR, HF - RR, RR, math.pi / 4), (W - RR, HF))
          .lineTo(XF, HF)
          .threePointArc(pol(XF, ZFC, RT, (a_fil0 + a_fil1) / 2), TP)
          .threePointArc(pol(XC_L, ZC, R1, (a_big0 + a_big1) / 2), (0, ZC))
          .close())
    return wp


def to_global(wp_solid, y0, y1):
    """Profile extruded along Y from y0 to y1 (XY workplane -> X right, Z out)."""
    s = wp_solid.extrude(y1 - y0)
    # rotate +90 about X: (x, y, z) -> (x, -z, y); then shift so Y runs y0..y1
    s = s.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y1, 0))
    if CELL_RIGHT:
        s = s.mirror("YZ", basePointVector=(W / 2, 0, 0))
    return s


def flip(x):
    """X of a canonical (cell-left) profile position in the final part."""
    return W - x if CELL_RIGHT else x


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_y(x, z, r, y0, y1):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))


def cyl_z(x, y, r, z0, z1):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(z1 - z0).translate((0, 0, z0))


# --------------------------------------------------------------------- cover
def make_cover():
    env = to_global(outer_profile(), 0, H)
    # soft edges on the top and bottom faces (not on the wall side)
    edges = [e for e in env.edges().vals()
             if (abs(e.Center().y) < 1e-6 or abs(e.Center().y - H) < 1e-6) and e.Center().z > 0.5]
    env = env.newObject(edges).fillet(RE)
    # small break on the two back vertical edges
    back = [e for e in env.edges().vals()
            if abs(e.Center().z) < 1e-6 and abs(e.Center().y - H / 2) < 1 and e.Center().x in (e.Center().x,)
            and (abs(e.Center().x) < 1e-6 or abs(e.Center().x - W) < 1e-6)]
    if back:
        env = env.newObject(back).fillet(0.6)

    inner = to_global(outer_profile().offset2D(-T), TE, H - TE)
    opening = box(T, W - T, TE, H - TE, -1, SLAB + 0.01)
    cover = env.cut(inner).cut(opening)

    # pads pressing the board down (gap 0.2 above the parts)
    pads = [
        (kx(115.0), ky(64.0), ZF + MODULE_H + 0.2, 2.0),   # on the module shield
        (kx(101.2), ky(68.0), ZF + 0.2, 1.0),             # left edge, free strip
        (kx(122.8), ky(89.5), ZF + 0.2, 1.0),             # bottom right, free spot
    ]
    filled = to_global(outer_profile(), 0, H)
    for x, y, z0, r in pads:
        cover = cover.union(cyl_z(x, y, r, z0, HF + 15).intersect(filled))

    # LED D3: window 0.5 mm thick, 3 mm diameter, from the inside
    led_x, led_y = kx(115.8), ky(79.4)
    cover = cover.cut(cyl_z(led_x, led_y, 1.5, Z_IN - 0.5, HF - 0.5))

    # SW1 flexure: U slot in the bottom wall, hinge at the front, nub onto the plunger
    sw_x = kx(117.4)
    sw_z = ZF + 0.68                           # EVQP7A plunger centre
    tab_w, slot = 6.0, 0.8
    z_free, z_hinge = SLAB + 1.0, Z_IN - 0.3
    for dx in (-tab_w / 2 - slot, tab_w / 2):
        cover = cover.cut(box(sw_x + dx, sw_x + dx + slot, -1, TE + 0.01, z_free, z_hinge))
    cover = cover.cut(box(sw_x - tab_w / 2 - slot, sw_x + tab_w / 2 + slot, -1, TE + 0.01, z_free - slot, z_free))
    plunger_y = YB0 - 0.5                      # plunger 0.5 mm beyond the board edge
    cover = cover.union(box(sw_x - 1.0, sw_x + 1.0, TE - 0.01, plunger_y - 0.3, sw_z - 1.0, sw_z + 1.0))

    # SHT40 vents: bottom wall below the tongue and front above it
    for i in range(3):
        x0 = kx(101.0) + i * 2.0
        cover = cover.cut(box(x0, x0 + 1.2, -1, TE + 0.01, SLAB + 1.0, Z_IN - 0.8))
        cover = cover.cut(box(x0, x0 + 1.2, ky(96.6), ky(92.0), Z_IN - 1.0, HF + 20))

    # two screw holes (M2 self-tapping), counterbored, into the base bosses
    for sx in SCREW_X:
        cover = cover.cut(cyl_y(sx, SCREW_Z, 1.2, -1, TE + 0.01))
        cover = cover.cut(cyl_y(sx, SCREW_Z, 2.1, -1, 0.8))
    return cover


# ---------------------------------------------------------------------- base
SCREW_Z = SLAB + 2.5
SCREW_X = (XC - 7.1 if CELL_RIGHT else XC + 7.1, kx(111.5))   # cell block, below the board
BAY_Y0 = TE + FIT + 6.5                 # bottom contact face (+)
BAY_Y1 = BAY_Y0 + CELL_BAY              # top contact face (-)


def make_base():
    slab = box(T + FIT, W - T - FIT, TE + FIT, H - TE - FIT, 0, SLAB)
    # everything above the slab must stay inside the cover cavity minus the fit gap
    cavity = to_global(outer_profile().offset2D(-T - FIT), TE + FIT, H - TE - FIT)
    parts = []

    # cell blocks with contact slots (plate at the bottom = +, spring at the top = -)
    xl, xr = (XC - R_IN + FIT, W - T - FIT) if CELL_RIGHT else (T + FIT, XC + R_IN - FIT)
    blk_top = ZC + 6.0
    bottom_blk = box(xl, xr, TE + FIT, BAY_Y0, SLAB - 0.01, blk_top)
    top_blk = box(xl, xr, BAY_Y1, H - TE - FIT, SLAB - 0.01, blk_top)
    parts += [bottom_blk, top_blk]

    # saddles under the cell
    for ys in (BAY_Y0 + 9.0, BAY_Y1 - 9.0):
        rib = box(xl, xr, ys - 0.75, ys + 0.75, SLAB - 0.01, ZC).cut(cyl_y(XC, ZC, CELL_D / 2 + 0.2, ys - 1, ys + 1))
        parts.append(rib)

    # screw bosses: one in the bottom cell block, one below the board
    parts.append(box(SCREW_X[1] - 2.2, SCREW_X[1] + 2.2, TE + FIT, YB0 - 0.3, SLAB - 0.01, SCREW_Z + 2.5))

    # PCB rails (board back at ZB) and fences
    rails = [
        (kx(100.1), kx(101.0), ky(90.0), ky(83.5)),
        (kx(100.1), kx(101.0), ky(76.5), ky(62.0)),
        (kx(123.8), kx(124.7), ky(95.5), ky(61.5)),
        (kx(109.0), kx(114.0), ky(97.2), ky(96.3)),
        (kx(120.0), kx(124.0), ky(97.2), ky(96.3)),
        (kx(100.5), kx(105.5), ky(61.0), ky(60.1)),
    ]
    for x0, x1, y0, y1 in rails:
        parts.append(box(x0, x1, y0, y1, SLAB - 0.01, ZB))
    # fences 1.2+ mm wide; the left ones sit in the gap between the cell (x <= 17.9 below
    # z = 7) and the board, the right one between the board and the cover wall
    xr_b = XB0 + PCB_W
    if CELL_RIGHT:
        left_f = (T + FIT + 0.2, XB0 - 0.15)            # wall side
        right_f = (xr_b + 0.15, xr_b + 1.4)             # cell side (cell x >= XC - 7.0 below z = 7)
    else:
        left_f = (XB0 - 1.4, XB0 - 0.15)
        right_f = (xr_b + 0.15, W - T - FIT - 0.2)
    fences = [
        (left_f[0], left_f[1], ky(90.0), ky(83.5)),
        (left_f[0], left_f[1], ky(76.5), ky(64.0)),
        (right_f[0], right_f[1], ky(94.0), ky(64.0)),
    ]
    for x0, x1, y0, y1 in fences:
        parts.append(box(x0, x1, y0, y1, SLAB - 0.01, ZF + 0.7))

    body = slab
    for p in parts:
        body = body.union(p.intersect(cavity))

    # contact slots: 10.6 wide, 0.9 thick, open to the front; window to the cell with 1 mm lips
    for face, sign in ((BAY_Y0, -1), (BAY_Y1, +1)):
        y_slot0 = face + sign * 0.6 if sign > 0 else face - 1.5
        body = body.cut(box(XC - 5.3, XC + 5.3, y_slot0, y_slot0 + 0.9, SLAB, blk_top + 1))
        yw0, yw1 = (face - 0.7, face + 0.01) if sign < 0 else (face - 0.01, face + 0.7)
        body = body.cut(box(XC - 4.3, XC + 4.3, yw0, yw1, SLAB, blk_top + 1))

    # polarity marks on the block tops: "+" bottom, "-" top
    mx = XC
    my0 = (TE + FIT + BAY_Y0 - 1.5) / 2
    my1 = (BAY_Y1 + 1.5 + H - TE - FIT) / 2
    body = body.cut(box(mx - 2, mx + 2, my0 - 0.4, my0 + 0.4, blk_top - 0.6, blk_top + 1))
    body = body.cut(box(mx - 0.4, mx + 0.4, my0 - 2, my0 + 2, blk_top - 0.6, blk_top + 1))
    body = body.cut(box(mx - 2, mx + 2, my1 - 0.4, my1 + 0.4, blk_top - 0.6, blk_top + 1))

    # wire grooves in the slab: contact slots -> BT1 holes (from behind the board)
    def groove(p0, p1):
        (x0, y0), (x1, y1) = p0, p1
        length = math.hypot(x1 - x0, y1 - y0)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        g = (cq.Workplane("XY").box(length + 1.6, 1.6, 2.0).translate(((x0 + x1) / 2, (y0 + y1) / 2, SLAB))
             .rotate(((x0 + x1) / 2, (y0 + y1) / 2, 0), ((x0 + x1) / 2, (y0 + y1) / 2, 1), ang))
        return g
    bt_plus, bt_minus = (kx(101.5), ky(81.0)), (kx(101.5), ky(78.46))
    toward = -4 if CELL_RIGHT else 4                    # leave the bay toward the board
    body = body.cut(groove((XC, BAY_Y0 - 1.05), (XC + toward, BAY_Y0 + 3)))
    body = body.cut(groove((XC + toward, BAY_Y0 + 3), bt_plus))
    body = body.cut(groove((XC, BAY_Y1 + 1.05), (XC + toward, BAY_Y1 - 3)))
    body = body.cut(groove((XC + toward, BAY_Y1 - 3), bt_minus))

    # screw pilots (M2 self-tapping: 1.7 mm)
    for sx in SCREW_X:
        body = body.cut(cyl_y(sx, SCREW_Z, 0.85, TE - 1, TE + FIT + 6.0))

    # wall mounting: two countersunk holes for 3 mm screws (behind the board)
    for wx, wy in ((kx(113.0), ky(90.0)), (kx(113.0), ky(66.0))):
        body = body.cut(cyl_z(wx, wy, 1.75, -1, SLAB + 1))
        body = body.cut(cq.Workplane("XY").center(wx, wy).circle(3.1).workplane(offset=1.6)
                        .circle(1.75).loft().translate((0, 0, SLAB - 1.6 + 0.01)))
    return body


# ------------------------------------------------------------ dummy contents
def make_dummies():
    board = box(XB0, XB0 + PCB_W, YB0, YB0 + PCB_H, ZB, ZF)
    module = box(kx(106.0), kx(124.0), ky(74.0), YB0 + PCB_H + ANT, ZF, ZF + MODULE_H)
    caps = [box(kx(x) - 0.8, kx(x) + 0.8, ky(y) - 1.6, ky(y) + 1.6, ZF, ZF + 1.8)
            for x, y in ((106.5, 85.9), (109.0, 85.9))]
    caps += [box(kx(x) - 1.6, kx(x) + 1.6, ky(y) - 0.8, ky(y) + 0.8, ZF, ZF + 1.8)
             for x, y in ((119.6, 82.95), (122.3, 82.95))]
    sw = box(kx(117.4) - 1.75, kx(117.4) + 1.75, YB0 - 0.5, YB0 + 2.4, ZF, ZF + 1.35)
    cell = cyl_y(XC, ZC, CELL_D / 2, BAY_Y0 + 0.5, BAY_Y0 + 0.5 + CELL_L)
    pcb = board
    for c in [module, sw] + caps:
        pcb = pcb.union(c)
    return pcb, cell


def volume(wp):
    try:
        return wp.val().Volume()
    except Exception:
        return 0.0


def main():
    cover = make_cover()
    base = make_base()
    pcb, cell = make_dummies()

    report = {
        "overall_mm": {"width_X": round(W, 2), "height_Y": round(H, 2), "depth_round_Z": round(ZC + R1, 2),
                       "depth_board_part_Z": round(HF, 2)},
        "cell_side": "right" if CELL_RIGHT else "left",
        "board_X": [round(XB0, 2), round(XB0 + PCB_W, 2)],
        "cell_axis_X": round(XC, 2),
        "transition": {"concave_radius": RT, "flat_ends_at_X": round(flip(XF), 2),
                       "tangent_on_round": [round(flip(TP[0]), 2), round(TP[1], 2)]},
        "cell_to_module_body_mm": round(abs(XC - kx(124.0 if CELL_RIGHT else 106.0)) - CELL_D / 2, 2),
        "cell_bay_mm": CELL_BAY,
        "interference_mm3": {
            "cover_base": round(volume(cover.intersect(base)), 3),
            "cover_pcb": round(volume(cover.intersect(pcb)), 3),
            "cover_cell": round(volume(cover.intersect(cell)), 3),
            "base_pcb": round(volume(base.intersect(pcb)), 3),
            "base_cell": round(volume(base.intersect(cell)), 3),
        },
        "volume_cm3": {"cover": round(volume(cover) / 1000, 2), "base": round(volume(base) / 1000, 2)},
    }

    cq.exporters.export(cover, os.path.join(OUT, "th_sensor_h2w123_cover.step"))
    cq.exporters.export(base, os.path.join(OUT, "th_sensor_h2w123_base.step"))
    cq.exporters.export(cover, os.path.join(OUT, "th_sensor_h2w123_cover.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(base, os.path.join(OUT, "th_sensor_h2w123_base.stl"), tolerance=0.02, angularTolerance=0.1)

    asm = cq.Assembly(name="th_sensor_h2w123_enclosure")
    asm.add(base, name="base", color=cq.Color(0.85, 0.85, 0.82))
    asm.add(cover, name="cover", color=cq.Color(0.96, 0.96, 0.94, 0.6))
    asm.add(pcb, name="pcb_dummy", color=cq.Color(0.1, 0.45, 0.2))
    asm.add(cell, name="cr123a_dummy", color=cq.Color(0.2, 0.2, 0.25))
    asm.save(os.path.join(OUT, "th_sensor_h2w123_enclosure_assembly.step"))

    for name, wp in (("pcb_dummy", pcb), ("cell_dummy", cell)):
        cq.exporters.export(wp, os.path.join(OUT, "_" + name + ".stl"), tolerance=0.05, angularTolerance=0.2)

    with open(os.path.join(OUT, "enclosure_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
