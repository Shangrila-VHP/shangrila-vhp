#!/usr/bin/env python3
"""Generate the to-scale (16 px = 1 ft) Shangrila-VHP Head Office Floor Plan v1 SVG.

Usage:
    python design-CAD-scripting/floor-plans/generate_vhp_head_office_v1.py

Outputs:
    design-CAD-scripting/floor-plans/vhp-head-office-v1.svg

Design lineage:
    - GitHub Issue #9  (SmartDraw exploration, Nov 19, 2024)
    - LibreOffice Draw Conference Room (Dec 1, 2024)
    - GitHub Issue #103 (VHP Head Office Floor Plan v1)
"""

from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

SCALE = 16  # 16 px = 1 ft
OX = 92     # Building origin X (0 ft) in SVG coordinates
OY = 104    # Building origin Y (0 ft) in SVG coordinates
W_FT = 68
H_FT = 52
BALC_W_FT = 4

CANVAS_W = 1480
CANVAS_H = 1120


def fx(ft: float) -> float:
    return OX + ft * SCALE


def fy(ft: float) -> float:
    return OY + ft * SCALE


def fw(ft: float) -> float:
    return ft * SCALE


def plant(cx_ft: float, cy_ft: float, r_ft: float = 0.85, label: bool = False) -> str:
    """Top-down architectural potted plant symbol."""
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = [
        f'<g class="plant">',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#BBF7D0" stroke="#15803D" stroke-width="1.3"/>',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.58:.1f}" fill="#86EFAC" stroke="#16A34A" stroke-width="0.9"/>',
    ]
    for angle in range(0, 360, 45):
        import math
        rad = math.radians(angle)
        x2 = cx + math.cos(rad) * r * 0.92
        y2 = cy + math.sin(rad) * r * 0.92
        parts.append(
            f'  <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#166534" stroke-width="0.8" opacity="0.65"/>'
        )
    parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.22:.1f}" fill="#78350F"/>')
    if label:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cy + r + 10:.1f}" text-anchor="middle" font-size="7.5" fill="#166534">Plant</text>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def chair(cx_ft: float, cy_ft: float, orient: str = "N", w_ft: float = 1.4, d_ft: float = 1.2) -> str:
    """Top-down chair oriented to face N/S/E/W."""
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(w_ft), fw(d_ft)
    rot = {"N": 0, "E": 90, "S": 180, "W": 270}[orient]
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" '
        f'fill="#FFFFFF" stroke="#475569" stroke-width="1.2"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - d*0.28:.1f}" width="{w:.1f}" height="{d*0.28:.1f}" rx="2" '
        f'fill="#CBD5E1" stroke="#475569" stroke-width="1"/>'
        f'</g>'
    )


def armchair(cx_ft: float, cy_ft: float, orient: str = "W") -> str:
    """Comfortable lounge/nursing armchair."""
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(2.6), fw(2.4)
    rot = {"N": 0, "E": 90, "S": 180, "W": 270}[orient]
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="5" '
        f'fill="#DCFCE7" stroke="#166534" stroke-width="1.4"/>'
        f'<rect x="{-w/2 + 4:.1f}" y="{-d/2 + 3:.1f}" width="{w - 8:.1f}" height="{d - 9:.1f}" rx="3" '
        f'fill="#F0FDF4" stroke="#15803D" stroke-width="0.9"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - 6:.1f}" width="{w:.1f}" height="6" rx="2" '
        f'fill="#86EFAC" stroke="#166534" stroke-width="1"/>'
        f'</g>'
    )


def round_table_with_chairs(cx_ft: float, cy_ft: float, r_ft: float = 2.0, n_chairs: int = 4, offset_deg: float = 45) -> str:
    import math
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = [f'<g>']
    for i in range(n_chairs):
        ang = offset_deg + i * (360 / n_chairs)
        rad = math.radians(ang)
        ch_dist = r_ft + 0.95
        chx = cx_ft + math.cos(rad) * ch_dist
        chy = cy_ft + math.sin(rad) * ch_dist
        rot = ang - 90
        w, d = fw(1.4), fw(1.1)
        parts.append(
            f'<g transform="translate({fx(chx):.1f},{fy(chy):.1f}) rotate({rot:.1f})">'
            f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" '
            f'fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>'
            f'<rect x="{-w/2:.1f}" y="{d/2 - 3.5:.1f}" width="{w:.1f}" height="3.5" rx="1.5" fill="#CBD5E1" stroke="#475569" stroke-width="0.9"/>'
            f'</g>'
        )
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.22:.1f}" fill="none" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2,2"/>')
    parts.append('</g>')
    return "\n".join(parts)


def door_swing(hx_ft: float, hy_ft: float, width_ft: float, start_deg: float, end_deg: float, stroke: str = "#1E293B") -> str:
    """Draw a door leaf + 90-degree dashed swing arc.
    Angles in standard SVG degrees (0=East/+X, 90=South/+Y, 180=West/-X, 270=North/-Y).
    Door leaf is drawn along start_deg; arc sweeps from start_deg to end_deg.
    """
    import math
    hx, hy, r = fx(hx_ft), fy(hy_ft), fw(width_ft)
    sr, er = math.radians(start_deg), math.radians(end_deg)
    x1, y1 = hx + r * math.cos(sr), hy + r * math.sin(sr)
    x2, y2 = hx + r * math.cos(er), hy + r * math.sin(er)
    diff = (end_deg - start_deg) % 360
    sweep = 1 if diff <= 180 else 0
    return (
        f'<g class="door">'
        f'  <path d="M {x1:.1f} {y1:.1f} A {r:.1f} {r:.1f} 0 0 {sweep} {x2:.1f} {y2:.1f}" '
        f'fill="none" stroke="#64748B" stroke-width="1.0" stroke-dasharray="4,3"/>'
        f'  <line x1="{hx:.1f}" y1="{hy:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{stroke}" stroke-width="2.6" stroke-linecap="round"/>'
        f'</g>'
    )


def wall_opening(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float, color: str = "#FFFFFF") -> str:
    return (
        f'<line x1="{fx(x1_ft):.1f}" y1="{fy(y1_ft):.1f}" x2="{fx(x2_ft):.1f}" y2="{fy(y2_ft):.1f}" '
        f'stroke="{color}" stroke-width="7.2" stroke-linecap="butt"/>'
    )


def window_seg(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float) -> str:
    x1, y1, x2, y2 = fx(x1_ft), fy(y1_ft), fx(x2_ft), fy(y2_ft)
    return (
        f'<g class="window">'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#E0F2FE" stroke-width="6.5" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#0284C7" stroke-width="2.0" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#FFFFFF" stroke-width="0.9" stroke-dasharray="6,4" opacity="0.8"/>'
        f'</g>'
    )


def turning_circle(cx_ft: float, cy_ft: float, label: str = "5' AODA") -> str:
    """5 ft diameter (2.5 ft radius) wheelchair turning radius indicator."""
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(2.5)
    return (
        f'<g opacity="0.65">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#0284C7" stroke-width="1.1" stroke-dasharray="5,4"/>'
        f'  <text x="{cx:.1f}" y="{cy + 3:.1f}" text-anchor="middle" font-size="7.5" fill="#0369A1" font-weight="600">{label}</text>'
        f'</g>'
    )


def room_label(cx_ft: float, cy_ft: float, lines: list[str], sub: str = "", badge: str = "", bg: str = "") -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    total_lines = len(lines) + (1 if sub else 0) + (1 if badge else 0)
    line_h = 12.5
    start_y = cy - ((total_lines - 1) * line_h) / 2
    parts = ['<g class="room-label">']
    if bg:
        box_w = max([len(l) for l in lines] + [len(sub) * 0.85, len(badge) * 0.85]) * 6.0 + 16
        box_h = total_lines * line_h + 10
        parts.append(
            f'  <rect x="{cx - box_w/2:.1f}" y="{start_y - 11:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="4" '
            f'fill="{bg}" fill-opacity="0.88" stroke="none"/>'
        )
    cur_y = start_y
    for l in lines:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F172A">{xml_esc(l)}</text>'
        )
        cur_y += line_h
    if sub:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="8.8" font-weight="500" fill="#475569">{xml_esc(sub)}</text>'
        )
        cur_y += line_h
    if badge:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="8.0" font-weight="700" fill="#0369A1">{xml_esc(badge)}</text>'
        )
    parts.append('</g>')
    return "\n".join(parts)


def dim_h(x1_ft: float, x2_ft: float, y_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    x1, x2 = fx(x1_ft), fx(x2_ft)
    mid = (x1 + x2) / 2
    box_w = max(36, len(label) * 6.4 + 12)
    parts = [f'<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x1:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{y_svg:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg-4:.1f}" x2="{x1:.1f}" y2="{y_svg+4:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg-4:.1f}" x2="{x2:.1f}" y2="{y_svg+4:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <rect x="{mid - box_w/2:.1f}" y="{y_svg-7.5:.1f}" width="{box_w:.1f}" height="14" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{mid:.1f}" y="{y_svg+3:.1f}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#1E293B">{xml_esc(label)}</text>')
    parts.append('</g>')
    return "\n".join(parts)


def dim_v(y1_ft: float, y2_ft: float, x_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    y1, y2 = fy(y1_ft), fy(y2_ft)
    mid = (y1 + y2) / 2
    box_h = max(32, len(label) * 6.2 + 12)
    parts = [f'<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{tick_to_svg:.1f}" y2="{y1:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y2:.1f}" x2="{tick_to_svg:.1f}" y2="{y2:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{x_svg:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x_svg-4:.1f}" y1="{y1:.1f}" x2="{x_svg+4:.1f}" y2="{y1:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <line x1="{x_svg-4:.1f}" y1="{y2:.1f}" x2="{x_svg+4:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <rect x="{x_svg-11:.1f}" y="{mid - box_h/2:.1f}" width="22" height="{box_h:.1f}" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{x_svg:.1f}" y="{mid+3:.1f}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#1E293B" transform="rotate(-90,{x_svg:.1f},{mid:.1f})">{xml_esc(label)}</text>')
    parts.append('</g>')
    return "\n".join(parts)


def build_svg() -> str:
    out: list[str] = []

    out.append(f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="{CANVAS_W}" height="{CANVAS_H}" font-family="'Segoe UI', 'Helvetica Neue', Arial, sans-serif">
  <defs>
    <!-- Subtle 1 ft drafting grid (16 px) -->
    <pattern id="grid1ft" width="{SCALE}" height="{SCALE}" patternUnits="userSpaceOnUse">
      <path d="M {SCALE} 0 L 0 0 0 {SCALE}" fill="none" stroke="#CBD5E1" stroke-width="0.45" opacity="0.55"/>
    </pattern>
    <!-- Major 4 ft drafting grid (64 px) -->
    <pattern id="grid4ft" width="{SCALE*4}" height="{SCALE*4}" patternUnits="userSpaceOnUse">
      <rect width="{SCALE*4}" height="{SCALE*4}" fill="url(#grid1ft)"/>
      <path d="M {SCALE*4} 0 L 0 0 0 {SCALE*4}" fill="none" stroke="#94A3B8" stroke-width="0.7" opacity="0.55"/>
    </pattern>
    <!-- Non-slip hatched shower entry mat -->
    <pattern id="nonslip" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="6" stroke="#0284C7" stroke-width="1.3" opacity="0.5"/>
    </pattern>
    <!-- Balcony decking lines -->
    <pattern id="decking" width="8" height="16" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="16" stroke="#92400E" stroke-width="0.8" opacity="0.3"/>
    </pattern>
  </defs>

  <!-- Drafting Sheet Background & Border -->
  <rect x="0" y="0" width="{CANVAS_W}" height="{CANVAS_H}" fill="#F8FAFC"/>
  <rect x="14" y="14" width="{CANVAS_W - 28}" height="{CANVAS_H - 28}" fill="none" stroke="#334155" stroke-width="1.6"/>
  <rect x="18" y="18" width="{CANVAS_W - 36}" height="{CANVAS_H - 36}" fill="none" stroke="#94A3B8" stroke-width="0.6"/>

  <!-- Top Header Strip -->
  <text x="{OX}" y="42" font-size="16" font-weight="800" fill="#0F172A" letter-spacing="0.4">SHANGRILA-VHP HEAD OFFICE — CONCEPTUAL FLOOR PLAN (v1.0)</text>
  <text x="{OX + 585}" y="42" font-size="10.5" fill="#475569">68' × 52' Envelope (3,536 sq ft Interior + 72 sq ft Balcony)  •  Scale: 16 px = 1 ft  •  Issue #103</text>
''')

    # ── ROOM ZONE FILLS ─────────────────────────────────────────────────────
    rooms = [
        # (x, y, w, h, fill, label_id)
        (0, 0, 24, 22, "#E0F2FE", "Washroom"),          # Dignity & Family Wing
        (0, 22, 14, 12, "#DCFCE7", "Nursing"),          # Dignity & Family Wing
        (0, 34, 18, 18, "#FEF9C3", "Admin"),            # Operations & Care
        (18, 40, 8, 12, "#F1F5F9", "Storage"),          # Operations & Care
        (28, 0, 18, 18, "#FFF7ED", "Kitchenette"),      # Community & Collaboration
        (20, 22, 26, 18, "#FFEDD5", "CollabHub"),       # Community & Collaboration
        (26, 40, 20, 12, "#FEF3C7", "Library"),         # Community & Collaboration
        (46, 0, 22, 26, "#EEF2FF", "Conference"),       # Meeting & Welcome
        (54, 26, 14, 9, "#E0E7FF", "Intake"),           # Meeting & Welcome
        (46, 35, 22, 17, "#F0FDF4", "Reception"),       # Meeting & Welcome
        (46, 26, 8, 9, "#F0FDF4", "Vestibule"),         # Reception vestibule
        # Corridors
        (24, 0, 4, 22, "#FFFFFF", "CorrNS"),
        (24, 18, 22, 4, "#FFFFFF", "CorrEW"),
        (14, 22, 6, 12, "#FFFFFF", "CorrW"),
        (18, 34, 2, 6, "#FFFFFF", "CorrLC"),
    ]
    out.append('  <!-- Room Zone Fills -->')
    for x, y, w, h, fill, _id in rooms:
        out.append(f'  <rect id="zone-{_id}" x="{fx(x):.1f}" y="{fy(y):.1f}" width="{fw(w):.1f}" height="{fw(h):.1f}" fill="{fill}"/>')

    # Exterior Balcony
    out.append(f'''
  <!-- Exterior Balcony (4' x 18' = 72 sq ft) -->
  <rect x="{fx(68):.1f}" y="{fy(4):.1f}" width="{fw(4):.1f}" height="{fw(18):.1f}" fill="#FEF3C7" stroke="#78350F" stroke-width="2.2"/>
  <rect x="{fx(68):.1f}" y="{fy(4):.1f}" width="{fw(4):.1f}" height="{fw(18):.1f}" fill="url(#decking)"/>
  <line x1="{fx(71.85):.1f}" y1="{fy(4):.1f}" x2="{fx(71.85):.1f}" y2="{fy(22):.1f}" stroke="#78350F" stroke-width="1.2" stroke-dasharray="4,2"/>
  <text x="{fx(70):.1f}" y="{fy(13):.1f}" text-anchor="middle" font-size="9" font-weight="700" fill="#78350F" transform="rotate(-90,{fx(70):.1f},{fy(13):.1f})">BALCONY • 4' × 18' (72 sq ft)</text>
''')

    # Subtle drafting grid overlay across interior footprint
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')

    # ── CORRIDOR LABELS & AODA TURNING CIRCLES ──────────────────────────────
    out.append('  <!-- Corridor Annotations & Turning Circles -->')
    out.append(turning_circle(12.8, 11.4, "5' AODA"))
    out.append(turning_circle(17.0, 28.0, "5' AODA"))
    out.append(turning_circle(57.0, 47.0, "5' AODA"))
    out.append(f'<text x="{fx(26):.1f}" y="{fy(9.5):.1f}" text-anchor="middle" font-size="7.5" fill="#64748B" font-weight="600" transform="rotate(-90,{fx(26):.1f},{fy(9.5):.1f})">4\' CLEAR CORRIDOR</text>')
    out.append(f'<text x="{fx(35):.1f}" y="{fy(20.3):.1f}" text-anchor="middle" font-size="7.5" fill="#64748B" font-weight="600">4\' CLEAR HALLWAY (EAST–WEST SPINE)</text>')
    out.append(f'<text x="{fx(17):.1f}" y="{fy(23.5):.1f}" text-anchor="middle" font-size="7.0" fill="#64748B" font-weight="600">6\' WEST</text>')
    out.append(f'<text x="{fx(17):.1f}" y="{fy(24.4):.1f}" text-anchor="middle" font-size="7.0" fill="#64748B" font-weight="600">HALL</text>')

    # ── FIXTURES & FURNITURE ────────────────────────────────────────────────
    out.append('\n  <!-- ═══ 1. GENDER-NEUTRAL WASHROOM & SHOWER SUITE (0..24, 0..22) ═══ -->')
    # 3 enclosed toilet stalls along west wall (x: 0..5.5, y: 2..6, 6..10, 10..14)
    for i, sy in enumerate([2.0, 6.0, 10.0], start=1):
        out.append(f'  <rect x="{fx(0):.1f}" y="{fy(sy):.1f}" width="{fw(5.5):.1f}" height="{fw(4.0):.1f}" fill="#F0F9FF" stroke="#334155" stroke-width="1.6"/>')
        # Toilet tank + bowl against west wall
        out.append(f'  <rect x="{fx(0.35):.1f}" y="{fy(sy+1.25):.1f}" width="{fw(0.75):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.2"/>')
        out.append(f'  <ellipse cx="{fx(1.85):.1f}" cy="{fy(sy+2.0):.1f}" rx="{fw(0.8):.1f}" ry="{fw(0.6):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.2"/>')
        # Grab bars inside stall
        out.append(f'  <line x1="{fx(0.5):.1f}" y1="{fy(sy+0.35):.1f}" x2="{fx(3.0):.1f}" y2="{fy(sy+0.35):.1f}" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round"/>')
        # Stall door opening & swing (inward on north hinge)
        out.append(wall_opening(5.5, sy + 1.6, 5.5, sy + 3.6, "#F0F9FF"))
        out.append(door_swing(5.5, sy + 1.6, 2.0, 180, 90, "#334155"))
        out.append(f'  <text x="{fx(3.7):.1f}" y="{fy(sy+0.95):.1f}" text-anchor="middle" font-size="7.2" fill="#334155" font-weight="600">Stall {i}</text>')

    # 3 vanity sinks along north wall (x: 7..17, y: 0..2.2)
    out.append(f'  <rect x="{fx(7.0):.1f}" y="{fy(0.2):.1f}" width="{fw(10.0):.1f}" height="{fw(2.0):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>')
    for sx in [8.7, 12.0, 15.3]:
        out.append(f'  <ellipse cx="{fx(sx):.1f}" cy="{fy(1.25):.1f}" rx="{fw(0.85):.1f}" ry="{fw(0.62):.1f}" fill="#E0F2FE" stroke="#0369A1" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{fx(sx):.1f}" cy="{fy(0.65):.1f}" r="2.2" fill="#334155"/>')
    out.append(f'  <text x="{fx(12.0):.1f}" y="{fy(3.15):.1f}" text-anchor="middle" font-size="7.5" fill="#0369A1" font-weight="600">3 Vanity Sinks</text>')

    # 2 waste baskets directly flanking sinks
    for bx in [5.7, 17.3]:
        out.append(f'  <rect x="{fx(bx):.1f}" y="{fy(0.45):.1f}" width="{fw(1.0):.1f}" height="{fw(1.2):.1f}" rx="2" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
        out.append(f'  <text x="{fx(bx+0.5):.1f}" y="{fy(1.18):.1f}" text-anchor="middle" font-size="6.0" fill="#1E293B" font-weight="700">BIN</text>')

    # Diaper changing station tucked behind privacy baffle near sinks
    out.append(f'  <rect x="{fx(19.6):.1f}" y="{fy(0.4):.1f}" width="{fw(3.8):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.3"/>')
    out.append(f'  <rect x="{fx(19.9):.1f}" y="{fy(0.7):.1f}" width="{fw(3.2):.1f}" height="{fw(1.3):.1f}" rx="2" fill="#FFFBEB" stroke="#B45309" stroke-width="0.8"/>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.25):.1f}" text-anchor="middle" font-size="7.1" fill="#92400E" font-weight="700">Diaper Changing</text>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.95):.1f}" text-anchor="middle" font-size="6.8" fill="#92400E">Station</text>')

    # 2 spaced stand-up showers at bottom-left (x: 0.5..5.0 & 6.5..11.0, y: 16.5..21.5)
    for idx, shx in enumerate([0.5, 6.5], start=1):
        # Non-slip entry mat
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(14.9):.1f}" width="{fw(4.5):.1f}" height="{fw(1.6):.1f}" fill="url(#nonslip)" stroke="#0284C7" stroke-width="0.9" stroke-dasharray="3,2"/>')
        # Shower stall
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(16.5):.1f}" width="{fw(4.5):.1f}" height="{fw(5.0):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.8"/>')
        # Drain X
        out.append(f'  <line x1="{fx(shx):.1f}" y1="{fy(16.5):.1f}" x2="{fx(shx+4.5):.1f}" y2="{fy(21.5):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
        out.append(f'  <line x1="{fx(shx+4.5):.1f}" y1="{fy(16.5):.1f}" x2="{fx(shx):.1f}" y2="{fy(21.5):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
        out.append(f'  <circle cx="{fx(shx+2.25):.1f}" cy="{fy(19.0):.1f}" r="4.5" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.2"/>')
        # Grab bar along side wall
        out.append(f'  <line x1="{fx(shx+0.35):.1f}" y1="{fy(17.5):.1f}" x2="{fx(shx+0.35):.1f}" y2="{fy(20.5):.1f}" stroke="#0284C7" stroke-width="2.6" stroke-linecap="round"/>')
        out.append(f'  <text x="{fx(shx+2.25):.1f}" y="{fy(17.65):.1f}" text-anchor="middle" font-size="7.4" font-weight="700" fill="#0369A1">Shower {idx}</text>')
    out.append(f'  <text x="{fx(5.75):.1f}" y="{fy(14.5):.1f}" text-anchor="middle" font-size="6.8" fill="#0369A1" font-weight="600">Non-slip entry zones • 1.5\' privacy gap</text>')

    # Wall-mounted accessible seating bench along south wall + flanking plants
    out.append(f'  <rect x="{fx(13.2):.1f}" y="{fy(20.15):.1f}" width="{fw(6.2):.1f}" height="{fw(1.45):.1f}" rx="3" fill="#E2E8F0" stroke="#334155" stroke-width="1.4"/>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(21.05):.1f}" text-anchor="middle" font-size="6.4" font-weight="700" fill="#1E293B">Accessible Bench</text>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(19.75):.1f}" text-anchor="middle" font-size="6.2" fill="#475569">(Wall-Mounted)</text>')
    out.append(plant(12.1, 20.8, 0.72))
    out.append(plant(20.7, 20.8, 0.72))

    # Gym-style L-shaped privacy entry baffle (blocks sightlines from hall)
    out.append(f'  <polyline points="{fx(24):.1f},{fy(5.8):.1f} {fx(19.5):.1f},{fy(5.8):.1f} {fx(19.5):.1f},{fy(13.2):.1f}" fill="none" stroke="#334155" stroke-width="3.6" stroke-linejoin="miter"/>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(12.2):.1f}" text-anchor="middle" font-size="6.8" fill="#334155" font-weight="700">Privacy</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(12.9):.1f}" text-anchor="middle" font-size="6.8" fill="#334155" font-weight="700">Baffle</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(14.5):.1f}" text-anchor="middle" font-size="8.0" fill="#475569">↓ Entry</text>')

    out.append(room_label(12.6, 6.2, ["GENDER-NEUTRAL WASHROOM", "& SHOWER SUITE"], "24' × 22'  •  528 sq ft", "NO URINALS  •  GRAB BARS", "#E0F2FE"))

    # ── 2. NURSING / BREASTFEEDING & FAMILY ROOM (0..14, 22..34) ────────────
    out.append('\n  <!-- ═══ 2. NURSING / BREASTFEEDING & FAMILY ROOM (0..14, 22..34) ═══ -->')
    out.append(armchair(3.4, 25.4, "W"))
    out.append(armchair(3.4, 29.8, "W"))
    # Small round side table between armchairs
    out.append(f'  <circle cx="{fx(3.4):.1f}" cy="{fy(27.6):.1f}" r="{fw(0.75):.1f}" fill="#FFFFFF" stroke="#166534" stroke-width="1.3"/>')
    out.append(f'  <text x="{fx(3.4):.1f}" y="{fy(32.1):.1f}" text-anchor="middle" font-size="7.0" fill="#166534" font-weight="600">2 Chairs + Side Table</text>')
    # Baby changing table along north wall
    out.append(f'  <rect x="{fx(8.2):.1f}" y="{fy(22.4):.1f}" width="{fw(4.4):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.3"/>')
    out.append(f'  <text x="{fx(10.4):.1f}" y="{fy(23.6):.1f}" text-anchor="middle" font-size="7.0" fill="#92400E" font-weight="700">Changing Table</text>')
    out.append(plant(1.2, 23.2, 0.72))
    out.append(room_label(9.3, 27.6, ["NURSING &", "FAMILY ROOM"], "14' × 12'  •  168 sq ft", "PRIVATE  •  DAYLIGHT", "#DCFCE7"))

    # ── 3. PRIVATE CLINICAL / ADMIN OFFICE (0..18, 34..52) ──────────────────
    out.append('\n  <!-- ═══ 3. PRIVATE CLINICAL / ADMIN OFFICE (0..18, 34..52) ═══ -->')
    # Bookshelf along west wall
    out.append(f'  <rect x="{fx(0.35):.1f}" y="{fy(36.0):.1f}" width="{fw(1.3):.1f}" height="{fw(6.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(1.0):.1f}" y="{fy(39.25):.1f}" text-anchor="middle" font-size="6.8" fill="#334155" transform="rotate(-90,{fx(1.0):.1f},{fy(39.25):.1f})">Bookshelf</text>')
    # L-shaped desk in SW corner
    out.append(f'  <path d="M {fx(1.8):.1f} {fy(44.8):.1f} H {fx(9.0):.1f} V {fy(47.0):.1f} H {fx(4.0):.1f} V {fy(50.6):.1f} H {fx(1.8):.1f} Z" fill="#FFFFFF" stroke="#334155" stroke-width="1.5"/>')
    out.append(chair(5.5, 48.2, "N"))
    out.append(chair(5.6, 43.3, "S"))
    out.append(chair(7.7, 43.3, "S"))
    out.append(plant(16.2, 50.2, 0.85))
    out.append(room_label(10.8, 39.2, ["PRIVATE CLINICAL /", "ADMIN OFFICE"], "18' × 18'  •  324 sq ft", "SOUND-INSULATED", "#FEF9C3"))

    # ── 4. STORAGE, FILING & MECHANICAL (18..26, 40..52) ────────────────────
    out.append('\n  <!-- ═══ 4. STORAGE, FILING & MECHANICAL (18..26, 40..52) ═══ -->')
    # Filing cabinets on west & south walls
    out.append(f'  <rect x="{fx(18.35):.1f}" y="{fy(43.5):.1f}" width="{fw(1.5):.1f}" height="{fw(6.5):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(19.1):.1f}" y="{fy(46.75):.1f}" text-anchor="middle" font-size="6.4" fill="#1E293B" transform="rotate(-90,{fx(19.1):.1f},{fy(46.75):.1f})">Filing</text>')
    out.append(f'  <rect x="{fx(18.5):.1f}" y="{fy(50.2):.1f}" width="{fw(6.8):.1f}" height="{fw(1.4):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(21.9):.1f}" y="{fy(51.15):.1f}" text-anchor="middle" font-size="6.6" fill="#1E293B">Supply / Mechanical</text>')
    # Print/network rack on east wall
    out.append(f'  <rect x="{fx(24.1):.1f}" y="{fy(43.2):.1f}" width="{fw(1.5):.1f}" height="{fw(5.2):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(24.85):.1f}" y="{fy(45.8):.1f}" text-anchor="middle" font-size="6.2" fill="#1E293B" transform="rotate(-90,{fx(24.85):.1f},{fy(45.8):.1f})">Print / IT</text>')
    out.append(room_label(22.0, 46.2, ["STORAGE &", "FILING"], "8' × 12' • 96 ft²", "", "#F1F5F9"))

    # ── 5. KITCHENETTE & DINING LOUNGE (28..46, 0..18) ──────────────────────
    out.append('\n  <!-- ═══ 5. KITCHENETTE & DINING LOUNGE (28..46, 0..18) ═══ -->')
    # Counter wall along west side
    out.append(f'  <rect x="{fx(28.2):.1f}" y="{fy(1.4):.1f}" width="{fw(2.4):.1f}" height="{fw(13.0):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>')
    # Fridge
    out.append(f'  <rect x="{fx(28.3):.1f}" y="{fy(1.5):.1f}" width="{fw(2.2):.1f}" height="{fw(2.6):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(29.4):.1f}" y="{fy(3.0):.1f}" text-anchor="middle" font-size="6.6" font-weight="700" fill="#1E293B">Fridge</text>')
    # Double sink
    out.append(f'  <rect x="{fx(28.55):.1f}" y="{fy(6.8):.1f}" width="{fw(1.6):.1f}" height="{fw(1.3):.1f}" rx="2" fill="#E0F2FE" stroke="#0369A1" stroke-width="1"/>')
    out.append(f'  <rect x="{fx(28.55):.1f}" y="{fy(8.3):.1f}" width="{fw(1.6):.1f}" height="{fw(1.3):.1f}" rx="2" fill="#E0F2FE" stroke="#0369A1" stroke-width="1"/>')
    out.append(f'  <text x="{fx(29.4):.1f}" y="{fy(12.2):.1f}" text-anchor="middle" font-size="6.2" fill="#475569" transform="rotate(-90,{fx(29.4):.1f},{fy(12.2):.1f})">Soup / Coffee</text>')
    # Two 4-seat round dining tables
    out.append(round_table_with_chairs(36.0, 6.2, 2.0, 4, 45))
    out.append(round_table_with_chairs(41.4, 12.6, 2.0, 4, 45))
    out.append(plant(44.4, 1.8, 0.85))
    # Large biophilic plant at corridor junction (exact SmartDraw detail)
    out.append(plant(26.1, 19.9, 1.25))
    out.append(f'<text x="{fx(26.1):.1f}" y="{fy(18.1):.1f}" text-anchor="middle" font-size="6.6" fill="#166534" font-weight="700">Biophilic Plant</text>')
    out.append(room_label(35.3, 14.3, ["KITCHENETTE &", "DINING LOUNGE"], "18' × 18'  •  324 sq ft", "", "#FFF7ED"))

    # ── 6. MAKE SPACE COLLABORATION HUB (20..46, 22..40) ────────────────────
    out.append('\n  <!-- ═══ 6. MAKE SPACE COLLABORATION HUB (20..46, 22..40) ═══ -->')
    # Two inward-facing 4-seat team work tables (replaces back-to-back cubicles)
    for ty in [26.8, 33.8]:
        out.append(f'  <rect x="{fx(22.2):.1f}" y="{fy(ty):.1f}" width="{fw(6.6):.1f}" height="{fw(2.6):.1f}" rx="3" fill="#FFFFFF" stroke="#334155" stroke-width="1.5"/>')
        out.append(chair(23.8, ty - 0.85, "S"))
        out.append(chair(27.2, ty - 0.85, "S"))
        out.append(chair(23.8, ty + 3.45, "N"))
        out.append(chair(27.2, ty + 3.45, "N"))
    out.append(f'  <text x="{fx(25.5):.1f}" y="{fy(28.4):.1f}" text-anchor="middle" font-size="7.2" fill="#334155" font-weight="600">Team Pod A (4)</text>')
    out.append(f'  <text x="{fx(25.5):.1f}" y="{fy(35.4):.1f}" text-anchor="middle" font-size="7.2" fill="#334155" font-weight="600">Team Pod B (4)</text>')

    # Mobile whiteboard divider
    out.append(f'  <rect x="{fx(31.2):.1f}" y="{fy(26.6):.1f}" width="{fw(0.45):.1f}" height="{fw(9.6):.1f}" rx="1" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.4" stroke-dasharray="6,2"/>')
    out.append(f'  <text x="{fx(32.35):.1f}" y="{fy(31.4):.1f}" text-anchor="middle" font-size="6.8" fill="#475569" transform="rotate(-90,{fx(32.35):.1f},{fy(31.4):.1f})">Mobile Whiteboard</text>')

    # Soft-seating lounge nook (sofa + coffee table + 2 lounge chairs)
    out.append(f'  <rect x="{fx(42.5):.1f}" y="{fy(25.5):.1f}" width="{fw(2.6):.1f}" height="{fw(7.6):.1f}" rx="4" fill="#FED7AA" stroke="#9A3412" stroke-width="1.4"/>')
    out.append(f'  <rect x="{fx(44.3):.1f}" y="{fy(25.5):.1f}" width="{fw(0.8):.1f}" height="{fw(7.6):.1f}" rx="2" fill="#FDBA74" stroke="#9A3412" stroke-width="1"/>')
    out.append(f'  <rect x="{fx(38.8):.1f}" y="{fy(27.3):.1f}" width="{fw(2.0):.1f}" height="{fw(4.0):.1f}" rx="3" fill="#FFFFFF" stroke="#475569" stroke-width="1.2"/>')
    out.append(armchair(35.6, 27.6, "E"))
    out.append(armchair(35.6, 31.2, "E"))
    out.append(plant(44.2, 23.6, 0.85))
    out.append(room_label(39.4, 36.2, ["MAKE SPACE COLLABORATION HUB"], "26' × 18'  •  468 sq ft", "CSI / OPEN-TEAM PODS", "#FFEDD5"))

    # ── 7. RESOURCE LIBRARY & TRAINING NOOK (26..46, 40..52) ────────────────
    out.append('\n  <!-- ═══ 7. RESOURCE LIBRARY & TRAINING NOOK (26..46, 40..52) ═══ -->')
    # Bookshelves along west & east walls (keeping south window clear!)
    out.append(f'  <rect x="{fx(26.3):.1f}" y="{fy(41.8):.1f}" width="{fw(1.3):.1f}" height="{fw(8.4):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(26.95):.1f}" y="{fy(46.0):.1f}" text-anchor="middle" font-size="6.4" fill="#1E293B" transform="rotate(-90,{fx(26.95):.1f},{fy(46.0):.1f})">Shelving</text>')
    out.append(f'  <rect x="{fx(44.4):.1f}" y="{fy(41.8):.1f}" width="{fw(1.3):.1f}" height="{fw(8.4):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(45.05):.1f}" y="{fy(46.0):.1f}" text-anchor="middle" font-size="6.4" fill="#1E293B" transform="rotate(-90,{fx(45.05):.1f},{fy(46.0):.1f})">Shelving</text>')
    # Two 4-seat study tables
    for sx in [29.6, 37.6]:
        out.append(f'  <rect x="{fx(sx):.1f}" y="{fy(45.2):.1f}" width="{fw(4.8):.1f}" height="{fw(2.4):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>')
        out.append(chair(sx + 1.2, 44.35, "S"))
        out.append(chair(sx + 3.6, 44.35, "S"))
        out.append(chair(sx + 1.2, 48.45, "N"))
        out.append(chair(sx + 3.6, 48.45, "N"))
    out.append(room_label(36.0, 42.1, ["RESOURCE LIBRARY & TRAINING NOOK"], "20' × 12'  •  240 sq ft", "", "#FEF3C7"))

    # ── 8. CONFERENCE & PRESENTATION ROOM (46..68, 0..26) ───────────────────
    out.append('\n  <!-- ═══ 8. CONFERENCE & PRESENTATION ROOM (46..68, 0..26) ═══ -->')
    # Projector screen on north wall (LibreOffice Draw gold accent!)
    out.append(f'  <rect x="{fx(50.0):.1f}" y="{fy(0.35):.1f}" width="{fw(13.0):.1f}" height="{fw(0.65):.1f}" fill="#EAB308" stroke="#713F12" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(56.5):.1f}" y="{fy(1.85):.1f}" text-anchor="middle" font-size="8.0" font-weight="700" fill="#713F12">PROJECTOR SCREEN</text>')
    # Presenter zone
    out.append(f'  <rect x="{fx(51.5):.1f}" y="{fy(2.6):.1f}" width="{fw(10.0):.1f}" height="{fw(2.4):.1f}" rx="12" fill="none" stroke="#6366F1" stroke-width="1.0" stroke-dasharray="4,3"/>')
    out.append(f'  <text x="{fx(56.5):.1f}" y="{fy(4.1):.1f}" text-anchor="middle" font-size="7.6" font-weight="600" fill="#4338CA">Presenter Zone</text>')
    # Main conference table & 8 chairs
    out.append(f'  <rect x="{fx(52.0):.1f}" y="{fy(9.4):.1f}" width="{fw(8.8):.1f}" height="{fw(8.6):.1f}" rx="5" fill="#FFFFFF" stroke="#312E81" stroke-width="1.8"/>')
    out.append(f'  <rect x="{fx(52.7):.1f}" y="{fy(10.1):.1f}" width="{fw(7.4):.1f}" height="{fw(7.2):.1f}" rx="3" fill="#EEF2FF" stroke="#818CF8" stroke-width="0.9"/>')
    for cy in [10.8, 13.7, 16.6]:
        out.append(chair(51.0, cy, "E"))
        out.append(chair(61.8, cy, "W"))
    out.append(chair(56.4, 8.4, "S"))
    out.append(chair(56.4, 19.0, "N"))
    out.append(f'  <text x="{fx(56.4):.1f}" y="{fy(13.3):.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1E1B4B">CONFERENCE &amp;</text>')
    out.append(f'  <text x="{fx(56.4):.1f}" y="{fy(14.3):.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1E1B4B">PRESENTATION ROOM</text>')
    out.append(f'  <text x="{fx(56.4):.1f}" y="{fy(15.4):.1f}" text-anchor="middle" font-size="8.2" fill="#4338CA">22\' × 26\'  •  572 sq ft</text>')
    # 3-Station Laptop Bar along south wall (facing projector!)
    out.append(f'  <rect x="{fx(53.0):.1f}" y="{fy(23.1):.1f}" width="{fw(13.2):.1f}" height="{fw(2.3):.1f}" fill="#C7D2FE" stroke="#312E81" stroke-width="1.4"/>')
    for lx in [55.2, 59.6, 64.0]:
        # Laptop base + screen
        out.append(f'  <rect x="{fx(lx-0.9):.1f}" y="{fy(23.65):.1f}" width="{fw(1.8):.1f}" height="{fw(1.25):.1f}" rx="1.5" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.1"/>')
        out.append(f'  <rect x="{fx(lx-0.75):.1f}" y="{fy(23.78):.1f}" width="{fw(1.5):.1f}" height="{fw(0.7):.1f}" fill="#38BDF8" stroke="#0284C7" stroke-width="0.6"/>')
    out.append(f'  <text x="{fx(59.6):.1f}" y="{fy(22.55):.1f}" text-anchor="middle" font-size="7.4" font-weight="700" fill="#312E81">3-Station Laptop Bar (Dec 1 Layout)</text>')
    out.append(plant(47.8, 1.9, 0.85))
    out.append(f'  <text x="{fx(66.8):.1f}" y="{fy(13.0):.1f}" text-anchor="middle" font-size="7.2" fill="#4338CA" font-weight="600" transform="rotate(-90,{fx(66.8):.1f},{fy(13.0):.1f})">Sliding Glass Doors →</text>')

    # ── 9. PRIVATE INTAKE / HUDDLE ROOM (54..68, 26..35) ────────────────────
    out.append('\n  <!-- ═══ 9. PRIVATE INTAKE / HUDDLE ROOM (54..68, 26..35) ═══ -->')
    out.append(round_table_with_chairs(62.8, 30.8, 1.6, 3, 180))
    out.append(room_label(57.8, 28.4, ["INTAKE /", "HUDDLE"], "14' × 9' • 126 ft²", "", "#E0E7FF"))

    # ── 10. RECEPTION & WELCOME LOBBY (46..68, 35..52 + 46..54, 26..35) ─────
    out.append('\n  <!-- ═══ 10. RECEPTION & WELCOME LOBBY (446 sq ft incl. vestibule) ═══ -->')
    # Curved reception desk facing south main entrance
    out.append(f'  <path d="M {fx(53.0):.1f} {fy(40.8):.1f} Q {fx(57.2):.1f} {fy(45.2):.1f} {fx(61.4):.1f} {fy(40.8):.1f} L {fx(60.0):.1f} {fy(39.8):.1f} Q {fx(57.2):.1f} {fy(43.2):.1f} {fx(54.4):.1f} {fy(39.8):.1f} Z" fill="#FFFFFF" stroke="#166534" stroke-width="1.8"/>')
    out.append(chair(57.2, 39.2, "S"))
    out.append(f'  <text x="{fx(57.2):.1f}" y="{fy(41.9):.1f}" text-anchor="middle" font-size="7.3" font-weight="700" fill="#166534">Reception Desk</text>')
    # Visitor seating along west wall
    out.append(f'  <rect x="{fx(46.7):.1f}" y="{fy(41.2):.1f}" width="{fw(2.4):.1f}" height="{fw(7.2):.1f}" rx="4" fill="#DCFCE7" stroke="#166534" stroke-width="1.3"/>')
    out.append(f'  <text x="{fx(47.9):.1f}" y="{fy(44.8):.1f}" text-anchor="middle" font-size="7.0" fill="#166534" font-weight="600" transform="rotate(-90,{fx(47.9):.1f},{fy(44.8):.1f})">Visitor Seating</text>')
    # Community info board on east wall
    out.append(f'  <rect x="{fx(66.9):.1f}" y="{fy(39.5):.1f}" width="{fw(0.7):.1f}" height="{fw(7.5):.1f}" fill="#FEF08A" stroke="#854D0E" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(65.9):.1f}" y="{fy(43.25):.1f}" text-anchor="middle" font-size="6.8" fill="#854D0E" font-weight="600" transform="rotate(-90,{fx(65.9):.1f},{fy(43.25):.1f})">Community Info Board</text>')
    # Flanking entrance plants
    out.append(plant(51.4, 50.0, 1.0))
    out.append(plant(62.8, 50.0, 1.0))
    out.append(room_label(57.2, 36.8, ["RECEPTION & WELCOME LOBBY"], "446 sq ft (incl. vestibule)", "", "#F0FDF4"))
    out.append(f'  <text x="{fx(57.0):.1f}" y="{fy(53.05):.1f}" text-anchor="middle" font-size="8.0" font-weight="700" fill="#0F172A">▲ MAIN ACCESSIBLE ENTRANCE (6\'-0\" Double Door)</text>')

    # ── INTERIOR WALLS ──────────────────────────────────────────────────────
    out.append('\n  <!-- Interior Partition Walls -->')
    interior_walls = [
        # Washroom east & south walls
        (24, 0, 24, 22),
        (0, 22, 24, 22),
        # Nursing room east & south walls
        (14, 22, 14, 34),
        (0, 34, 18, 34),
        # Clinical / Admin Office east wall
        (18, 34, 18, 52),
        # Storage north & east walls
        (18, 40, 26, 40),
        (26, 40, 26, 52),
        # Kitchenette west & south walls
        (28, 0, 28, 18),
        (28, 18, 46, 18),
        # Collaboration Hub north, west, south, east walls
        (20, 22, 46, 22),
        (20, 22, 20, 40),
        (26, 40, 46, 40),
        (46, 22, 46, 52),
        # Conference room west & south walls
        (46, 0, 46, 22),
        (46, 26, 68, 26),
        # Intake room west & south walls
        (54, 26, 54, 35),
        (54, 35, 68, 35),
    ]
    for x1, y1, x2, y2 in interior_walls:
        out.append(f'  <line x1="{fx(x1):.1f}" y1="{fy(y1):.1f}" x2="{fx(x2):.1f}" y2="{fy(y2):.1f}" stroke="#334155" stroke-width="3.2" stroke-linecap="square"/>')

    # ── EXTERIOR WALLS ──────────────────────────────────────────────────────
    out.append(f'  <!-- Exterior Building Envelope (68\' × 52\') -->')
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="none" stroke="#0F172A" stroke-width="5.2" stroke-linejoin="miter"/>')

    # ── DOOR OPENINGS & SWINGS ──────────────────────────────────────────────
    out.append('\n  <!-- Doors & Openings -->')
    # Washroom main door (into privacy vestibule, opens inward north)
    out.append(wall_opening(24, 7.6, 24, 10.6, "#E0F2FE"))
    out.append(door_swing(24, 7.6, 3.0, 180, 90))
    # Nursing room door (swings inward against south wall for privacy)
    out.append(wall_opening(14, 29.6, 14, 32.6, "#DCFCE7"))
    out.append(door_swing(14, 32.6, 3.0, 180, 270))
    # Clinical / Admin Office door (off lower connector, swings inward north)
    out.append(wall_opening(18, 35.6, 18, 38.6, "#FEF9C3"))
    out.append(door_swing(18, 35.6, 3.0, 180, 90))
    # Storage door (north wall, swings inward)
    out.append(wall_opening(20.6, 40, 23.4, 40, "#F1F5F9"))
    out.append(door_swing(20.6, 40, 2.8, 90, 0))
    # Kitchenette wide cased opening from E-W corridor
    out.append(wall_opening(31.5, 18, 36.5, 18, "#FFF7ED"))
    # Collab Hub wide cased opening from E-W corridor
    out.append(wall_opening(31.0, 22, 37.0, 22, "#FFEDD5"))
    # Collab Hub cased opening from west hall
    out.append(wall_opening(20, 23.2, 20, 26.8, "#FFEDD5"))
    # Collab Hub passage into Reception Lobby
    out.append(wall_opening(46, 35.8, 46, 39.8, "#F0FDF4"))
    # Resource Library wide cased opening from Collab Hub
    out.append(wall_opening(33.5, 40, 38.5, 40, "#FEF3C7"))
    # Conference Room door from vestibule (swings inward against west wall)
    out.append(wall_opening(47.8, 26, 51.0, 26, "#EEF2FF"))
    out.append(door_swing(47.8, 26, 3.2, 270, 0))
    # Intake / Huddle Room door from vestibule (swings south to keep label clear)
    out.append(wall_opening(54, 30.8, 54, 33.8, "#E0E7FF"))
    out.append(door_swing(54, 33.8, 3.0, 0, 270))
    # Conference Room sliding glass doors to Balcony
    out.append(f'  <line x1="{fx(68):.1f}" y1="{fy(8.5):.1f}" x2="{fx(68):.1f}" y2="{fy(17.5):.1f}" stroke="#BAE6FD" stroke-width="6.4"/>')
    out.append(f'  <line x1="{fx(67.9):.1f}" y1="{fy(8.5):.1f}" x2="{fx(67.9):.1f}" y2="{fy(13.2):.1f}" stroke="#0284C7" stroke-width="2.2"/>')
    out.append(f'  <line x1="{fx(68.15):.1f}" y1="{fy(12.8):.1f}" x2="{fx(68.15):.1f}" y2="{fy(17.5):.1f}" stroke="#0284C7" stroke-width="2.2"/>')
    # Main Accessible Double-Door Entrance (6 ft wide at south wall)
    out.append(wall_opening(54.0, 52, 60.0, 52, "#F0FDF4"))
    out.append(door_swing(54.0, 52, 3.0, 270, 0))
    out.append(door_swing(60.0, 52, 3.0, 270, 180))

    # ── EXTERIOR WINDOWS ────────────────────────────────────────────────────
    out.append('\n  <!-- Exterior Windows -->')
    out.append(window_seg(0, 24.5, 0, 31.5))    # Nursing room west daylight window
    out.append(window_seg(5.5, 52, 13.5, 52))   # Clinical/Admin south window
    out.append(window_seg(30.5, 52, 41.5, 52))  # Resource Library south window
    out.append(window_seg(32.0, 0, 42.0, 0))    # Kitchenette north window
    out.append(window_seg(68, 28.5, 68, 32.5))  # Intake room east window

    # ── DIMENSION CHAINS ────────────────────────────────────────────────────
    out.append('\n  <!-- Architectural Dimension Chains -->')
    # Top chain
    out.append(dim_h(0, 24, 80, "24'", 102))
    out.append(dim_h(24, 28, 80, "4'", 102))
    out.append(dim_h(28, 46, 80, "18'", 102))
    out.append(dim_h(46, 68, 80, "22'", 102))
    out.append(dim_h(0, 68, 60, "68' - 0\" TOTAL", 82))
    # Bottom chain
    out.append(dim_h(0, 18, 974, "18'", 938))
    out.append(dim_h(18, 26, 974, "8'", 938))
    out.append(dim_h(26, 46, 974, "20'", 938))
    out.append(dim_h(46, 68, 974, "22'", 938))
    # Left chain
    out.append(dim_v(0, 22, 68, "22'", 90))
    out.append(dim_v(22, 34, 68, "12'", 90))
    out.append(dim_v(34, 52, 68, "18'", 90))
    out.append(dim_v(0, 52, 44, "52' - 0\"", 70))
    # Right chain (clears balcony at x=1244)
    out.append(dim_v(0, 26, 1264, "26'", 1246))
    out.append(dim_v(26, 35, 1264, "9'", 1182))
    out.append(dim_v(35, 52, 1264, "17'", 1182))

    # ── RIGHT SIDEBAR: NORTH ARROW, SCALE BAR, SYMBOLS & NOTES ─────────────
    sb_x = 1292
    sb_w = 166
    out.append(f'''
  <!-- Right Architectural Sidebar -->
  <rect x="{sb_x}" y="104" width="{sb_w}" height="832" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- North Arrow -->
  <g transform="translate({sb_x + sb_w/2}, 152)">
    <circle cx="0" cy="0" r="24" fill="#F8FAFC" stroke="#334155" stroke-width="1.4"/>
    <polygon points="0,-20 -7,8 0,3 7,8" fill="#0F172A"/>
    <text x="0" y="-29" text-anchor="middle" font-size="10" font-weight="800" fill="#0F172A">N</text>
  </g>
  <line x1="{sb_x + 12}" y1="196" x2="{sb_x + sb_w - 12}" y2="196" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Graphic Scale Bar (exact 16 px = 1 ft: 0, 2', 4', 8' = 128 px) -->
  <text x="{sb_x + sb_w/2}" y="216" text-anchor="middle" font-size="9" font-weight="700" fill="#0F172A">GRAPHIC SCALE</text>
  <text x="{sb_x + sb_w/2}" y="228" text-anchor="middle" font-size="8" fill="#475569">16 px = 1 ft (1/8" = 1'-0")</text>
  <g transform="translate({sb_x + 19}, 240)">
    <rect x="0" y="0" width="32" height="7" fill="#0F172A"/>
    <rect x="32" y="0" width="32" height="7" fill="#FFFFFF" stroke="#0F172A" stroke-width="1"/>
    <rect x="64" y="0" width="64" height="7" fill="#0F172A"/>
    <text x="0" y="18" font-size="7.5" fill="#334155" text-anchor="middle">0</text>
    <text x="32" y="18" font-size="7.5" fill="#334155" text-anchor="middle">2'</text>
    <text x="64" y="18" font-size="7.5" fill="#334155" text-anchor="middle">4'</text>
    <text x="128" y="18" font-size="7.5" fill="#334155" text-anchor="end">8'</text>
  </g>
  <text x="{sb_x + sb_w/2}" y="274" text-anchor="middle" font-size="7.2" fill="#64748B">(See ruler grid: 1 sq = 4' × 4')</text>
  <line x1="{sb_x + 12}" y1="286" x2="{sb_x + sb_w - 12}" y2="286" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Symbol Legend -->
  <text x="{sb_x + 12}" y="306" font-size="9" font-weight="700" fill="#0F172A">SYMBOLS</text>
  <line x1="{sb_x + 12}" y1="322" x2="{sb_x + 42}" y2="322" stroke="#0F172A" stroke-width="4.5"/>
  <text x="{sb_x + 50}" y="325" font-size="8" fill="#334155">Exterior Wall</text>
  <line x1="{sb_x + 12}" y1="340" x2="{sb_x + 42}" y2="340" stroke="#334155" stroke-width="2.6"/>
  <text x="{sb_x + 50}" y="343" font-size="8" fill="#334155">Interior Partition</text>
  <line x1="{sb_x + 12}" y1="358" x2="{sb_x + 42}" y2="358" stroke="#0284C7" stroke-width="2.2"/>
  <text x="{sb_x + 50}" y="361" font-size="8" fill="#334155">Window / Glazing</text>
  <line x1="{sb_x + 12}" y1="376" x2="{sb_x + 42}" y2="376" stroke="#0284C7" stroke-width="2.6" stroke-linecap="round"/>
  <text x="{sb_x + 50}" y="379" font-size="8" fill="#334155">Grab Bar</text>
  <rect x="{sb_x + 12}" y="390" width="30" height="10" fill="url(#nonslip)" stroke="#0284C7" stroke-width="0.9"/>
  <text x="{sb_x + 50}" y="398" font-size="8" fill="#334155">Non-Slip Mat</text>
  <circle cx="{sb_x + 27}" cy="418" r="7" fill="none" stroke="#0284C7" stroke-width="1.1" stroke-dasharray="3,2"/>
  <text x="{sb_x + 50}" y="421" font-size="8" fill="#334155">5' AODA Turn</text>
  <line x1="{sb_x + 12}" y1="440" x2="{sb_x + sb_w - 12}" y2="440" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Area Summary Table -->
  <text x="{sb_x + 12}" y="460" font-size="9" font-weight="700" fill="#0F172A">AREA SUMMARY</text>
  <text x="{sb_x + 12}" y="479" font-size="7.6" fill="#334155">Washroom &amp; Showers</text><text x="{sb_x + sb_w - 10}" y="479" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">528</text>
  <text x="{sb_x + 12}" y="495" font-size="7.6" fill="#334155">Nursing &amp; Family</text><text x="{sb_x + sb_w - 10}" y="495" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">168</text>
  <text x="{sb_x + 12}" y="511" font-size="7.6" fill="#334155">Clinical / Admin Office</text><text x="{sb_x + sb_w - 10}" y="511" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">324</text>
  <text x="{sb_x + 12}" y="527" font-size="7.6" fill="#334155">Storage &amp; Filing</text><text x="{sb_x + sb_w - 10}" y="527" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">96</text>
  <text x="{sb_x + 12}" y="543" font-size="7.6" fill="#334155">Kitchenette &amp; Dining</text><text x="{sb_x + sb_w - 10}" y="543" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">324</text>
  <text x="{sb_x + 12}" y="559" font-size="7.6" fill="#334155">Make Space Hub</text><text x="{sb_x + sb_w - 10}" y="559" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">468</text>
  <text x="{sb_x + 12}" y="575" font-size="7.6" fill="#334155">Resource Library</text><text x="{sb_x + sb_w - 10}" y="575" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">240</text>
  <text x="{sb_x + 12}" y="591" font-size="7.6" fill="#334155">Conference Room</text><text x="{sb_x + sb_w - 10}" y="591" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">572</text>
  <text x="{sb_x + 12}" y="607" font-size="7.6" fill="#334155">Intake / Huddle</text><text x="{sb_x + sb_w - 10}" y="607" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">126</text>
  <text x="{sb_x + 12}" y="623" font-size="7.6" fill="#334155">Reception &amp; Vestibule</text><text x="{sb_x + sb_w - 10}" y="623" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">446</text>
  <text x="{sb_x + 12}" y="639" font-size="7.6" fill="#334155">Accessible Corridors</text><text x="{sb_x + sb_w - 10}" y="639" text-anchor="end" font-size="7.6" font-weight="600" fill="#0F172A">244</text>
  <line x1="{sb_x + 12}" y1="648" x2="{sb_x + sb_w - 12}" y2="648" stroke="#334155" stroke-width="1"/>
  <text x="{sb_x + 12}" y="663" font-size="8" font-weight="800" fill="#0F172A">GROSS INTERIOR</text><text x="{sb_x + sb_w - 10}" y="663" text-anchor="end" font-size="8" font-weight="800" fill="#0F172A">3,536 ft²</text>
  <text x="{sb_x + 12}" y="679" font-size="7.6" fill="#78350F">Exterior Balcony</text><text x="{sb_x + sb_w - 10}" y="679" text-anchor="end" font-size="7.6" font-weight="600" fill="#78350F">+72 ft²</text>
  <line x1="{sb_x + 12}" y1="694" x2="{sb_x + sb_w - 12}" y2="694" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Design Highlights -->
  <text x="{sb_x + 12}" y="714" font-size="9" font-weight="700" fill="#0F172A">KEY DIGNITY NOTES</text>
  <text x="{sb_x + 12}" y="732" font-size="7.5" fill="#334155">• Gender-neutral, 3 stalls</text>
  <text x="{sb_x + 12}" y="746" font-size="7.5" fill="#334155">  (no urinals), privacy baffle</text>
  <text x="{sb_x + 12}" y="762" font-size="7.5" fill="#334155">• 2 spaced showers, grab</text>
  <text x="{sb_x + 12}" y="776" font-size="7.5" fill="#334155">  bars &amp; non-slip entry zones</text>
  <text x="{sb_x + 12}" y="792" font-size="7.5" fill="#334155">• Bins beside sinks (wet hands)</text>
  <text x="{sb_x + 12}" y="808" font-size="7.5" fill="#334155">• Wall-mounted bench</text>
  <text x="{sb_x + 12}" y="824" font-size="7.5" fill="#334155">• Diaper changing station</text>
  <text x="{sb_x + 12}" y="840" font-size="7.5" fill="#334155">• Private Nursing Room</text>
  <text x="{sb_x + 12}" y="854" font-size="7.5" fill="#334155">  (2 chairs + daylight window)</text>
  <text x="{sb_x + 12}" y="870" font-size="7.5" fill="#334155">• Open Make Space pods</text>
  <text x="{sb_x + 12}" y="884" font-size="7.5" fill="#334155">  (no back-to-back cubicles)</text>
  <text x="{sb_x + 12}" y="900" font-size="7.5" fill="#334155">• Biophilic indoor plants</text>
  <text x="{sb_x + 12}" y="916" font-size="7.5" fill="#334155">• Dec 1 Conference Room</text>
''')

    # ── BOTTOM TITLE BLOCK & HORIZONTAL ZONE LEGEND ─────────────────────────
    out.append(f'''
  <!-- Bottom Title Block & Zone Legend -->
  <rect x="44" y="998" width="1414" height="90" rx="4" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>
  <!-- Left: Zone Legend -->
  <text x="64" y="1020" font-size="9.5" font-weight="800" fill="#0F172A">ZONE LEGEND</text>
  <rect x="64" y="1032" width="16" height="12" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/><text x="86" y="1042" font-size="8.6" fill="#1E293B">Dignity &amp; Family Wing (Washroom, Showers)</text>
  <rect x="64" y="1052" width="16" height="12" fill="#DCFCE7" stroke="#16A34A" stroke-width="1"/><text x="86" y="1062" font-size="8.6" fill="#1E293B">Nursing / Breastfeeding &amp; Family Room</text>
  <rect x="330" y="1032" width="16" height="12" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1"/><text x="352" y="1042" font-size="8.6" fill="#1E293B">Operations &amp; Care (Office / Storage)</text>
  <rect x="330" y="1052" width="16" height="12" fill="#FFEDD5" stroke="#EA580C" stroke-width="1"/><text x="352" y="1062" font-size="8.6" fill="#1E293B">Community &amp; Collaboration (Make Space)</text>
  <rect x="596" y="1032" width="16" height="12" fill="#EEF2FF" stroke="#4F46E5" stroke-width="1"/><text x="618" y="1042" font-size="8.6" fill="#1E293B">Meeting &amp; Strategy (Conference / Intake)</text>
  <rect x="596" y="1052" width="16" height="12" fill="#F0FDF4" stroke="#15803D" stroke-width="1"/><text x="618" y="1062" font-size="8.6" fill="#1E293B">Welcome &amp; Reception Lobby</text>

  <!-- Vertical divider -->
  <line x1="876" y1="998" x2="876" y2="1088" stroke="#334155" stroke-width="1.2"/>

  <!-- Right: Architectural Title Block -->
  <text x="896" y="1021" font-size="11.5" font-weight="800" fill="#0F172A">SHANGRILA-VHP HEAD OFFICE — FLOOR PLAN v1.0</text>
  <text x="896" y="1039" font-size="8.8" fill="#334155">Source Lineage: Issue #9 (SmartDraw, Nov 2024)  •  LibreOffice Draw (Dec 2024)  •  Issue #103</text>
  <text x="896" y="1055" font-size="8.4" fill="#475569">License: CC BY 4.0 (Shangrila-VHP)  •  Generated programmatically (open-source SVG, Git-friendly)</text>
  <text x="896" y="1073" font-size="7.8" font-weight="700" fill="#B91C1C">DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect &amp; engineer prior to construction or permitting.</text>
</svg>
''')
    return "\n".join(out)


def main() -> None:
    import xml.etree.ElementTree as ET
    out_path = Path(__file__).resolve().parent / "vhp-head-office-v1.svg"
    svg = build_svg()
    ET.fromstring(svg)  # Validate well-formed XML
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({len(svg.encode('utf-8')):,} bytes) — XML valid")


if __name__ == "__main__":
    main()
