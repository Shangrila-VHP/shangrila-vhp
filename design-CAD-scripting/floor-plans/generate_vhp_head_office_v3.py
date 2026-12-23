#!/usr/bin/env python3
"""Generate the to-scale (14 px = 1 ft) Shangrila-VHP Head Office Floor Plan v3.0 SVG.

Usage:
    python design-CAD-scripting/floor-plans/generate_vhp_head_office_v3.py

Outputs:
    design-CAD-scripting/floor-plans/vhp-head-office-v3.svg

Key v3.0 upgrades (Issue #103):
    - Expanded 86' x 62' envelope (5,332 sq ft interior + 64 sq ft balcony)
    - Crunched Conference & Presentation Room to 24' x 21' (504 sq ft)
    - Added Core Staff Operations Suite (7 dedicated workstations, 378 sq ft)
    - Expanded Private Clinical / Admin Office to 3 dedicated staff desks (510 sq ft)
    - Total 13 core staff seats: 7 Core Ops + 3 Clinical/Admin + 2 Security + 1 Reception
      (separate from community guests using the coworking Make Space Hub!)
    - Added 10' x 5' Glass Thermal Airlock Vestibule inside the 6'-0" double entrance
      to prevent winter drafts in Reception
    - Relabeled "5' AODA Turn" -> "5' Wheelchair Clearance" (floor clearance indicator)
    - Updated Title Block Source Lineage to credit Google Antigravity (SVG render)
    - Preserved Keycard Door, 5' E-W + 45° Diagonal Care Corridor, 3 Fire Exits,
      SmartDraw Dignity Washroom Suite, and Dec 1 Conference Room layout
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

SCALE = 14  # 14 px = 1 ft
OX = 90     # Building origin X (0 ft) in SVG coordinates
OY = 102    # Building origin Y (0 ft) in SVG coordinates
W_FT = 86
H_FT = 62
BALC_W_FT = 4

CANVAS_W = 1620
CANVAS_H = 1180


def fx(ft: float) -> float:
    return OX + ft * SCALE


def fy(ft: float) -> float:
    return OY + ft * SCALE


def fw(ft: float) -> float:
    return ft * SCALE


def shoelace_area(pts: list[tuple[float, float]]) -> float:
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def pts_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{fx(x):.1f},{fy(y):.1f}" for x, y in pts)


def plant(cx_ft: float, cy_ft: float, r_ft: float = 0.85) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = [
        '<g class="plant">',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#BBF7D0" stroke="#15803D" stroke-width="1.2"/>',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.58:.1f}" fill="#86EFAC" stroke="#16A34A" stroke-width="0.9"/>',
    ]
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        parts.append(
            f'  <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + math.cos(rad)*r*0.92:.1f}" '
            f'y2="{cy + math.sin(rad)*r*0.92:.1f}" stroke="#166534" stroke-width="0.75" opacity="0.65"/>'
        )
    parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.22:.1f}" fill="#78350F"/>')
    parts.append("</g>")
    return "\n".join(parts)


def chair(cx_ft: float, cy_ft: float, orient: str = "N", w_ft: float = 1.45, d_ft: float = 1.25, accent: str = "#CBD5E1") -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(w_ft), fw(d_ft)
    rot = {"N": 0, "E": 90, "S": 180, "W": 270}[orient]
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" '
        f'fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - d*0.28:.1f}" width="{w:.1f}" height="{d*0.28:.1f}" rx="2" '
        f'fill="{accent}" stroke="#475569" stroke-width="0.95"/>'
        f'</g>'
    )


def staff_desk_vertical(x_ft: float, y_ft: float, w_ft: float, h_ft: float, side: str, label: str, accent: str = "#93C5FD") -> str:
    """Vertical desk against west (side='W') or east (side='E') wall with monitor & chair."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    parts = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="1.3"/>'
    ]
    mid_y = y_ft + h_ft / 2
    if side == "W":
        # Monitor against west edge, chair to east facing west
        parts.append(f'<rect x="{fx(x_ft+0.35):.1f}" y="{fy(mid_y-0.75):.1f}" width="{fw(0.32):.1f}" height="{fw(1.5):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(f'<line x1="{fx(x_ft+0.75):.1f}" y1="{fy(mid_y-0.6):.1f}" x2="{fx(x_ft+0.75):.1f}" y2="{fy(mid_y+0.6):.1f}" stroke="#38BDF8" stroke-width="1.2"/>')
        parts.append(chair(x_ft + w_ft + 1.05, mid_y, "W", 1.35, 1.15, accent))
        parts.append(f'<text x="{fx(x_ft+w_ft*0.56):.1f}" y="{fy(mid_y+0.12):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#1E3A8A">{xml_esc(label)}</text>')
    else:
        # Monitor against east edge, chair to west facing east
        parts.append(f'<rect x="{fx(x_ft+w_ft-0.67):.1f}" y="{fy(mid_y-0.75):.1f}" width="{fw(0.32):.1f}" height="{fw(1.5):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(f'<line x1="{fx(x_ft+w_ft-0.75):.1f}" y1="{fy(mid_y-0.6):.1f}" x2="{fx(x_ft+w_ft-0.75):.1f}" y2="{fy(mid_y+0.6):.1f}" stroke="#38BDF8" stroke-width="1.2"/>')
        parts.append(chair(x_ft - 1.05, mid_y, "E", 1.35, 1.15, accent))
        parts.append(f'<text x="{fx(x_ft+w_ft*0.44):.1f}" y="{fy(mid_y+0.12):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#1E3A8A">{xml_esc(label)}</text>')
    return "\n".join(parts)


def staff_desk_horizontal(x_ft: float, y_ft: float, w_ft: float, h_ft: float, face: str, label: str, accent: str = "#FDE047") -> str:
    """Horizontal desk with monitor & chair facing N or S."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    mid_x = x_ft + w_ft / 2
    parts = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#FFFFFF" stroke="#854D0E" stroke-width="1.3"/>'
    ]
    if face == "N":
        parts.append(f'<rect x="{fx(mid_x-0.75):.1f}" y="{fy(y_ft+0.35):.1f}" width="{fw(1.5):.1f}" height="{fw(0.32):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(mid_x, y_ft + h_ft + 1.0, "N", 1.35, 1.15, accent))
    else:
        parts.append(f'<rect x="{fx(mid_x-0.75):.1f}" y="{fy(y_ft+h_ft-0.67):.1f}" width="{fw(1.5):.1f}" height="{fw(0.32):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(mid_x, y_ft - 1.0, "S", 1.35, 1.15, accent))
    parts.append(f'<text x="{fx(mid_x):.1f}" y="{fy(y_ft + h_ft*0.58):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#854D0E">{xml_esc(label)}</text>')
    return "\n".join(parts)


def armchair(cx_ft: float, cy_ft: float, orient: str = "W", fill: str = "#DCFCE7", stroke: str = "#166534", back: str = "#86EFAC") -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(2.6), fw(2.4)
    rot = {"N": 0, "E": 90, "S": 180, "W": 270}[orient]
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="5" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.35"/>'
        f'<rect x="{-w/2 + 4:.1f}" y="{-d/2 + 3:.1f}" width="{w - 8:.1f}" height="{d - 9:.1f}" rx="3" '
        f'fill="#FFFFFF" fill-opacity="0.7" stroke="{stroke}" stroke-width="0.9"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - 6:.1f}" width="{w:.1f}" height="6" rx="2" '
        f'fill="{back}" stroke="{stroke}" stroke-width="1"/>'
        f'</g>'
    )


def sofa(x_ft: float, y_ft: float, w_ft: float, h_ft: float, back_side: str = "E", fill: str = "#DCFCE7", stroke: str = "#166534", back: str = "#86EFAC") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    bt = 8.5
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.35"/>']
    if back_side == "E":
        parts.append(f'<rect x="{x+w-bt:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="1"/>')
    elif back_side == "W":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="1"/>')
    elif back_side == "N":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="1"/>')
    elif back_side == "S":
        parts.append(f'<rect x="{x:.1f}" y="{y+h-bt:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="1"/>')
    return "\n".join(parts)


def round_table_with_chairs(cx_ft: float, cy_ft: float, r_ft: float = 2.0, n_chairs: int = 4, offset_deg: float = 45) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = ["<g>"]
    for i in range(n_chairs):
        ang = offset_deg + i * (360 / n_chairs)
        rad = math.radians(ang)
        ch_dist = r_ft + 0.95
        chx = cx_ft + math.cos(rad) * ch_dist
        chy = cy_ft + math.sin(rad) * ch_dist
        rot = ang - 90
        w, d = fw(1.38), fw(1.1)
        parts.append(
            f'<g transform="translate({fx(chx):.1f},{fy(chy):.1f}) rotate({rot:.1f})">'
            f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" '
            f'fill="#FFFFFF" stroke="#475569" stroke-width="1.05"/>'
            f'<rect x="{-w/2:.1f}" y="{d/2 - 3.5:.1f}" width="{w:.1f}" height="3.5" rx="1.5" fill="#CBD5E1" stroke="#475569" stroke-width="0.9"/>'
            f'</g>'
        )
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.22:.1f}" fill="none" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2,2"/>')
    parts.append("</g>")
    return "\n".join(parts)


def door_swing(hx_ft: float, hy_ft: float, width_ft: float, start_deg: float, end_deg: float, stroke: str = "#1E293B", arc_color: str = "#64748B") -> str:
    hx, hy, r = fx(hx_ft), fy(hy_ft), fw(width_ft)
    sr, er = math.radians(start_deg), math.radians(end_deg)
    x1, y1 = hx + r * math.cos(sr), hy + r * math.sin(sr)
    x2, y2 = hx + r * math.cos(er), hy + r * math.sin(er)
    diff = (end_deg - start_deg) % 360
    sweep = 1 if diff <= 180 else 0
    return (
        '<g class="door">'
        f'  <path d="M {x1:.1f} {y1:.1f} A {r:.1f} {r:.1f} 0 0 {sweep} {x2:.1f} {y2:.1f}" '
        f'fill="none" stroke="{arc_color}" stroke-width="1.05" stroke-dasharray="4,3"/>'
        f'  <line x1="{hx:.1f}" y1="{hy:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{stroke}" stroke-width="2.5" stroke-linecap="round"/>'
        '</g>'
    )


def wall_opening(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float, color: str = "#FFFFFF") -> str:
    return (
        f'<line x1="{fx(x1_ft):.1f}" y1="{fy(y1_ft):.1f}" x2="{fx(x2_ft):.1f}" y2="{fy(y2_ft):.1f}" '
        f'stroke="{color}" stroke-width="7.2" stroke-linecap="butt"/>'
    )


def window_seg(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float, color: str = "#0284C7", bg: str = "#E0F2FE") -> str:
    x1, y1, x2, y2 = fx(x1_ft), fy(y1_ft), fx(x2_ft), fy(y2_ft)
    return (
        '<g class="window">'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{bg}" stroke-width="6.2" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="2.0" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#FFFFFF" stroke-width="0.85" stroke-dasharray="6,4" opacity="0.8"/>'
        '</g>'
    )


def fire_exit_badge(cx_svg: float, cy_svg: float, arrow: str = "N", text: str = "FIRE EXIT") -> str:
    arrow_char = {"N": "▲", "W": "◀", "E": "▶", "S": "▼"}[arrow]
    lbl = f"{arrow_char} {text}"
    bw = max(46, len(lbl) * 5.2 + 9)
    return (
        '<g class="fire-exit">'
        f'  <rect x="{cx_svg - bw/2:.1f}" y="{cy_svg - 7.5:.1f}" width="{bw:.1f}" height="14" rx="3" '
        'fill="#DC2626" stroke="#7F1D1D" stroke-width="1"/>'
        f'  <text x="{cx_svg:.1f}" y="{cy_svg + 2.2:.1f}" text-anchor="middle" font-size="6.9" font-weight="800" fill="#FFFFFF" letter-spacing="0.2">{xml_esc(lbl)}</text>'
        '</g>'
    )


def wheelchair_clearance(cx_ft: float, cy_ft: float) -> str:
    """Invisible floor-clearance annotation (5'-0" / 1500 mm wheelchair turning space)."""
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(2.5)
    return (
        '<g opacity="0.72">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#0284C7" stroke-width="1.05" stroke-dasharray="5,4"/>'
        f'  <text x="{cx:.1f}" y="{cy - 4:.1f}" text-anchor="middle" font-size="6.2" fill="#0369A1" font-weight="700">5\' Wheelchair</text>'
        f'  <text x="{cx:.1f}" y="{cy + 4.5:.1f}" text-anchor="middle" font-size="6.0" fill="#0369A1" font-weight="600">Clearance</text>'
        f'  <text x="{cx:.1f}" y="{cy + 12.2:.1f}" text-anchor="middle" font-size="5.2" fill="#475569">(open floor)</text>'
        '</g>'
    )


def room_label(cx_ft: float, cy_ft: float, lines: list[str], sub: str = "", badge: str = "", bg: str = "", badge_color: str = "#0369A1", font_size: float = 9.6) -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    total_lines = len(lines) + (1 if sub else 0) + (1 if badge else 0)
    line_h = font_size + 2.1
    start_y = cy - ((total_lines - 1) * line_h) / 2
    parts = ['<g class="room-label">']
    if bg:
        max_len = max([len(l) for l in lines] + [len(sub) * 0.85, len(badge) * 0.82])
        box_w = max_len * (font_size * 0.58) + 12
        box_h = total_lines * line_h + 7
        parts.append(
            f'  <rect x="{cx - box_w/2:.1f}" y="{start_y - font_size:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="4" '
            f'fill="{bg}" fill-opacity="0.90" stroke="none"/>'
        )
    cur_y = start_y
    for l in lines:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="{font_size:.1f}" font-weight="700" fill="#0F172A">{xml_esc(l)}</text>'
        )
        cur_y += line_h
    if sub:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="8.0" font-weight="500" fill="#475569">{xml_esc(sub)}</text>'
        )
        cur_y += line_h
    if badge:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="7.2" font-weight="700" fill="{badge_color}">{xml_esc(badge)}</text>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def dim_h(x1_ft: float, x2_ft: float, y_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    x1, x2 = fx(x1_ft), fx(x2_ft)
    mid = (x1 + x2) / 2
    box_w = max(30, len(label) * 6.0 + 11)
    parts = ['<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x1:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{y_svg:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg-4:.1f}" x2="{x1:.1f}" y2="{y_svg+4:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg-4:.1f}" x2="{x2:.1f}" y2="{y_svg+4:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <rect x="{mid - box_w/2:.1f}" y="{y_svg-7.2:.1f}" width="{box_w:.1f}" height="13.5" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{mid:.1f}" y="{y_svg+3:.1f}" text-anchor="middle" font-size="8.9" font-weight="600" fill="#1E293B">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def dim_v(y1_ft: float, y2_ft: float, x_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    y1, y2 = fy(y1_ft), fy(y2_ft)
    mid = (y1 + y2) / 2
    box_h = max(28, len(label) * 5.9 + 11)
    parts = ['<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{tick_to_svg:.1f}" y2="{y1:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y2:.1f}" x2="{tick_to_svg:.1f}" y2="{y2:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{x_svg:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x_svg-4:.1f}" y1="{y1:.1f}" x2="{x_svg+4:.1f}" y2="{y1:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <line x1="{x_svg-4:.1f}" y1="{y2:.1f}" x2="{x_svg+4:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1.2"/>')
    parts.append(f'  <rect x="{x_svg-10.5:.1f}" y="{mid - box_h/2:.1f}" width="21" height="{box_h:.1f}" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{x_svg:.1f}" y="{mid+3:.1f}" text-anchor="middle" font-size="8.9" font-weight="600" fill="#1E293B" transform="rotate(-90,{x_svg:.1f},{mid:.1f})">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def build_svg() -> str:
    # Exact disjoint polygons summing to 86' x 62' = 5,332 sq ft
    zone_polys: dict[str, tuple[list[tuple[float, float]], str]] = {
        "Washroom": ([(0, 0), (24, 0), (24, 21), (0, 21)], "#E0F2FE"),
        "CorrNS": ([(24, 0), (28, 0), (28, 21), (24, 21)], "#FFFFFF"),
        "Kitchenette": ([(28, 0), (44, 0), (44, 21), (28, 21)], "#FFF7ED"),
        "CoreStaffOps": ([(44, 0), (62, 0), (62, 21), (44, 21)], "#DBEAFE"),
        "Conference": ([(62, 0), (86, 0), (86, 21), (62, 21)], "#EEF2FF"),
        "Nursing": ([(0, 21), (16, 21), (16, 35), (0, 35)], "#DCFCE7"),
        "CorrUpperEW": ([(16, 21), (58, 21), (58, 25), (16, 25)], "#FFFFFF"),
        "CorrWestN": ([(16, 25), (20, 25), (20, 35), (16, 35)], "#FFFFFF"),
        "MakeSpace": ([(20, 25), (58, 25), (58, 41), (26, 41), (20, 35)], "#FFEDD5"),
        "CorrWestEgress": ([(0, 35), (18, 35), (18, 40), (0, 40)], "#FFFFFF"),
        "CorrDiagMain": ([(18, 35), (20, 35), (26, 41), (66, 41), (66, 46), (24, 46), (18, 40)], "#FFFFFF"),
        "Clinical": ([(0, 40), (18, 40), (24, 46), (24, 62), (0, 62)], "#FEF9C3"),
        "Storage": ([(24, 46), (34, 46), (34, 62), (24, 62)], "#F1F5F9"),
        "Library": ([(34, 46), (56, 46), (56, 62), (34, 62)], "#FEF3C7"),
        "Security": ([(56, 46), (66, 46), (66, 62), (56, 62)], "#FEE2E2"),
        "VestibuleNE": ([(58, 21), (66, 21), (66, 41), (58, 41)], "#FFFFFF"),
        "Intake": ([(66, 21), (86, 21), (86, 31), (66, 31)], "#E0E7FF"),
        "Reception": ([(66, 31), (86, 31), (86, 62), (66, 62)], "#F0FDF4"),
    }

    areas = {k: shoelace_area(v[0]) for k, v in zone_polys.items()}
    total_area = sum(areas.values())
    assert abs(total_area - W_FT * H_FT) < 1e-6, f"Area mismatch: {total_area} != {W_FT * H_FT}"
    corridor_keys = ["CorrNS", "CorrUpperEW", "CorrWestN", "CorrWestEgress", "CorrDiagMain", "VestibuleNE"]
    corridor_total = sum(areas[k] for k in corridor_keys)
    room_total = total_area - corridor_total
    assert int(corridor_total) == 794, f"Expected 794 corridor sq ft, got {corridor_total}"
    assert int(room_total) == 4538, f"Expected 4538 room sq ft, got {room_total}"

    out: list[str] = []
    out.append(f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="{CANVAS_W}" height="{CANVAS_H}" font-family="'Segoe UI', 'Helvetica Neue', Arial, sans-serif">
  <defs>
    <pattern id="grid1ft" width="{SCALE}" height="{SCALE}" patternUnits="userSpaceOnUse">
      <path d="M {SCALE} 0 L 0 0 0 {SCALE}" fill="none" stroke="#CBD5E1" stroke-width="0.45" opacity="0.55"/>
    </pattern>
    <pattern id="grid4ft" width="{SCALE*4}" height="{SCALE*4}" patternUnits="userSpaceOnUse">
      <rect width="{SCALE*4}" height="{SCALE*4}" fill="url(#grid1ft)"/>
      <path d="M {SCALE*4} 0 L 0 0 0 {SCALE*4}" fill="none" stroke="#94A3B8" stroke-width="0.65" opacity="0.55"/>
    </pattern>
    <pattern id="nonslip" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="6" stroke="#0284C7" stroke-width="1.3" opacity="0.5"/>
    </pattern>
    <pattern id="decking" width="8" height="14" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="14" stroke="#92400E" stroke-width="0.8" opacity="0.3"/>
    </pattern>
  </defs>

  <!-- Drafting Sheet Background & Border -->
  <rect x="0" y="0" width="{CANVAS_W}" height="{CANVAS_H}" fill="#F8FAFC"/>
  <rect x="14" y="14" width="{CANVAS_W - 28}" height="{CANVAS_H - 28}" fill="none" stroke="#334155" stroke-width="1.6"/>
  <rect x="18" y="18" width="{CANVAS_W - 36}" height="{CANVAS_H - 36}" fill="none" stroke="#94A3B8" stroke-width="0.6"/>

  <!-- Top Header Strip -->
  <text x="{OX}" y="40" font-size="15.5" font-weight="800" fill="#0F172A" letter-spacing="0.4">SHANGRILA-VHP HEAD OFFICE — CONCEPTUAL FLOOR PLAN (v3.0)</text>
  <text x="{OX + 605}" y="40" font-size="10.0" fill="#475569">86' × 62' (5,332 ft² Interior + 64 ft² Balcony)  •  13 Core Staff Seats  •  Thermal Airlock  •  3 Fire Exits  •  Issue #103</text>
''')

    # ── ROOM ZONE FILLS ─────────────────────────────────────────────────────
    out.append("  <!-- Room & Corridor Zone Fills (Exact Disjoint Polygons) -->")
    for zid, (poly, fill) in zone_polys.items():
        out.append(f'  <polygon id="zone-{zid}" points="{pts_str(poly)}" fill="{fill}"/>')

    # Exterior Balcony (4' x 16' = 64 sq ft east of Conference Room)
    out.append(f'''
  <!-- Exterior Balcony (4' x 16' = 64 sq ft) -->
  <rect x="{fx(86):.1f}" y="{fy(3):.1f}" width="{fw(BALC_W_FT):.1f}" height="{fw(16):.1f}" fill="#FEF3C7" stroke="#78350F" stroke-width="2.1"/>
  <rect x="{fx(86):.1f}" y="{fy(3):.1f}" width="{fw(BALC_W_FT):.1f}" height="{fw(16):.1f}" fill="url(#decking)"/>
  <line x1="{fx(89.85):.1f}" y1="{fy(3):.1f}" x2="{fx(89.85):.1f}" y2="{fy(19):.1f}" stroke="#78350F" stroke-width="1.2" stroke-dasharray="4,2"/>
  <text x="{fx(88):.1f}" y="{fy(11):.1f}" text-anchor="middle" font-size="8.0" font-weight="700" fill="#78350F" transform="rotate(-90,{fx(88):.1f},{fy(11):.1f})">BALCONY • 4' × 16' (64 ft²)</text>
''')

    # Subtle 4 ft / 1 ft drafting grid across entire footprint
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')

    # Wayfinding centerline along Secured East-West -> Diagonal Care Corridor
    out.append(f'''
  <!-- Secured Care Corridor Wayfinding Path (bypasses Make Space Hub!) -->
  <polyline points="{fx(65.5):.1f},{fy(43.5):.1f} {fx(25.0):.1f},{fy(43.5):.1f} {fx(18.0):.1f},{fy(36.5):.1f} {fx(18.0):.1f},{fy(32.5):.1f}"
            fill="none" stroke="#0284C7" stroke-width="1.35" stroke-dasharray="6,5" opacity="0.58"/>
  <rect x="{fx(45.5)-98:.1f}" y="{fy(43.5)-6.5:.1f}" width="196" height="12.5" rx="2" fill="#FFFFFF"/>
  <text x="{fx(45.5):.1f}" y="{fy(43.8):.1f}" text-anchor="middle" font-size="7.1" font-weight="700" fill="#0369A1" letter-spacing="0.25">◀ SECURED 5'-0" EAST–WEST CARE CORRIDOR</text>
  <rect x="{fx(22.1)-44:.1f}" y="{fy(40.8)-5.5:.1f}" width="88" height="10.5" rx="2" fill="#FFFFFF" transform="rotate(45,{fx(22.1):.1f},{fy(40.8):.1f})"/>
  <text x="{fx(22.1):.1f}" y="{fy(41.0):.1f}" text-anchor="middle" font-size="6.3" font-weight="700" fill="#0369A1" transform="rotate(45,{fx(22.1):.1f},{fy(41.0):.1f})">5' DIAGONAL CARE HALL</text>
  <text x="{fx(26.0):.1f}" y="{fy(11.5):.1f}" text-anchor="middle" font-size="6.9" fill="#64748B" font-weight="600" transform="rotate(-90,{fx(26.0):.1f},{fy(11.5):.1f})">4' CLEAR CORRIDOR</text>
  <text x="{fx(37.0):.1f}" y="{fy(23.3):.1f}" text-anchor="middle" font-size="6.9" fill="#64748B" font-weight="600">4' UPPER EAST–WEST HALLWAY</text>
  <text x="{fx(11.5):.1f}" y="{fy(37.8):.1f}" text-anchor="middle" font-size="6.5" fill="#991B1B" font-weight="700">◀ 5' EGRESS TO WEST EXIT</text>
  <text x="{fx(62.0):.1f}" y="{fy(31.5):.1f}" text-anchor="middle" font-size="6.6" fill="#64748B" font-weight="600" transform="rotate(-90,{fx(62.0):.1f},{fy(31.5):.1f})">SECURED NE VESTIBULE</text>
''')

    # Open floor wheelchair clearance circles (NOT physical turnstiles!)
    out.append(wheelchair_clearance(12.8, 10.6))
    out.append(wheelchair_clearance(76.0, 52.2))

    # ── 1. GENDER-NEUTRAL WASHROOM & SHOWER SUITE (0..24, 0..21) ────────────
    out.append("\n  <!-- ═══ 1. GENDER-NEUTRAL WASHROOM & SHOWER SUITE (504 sq ft) ═══ -->")
    for i, sy in enumerate([1.8, 5.6, 9.4], start=1):
        out.append(f'  <rect x="{fx(0):.1f}" y="{fy(sy):.1f}" width="{fw(5.4):.1f}" height="{fw(3.8):.1f}" fill="#F0F9FF" stroke="#334155" stroke-width="1.5"/>')
        out.append(f'  <rect x="{fx(0.35):.1f}" y="{fy(sy+1.15):.1f}" width="{fw(0.75):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
        out.append(f'  <ellipse cx="{fx(1.85):.1f}" cy="{fy(sy+1.9):.1f}" rx="{fw(0.8):.1f}" ry="{fw(0.58):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
        out.append(f'  <line x1="{fx(0.5):.1f}" y1="{fy(sy+0.35):.1f}" x2="{fx(3.0):.1f}" y2="{fy(sy+0.35):.1f}" stroke="#0284C7" stroke-width="2.1" stroke-linecap="round"/>')
        out.append(wall_opening(5.4, sy + 1.5, 5.4, sy + 3.4, "#F0F9FF"))
        out.append(door_swing(5.4, sy + 1.5, 1.9, 180, 90, "#334155"))
        out.append(f'  <text x="{fx(3.6):.1f}" y="{fy(sy+0.9):.1f}" text-anchor="middle" font-size="6.4" fill="#334155" font-weight="600">Stall {i}</text>')

    out.append(f'  <rect x="{fx(7.0):.1f}" y="{fy(0.2):.1f}" width="{fw(10.0):.1f}" height="{fw(2.0):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
    for sx in [8.7, 12.0, 15.3]:
        out.append(f'  <ellipse cx="{fx(sx):.1f}" cy="{fy(1.2):.1f}" rx="{fw(0.85):.1f}" ry="{fw(0.6):.1f}" fill="#E0F2FE" stroke="#0369A1" stroke-width="1.15"/>')
        out.append(f'  <circle cx="{fx(sx):.1f}" cy="{fy(0.6):.1f}" r="2.0" fill="#334155"/>')
    out.append(f'  <text x="{fx(12.0):.1f}" y="{fy(3.1):.1f}" text-anchor="middle" font-size="6.9" fill="#0369A1" font-weight="600">3 Vanity Sinks</text>')
    for bx in [5.7, 17.3]:
        out.append(f'  <rect x="{fx(bx):.1f}" y="{fy(0.4):.1f}" width="{fw(1.0):.1f}" height="{fw(1.2):.1f}" rx="2" fill="#E2E8F0" stroke="#334155" stroke-width="1.1"/>')
        out.append(f'  <text x="{fx(bx+0.5):.1f}" y="{fy(1.15):.1f}" text-anchor="middle" font-size="5.3" fill="#1E293B" font-weight="700">BIN</text>')

    out.append(f'  <rect x="{fx(19.6):.1f}" y="{fy(0.4):.1f}" width="{fw(3.8):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.2"/>')
    out.append(f'  <rect x="{fx(19.9):.1f}" y="{fy(0.7):.1f}" width="{fw(3.2):.1f}" height="{fw(1.3):.1f}" rx="2" fill="#FFFBEB" stroke="#B45309" stroke-width="0.75"/>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.15):.1f}" text-anchor="middle" font-size="6.4" fill="#92400E" font-weight="700">Diaper Changing</text>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.85):.1f}" text-anchor="middle" font-size="6.0" fill="#92400E">Station</text>')

    for idx, shx in enumerate([0.5, 6.5], start=1):
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(14.3):.1f}" width="{fw(4.5):.1f}" height="{fw(1.5):.1f}" fill="url(#nonslip)" stroke="#0284C7" stroke-width="0.9" stroke-dasharray="3,2"/>')
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(15.8):.1f}" width="{fw(4.5):.1f}" height="{fw(4.7):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.7"/>')
        out.append(f'  <line x1="{fx(shx):.1f}" y1="{fy(15.8):.1f}" x2="{fx(shx+4.5):.1f}" y2="{fy(20.5):.1f}" stroke="#7DD3FC" stroke-width="0.85"/>')
        out.append(f'  <line x1="{fx(shx+4.5):.1f}" y1="{fy(15.8):.1f}" x2="{fx(shx):.1f}" y2="{fy(20.5):.1f}" stroke="#7DD3FC" stroke-width="0.85"/>')
        out.append(f'  <circle cx="{fx(shx+2.25):.1f}" cy="{fy(18.15):.1f}" r="4.0" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.15"/>')
        out.append(f'  <line x1="{fx(shx+0.35):.1f}" y1="{fy(16.7):.1f}" x2="{fx(shx+0.35):.1f}" y2="{fy(19.6):.1f}" stroke="#0284C7" stroke-width="2.4" stroke-linecap="round"/>')
        out.append(f'  <text x="{fx(shx+2.25):.1f}" y="{fy(16.95):.1f}" text-anchor="middle" font-size="6.7" font-weight="700" fill="#0369A1">Shower {idx}</text>')
    out.append(f'  <text x="{fx(5.75):.1f}" y="{fy(13.9):.1f}" text-anchor="middle" font-size="6.2" fill="#0369A1" font-weight="600">Non-slip entry • 1.5\' gap</text>')

    out.append(f'  <rect x="{fx(13.2):.1f}" y="{fy(19.1):.1f}" width="{fw(6.2):.1f}" height="{fw(1.45):.1f}" rx="3" fill="#E2E8F0" stroke="#334155" stroke-width="1.3"/>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(20.05):.1f}" text-anchor="middle" font-size="5.9" font-weight="700" fill="#1E293B">Accessible Bench</text>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(18.65):.1f}" text-anchor="middle" font-size="5.7" fill="#475569">(Wall-Mounted)</text>')
    out.append(plant(12.1, 19.75, 0.68))
    out.append(plant(20.7, 19.75, 0.68))

    out.append(f'  <polyline points="{fx(24):.1f},{fy(5.5):.1f} {fx(19.5):.1f},{fy(5.5):.1f} {fx(19.5):.1f},{fy(12.6):.1f}" fill="none" stroke="#334155" stroke-width="3.4" stroke-linejoin="miter"/>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(11.6):.1f}" text-anchor="middle" font-size="6.2" fill="#334155" font-weight="700">Privacy</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(12.35):.1f}" text-anchor="middle" font-size="6.2" fill="#334155" font-weight="700">Baffle</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(13.9):.1f}" text-anchor="middle" font-size="7.2" fill="#475569">↓ Entry</text>')

    out.append(room_label(12.6, 5.8, ["GENDER-NEUTRAL WASHROOM", "& SHOWER SUITE"], "24' × 21'  •  504 ft²", "NO URINALS  •  GRAB BARS", "#E0F2FE", font_size=9.0))

    # ── 2. KITCHENETTE & DINING LOUNGE (28..44, 0..21 = 336 sq ft) ──────────
    out.append("\n  <!-- ═══ 2. KITCHENETTE & DINING LOUNGE (336 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(28.2):.1f}" y="{fy(1.4):.1f}" width="{fw(2.3):.1f}" height="{fw(14.0):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.35"/>')
    out.append(f'  <rect x="{fx(28.3):.1f}" y="{fy(1.5):.1f}" width="{fw(2.1):.1f}" height="{fw(2.6):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(29.35):.1f}" y="{fy(3.0):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#1E293B">Fridge</text>')
    out.append(f'  <rect x="{fx(28.5):.1f}" y="{fy(7.0):.1f}" width="{fw(1.5):.1f}" height="{fw(1.25):.1f}" rx="2" fill="#E0F2FE" stroke="#0369A1" stroke-width="1"/>')
    out.append(f'  <rect x="{fx(28.5):.1f}" y="{fy(8.45):.1f}" width="{fw(1.5):.1f}" height="{fw(1.25):.1f}" rx="2" fill="#E0F2FE" stroke="#0369A1" stroke-width="1"/>')
    out.append(f'  <text x="{fx(29.35):.1f}" y="{fy(12.6):.1f}" text-anchor="middle" font-size="5.8" fill="#475569" transform="rotate(-90,{fx(29.35):.1f},{fy(12.6):.1f})">Soup / Coffee</text>')
    out.append(round_table_with_chairs(36.6, 5.4, 1.85, 4, 45))
    out.append(round_table_with_chairs(39.4, 12.2, 1.85, 4, 45))
    out.append(plant(42.2, 1.8, 0.8))
    out.append(plant(26.1, 22.9, 1.0))
    out.append(f'  <text x="{fx(26.1):.1f}" y="{fy(20.15):.1f}" text-anchor="middle" font-size="5.7" fill="#166534" font-weight="700">Biophilic Plant</text>')
    out.append(room_label(35.8, 17.5, ["KITCHENETTE &", "DINING LOUNGE"], "16' × 21' • 336 ft²", "", "#FFF7ED", font_size=8.6))

    # ── 3. CORE STAFF OPERATIONS SUITE (44..62, 0..21 = 378 sq ft — 7 DESKS!) ──
    out.append("\n  <!-- ═══ 3. CORE STAFF OPERATIONS SUITE (378 sq ft — 7 DEDICATED WORKSTATIONS) ═══ -->")
    for idx, dy in enumerate([2.2, 6.4, 10.6, 14.8], start=1):
        out.append(staff_desk_vertical(44.4, dy, 2.8, 3.5, "W", f"D{idx}"))
    for idx, dy in enumerate([2.8, 7.6, 12.4], start=5):
        out.append(staff_desk_vertical(58.8, dy, 2.8, 3.5, "E", f"D{idx}"))
    # Shared credenza / print counter in SE corner
    out.append(f'  <rect x="{fx(59.6):.1f}" y="{fy(17.1):.1f}" width="{fw(2.0):.1f}" height="{fw(3.3):.1f}" rx="2" fill="#E2E8F0" stroke="#1E3A8A" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(60.6):.1f}" y="{fy(18.75):.1f}" text-anchor="middle" font-size="5.4" fill="#1E3A8A" font-weight="600" transform="rotate(-90,{fx(60.6):.1f},{fy(18.75):.1f})">Print/Ref</text>')
    out.append(room_label(53.0, 10.5, ["CORE STAFF", "OPS SUITE"], "18' × 21' • 378 ft²", "7 DEDICATED DESKS (D1–D7)", "#DBEAFE", badge_color="#1E3A8A", font_size=9.1))

    # ── 4. CONFERENCE & PRESENTATION ROOM (62..86, 0..21 = 504 sq ft — CRUNCHED) ──
    out.append("\n  <!-- ═══ 4. CONFERENCE & PRESENTATION ROOM (504 sq ft — crunched from 676) ═══ -->")
    out.append(f'  <rect x="{fx(66.5):.1f}" y="{fy(0.35):.1f}" width="{fw(13.5):.1f}" height="{fw(0.65):.1f}" fill="#EAB308" stroke="#713F12" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(73.25):.1f}" y="{fy(1.8):.1f}" text-anchor="middle" font-size="7.2" font-weight="700" fill="#713F12">PROJECTOR SCREEN</text>')
    out.append(f'  <rect x="{fx(67.8):.1f}" y="{fy(2.45):.1f}" width="{fw(10.8):.1f}" height="{fw(2.0):.1f}" rx="10" fill="none" stroke="#6366F1" stroke-width="0.95" stroke-dasharray="4,3"/>')
    out.append(f'  <text x="{fx(73.2):.1f}" y="{fy(3.75):.1f}" text-anchor="middle" font-size="6.8" font-weight="600" fill="#4338CA">Presenter Zone</text>')
    # 8-seat conference table (fits cleanly in crunched 24' x 21' room)
    out.append(f'  <rect x="{fx(68.2):.1f}" y="{fy(7.1):.1f}" width="{fw(9.6):.1f}" height="{fw(7.6):.1f}" rx="4" fill="#FFFFFF" stroke="#312E81" stroke-width="1.6"/>')
    out.append(f'  <rect x="{fx(68.8):.1f}" y="{fy(7.7):.1f}" width="{fw(8.4):.1f}" height="{fw(6.4):.1f}" rx="3" fill="#EEF2FF" stroke="#818CF8" stroke-width="0.85"/>')
    for cy in [8.8, 12.6]:
        out.append(chair(67.1, cy, "E", 1.3, 1.1))
        out.append(chair(78.9, cy, "W", 1.3, 1.1))
    for cx in [71.0, 75.0]:
        out.append(chair(cx, 6.0, "S", 1.3, 1.1))
        out.append(chair(cx, 15.8, "N", 1.3, 1.1))
    out.append(f'  <text x="{fx(73.0):.1f}" y="{fy(10.5):.1f}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#1E1B4B">CONFERENCE &amp;</text>')
    out.append(f'  <text x="{fx(73.0):.1f}" y="{fy(11.6):.1f}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#1E1B4B">PRESENTATION</text>')
    out.append(f'  <text x="{fx(73.0):.1f}" y="{fy(12.75):.1f}" text-anchor="middle" font-size="7.4" fill="#4338CA">24\' × 21\' • 504 ft²</text>')
    # 3-station laptop bar facing projector
    out.append(f'  <rect x="{fx(69.2):.1f}" y="{fy(18.2):.1f}" width="{fw(13.8):.1f}" height="{fw(2.2):.1f}" fill="#C7D2FE" stroke="#312E81" stroke-width="1.3"/>')
    for lx in [71.6, 76.1, 80.6]:
        out.append(f'  <rect x="{fx(lx-0.85):.1f}" y="{fy(18.7):.1f}" width="{fw(1.7):.1f}" height="{fw(1.15):.1f}" rx="1.5" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.05"/>')
        out.append(f'  <rect x="{fx(lx-0.7):.1f}" y="{fy(18.82):.1f}" width="{fw(1.4):.1f}" height="{fw(0.65):.1f}" fill="#38BDF8" stroke="#0284C7" stroke-width="0.6"/>')
    out.append(f'  <text x="{fx(76.1):.1f}" y="{fy(17.7):.1f}" text-anchor="middle" font-size="6.6" font-weight="700" fill="#312E81">3-Station Laptop Bar (Dec 1 Layout)</text>')
    out.append(plant(63.6, 1.8, 0.78))
    out.append(f'  <text x="{fx(84.7):.1f}" y="{fy(10.5):.1f}" text-anchor="middle" font-size="6.6" fill="#4338CA" font-weight="600" transform="rotate(-90,{fx(84.7):.1f},{fy(10.5):.1f})">Sliding Glass →</text>')

    # ── 5. NURSING / BREASTFEEDING & FAMILY ROOM (0..16, 21..35 = 224 ft²) ──
    out.append("\n  <!-- ═══ 5. NURSING / BREASTFEEDING & FAMILY ROOM (224 sq ft) ═══ -->")
    out.append(armchair(3.4, 25.0, "W"))
    out.append(armchair(3.4, 29.4, "W"))
    out.append(f'  <circle cx="{fx(3.4):.1f}" cy="{fy(27.2):.1f}" r="{fw(0.7):.1f}" fill="#FFFFFF" stroke="#166534" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(3.7):.1f}" y="{fy(32.1):.1f}" text-anchor="middle" font-size="6.3" fill="#166534" font-weight="600">2 Chairs + Side Table</text>')
    out.append(f'  <rect x="{fx(9.2):.1f}" y="{fy(21.4):.1f}" width="{fw(4.8):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.25"/>')
    out.append(f'  <text x="{fx(11.6):.1f}" y="{fy(22.6):.1f}" text-anchor="middle" font-size="6.4" fill="#92400E" font-weight="700">Changing Table</text>')
    out.append(plant(1.2, 22.3, 0.68))
    out.append(room_label(10.6, 28.0, ["NURSING &", "FAMILY ROOM"], "16' × 14' • 224 ft²", "PRIVATE DIRECT ACCESS", "#DCFCE7", badge_color="#166534", font_size=9.2))

    # ── 6. MAKE SPACE COLLABORATION HUB (590 sq ft — COWORKING / VISITORS) ─
    out.append("\n  <!-- ═══ 6. MAKE SPACE COLLABORATION HUB (590 sq ft — Visiting Coworking) ═══ -->")
    out.append(f'  <rect x="{fx(22.6):.1f}" y="{fy(28.0):.1f}" width="{fw(6.6):.1f}" height="{fw(2.4):.1f}" rx="3" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
    out.append(chair(24.2, 27.1, "S", 1.3, 1.1)); out.append(chair(27.6, 27.1, "S", 1.3, 1.1))
    out.append(chair(24.2, 31.3, "N", 1.3, 1.1)); out.append(chair(27.6, 31.3, "N", 1.3, 1.1))
    out.append(f'  <text x="{fx(25.9):.1f}" y="{fy(29.5):.1f}" text-anchor="middle" font-size="6.4" fill="#334155" font-weight="600">Guest Pod A (4)</text>')

    out.append(f'  <rect x="{fx(28.6):.1f}" y="{fy(36.0):.1f}" width="{fw(6.6):.1f}" height="{fw(2.4):.1f}" rx="3" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
    out.append(chair(30.2, 35.1, "S", 1.3, 1.1)); out.append(chair(33.6, 35.1, "S", 1.3, 1.1))
    out.append(chair(30.2, 39.3, "N", 1.3, 1.1)); out.append(chair(33.6, 39.3, "N", 1.3, 1.1))
    out.append(f'  <text x="{fx(31.9):.1f}" y="{fy(37.5):.1f}" text-anchor="middle" font-size="6.4" fill="#334155" font-weight="600">Guest Pod B (4)</text>')

    out.append(f'  <rect x="{fx(33.0):.1f}" y="{fy(28.0):.1f}" width="{fw(6.6):.1f}" height="{fw(2.4):.1f}" rx="3" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
    out.append(chair(34.6, 27.1, "S", 1.3, 1.1)); out.append(chair(38.0, 27.1, "S", 1.3, 1.1))
    out.append(chair(34.6, 31.3, "N", 1.3, 1.1)); out.append(chair(38.0, 31.3, "N", 1.3, 1.1))
    out.append(f'  <text x="{fx(36.3):.1f}" y="{fy(29.5):.1f}" text-anchor="middle" font-size="6.4" fill="#334155" font-weight="600">Guest Pod C (4)</text>')

    out.append(f'  <rect x="{fx(42.2):.1f}" y="{fy(27.0):.1f}" width="{fw(0.45):.1f}" height="{fw(10.0):.1f}" rx="1" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.3" stroke-dasharray="6,2"/>')
    out.append(f'  <text x="{fx(43.3):.1f}" y="{fy(32.0):.1f}" text-anchor="middle" font-size="6.2" fill="#475569" transform="rotate(-90,{fx(43.3):.1f},{fy(32.0):.1f})">Mobile Whiteboard</text>')

    out.append(sofa(54.2, 27.6, 2.6, 7.8, "E", "#FED7AA", "#9A3412", "#FDBA74"))
    out.append(f'  <rect x="{fx(50.3):.1f}" y="{fy(29.5):.1f}" width="{fw(2.0):.1f}" height="{fw(4.0):.1f}" rx="3" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    out.append(armchair(47.0, 29.7, "E", "#FFEDD5", "#9A3412", "#FDBA74"))
    out.append(armchair(47.0, 33.1, "E", "#FFEDD5", "#9A3412", "#FDBA74"))
    out.append(plant(56.2, 26.3, 0.7))

    out.append(room_label(48.8, 38.2, ["MAKE SPACE COLLABORATION HUB"], "590 ft²  •  12 GUEST COWORKING SEATS", "OPEN-TEAM PODS • MAKE SPACE", "#FFEDD5", badge_color="#9A3412", font_size=8.8))

    # ── 7. PRIVATE CLINICAL / ADMIN OFFICE (510 sq ft — 3 STAFF DESKS!) ─────
    out.append("\n  <!-- ═══ 7. PRIVATE CLINICAL / ADMIN OFFICE (510 sq ft — 3 STAFF WORKSTATIONS) ═══ -->")
    out.append(f'  <rect x="{fx(0.35):.1f}" y="{fy(42.2):.1f}" width="{fw(1.35):.1f}" height="{fw(7.2):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(1.0):.1f}" y="{fy(45.8):.1f}" text-anchor="middle" font-size="6.1" fill="#334155" transform="rotate(-90,{fx(1.0):.1f},{fy(45.8):.1f})">Bookshelf</text>')
    # Staff 1: Lead L-desk in SW corner
    out.append(f'  <path d="M {fx(1.8):.1f} {fy(53.4):.1f} H {fx(8.8):.1f} V {fy(55.6):.1f} H {fx(4.0):.1f} V {fy(59.6):.1f} H {fx(1.8):.1f} Z" fill="#FFFFFF" stroke="#854D0E" stroke-width="1.45"/>')
    out.append(f'  <rect x="{fx(4.8):.1f}" y="{fy(53.7):.1f}" width="{fw(1.6):.1f}" height="{fw(0.32):.1f}" rx="1" fill="#0F172A"/>')
    out.append(chair(5.7, 56.9, "N", 1.35, 1.15, "#FDE047"))
    out.append(chair(5.7, 52.0, "S", 1.3, 1.1))
    out.append(f'  <text x="{fx(3.0):.1f}" y="{fy(58.0):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#854D0E">S1</text>')
    # Staff 2 & Staff 3: Dedicated full desks with monitors along east side
    out.append(staff_desk_horizontal(14.5, 49.6, 5.4, 2.5, "S", "Staff 2 Desk"))
    out.append(staff_desk_horizontal(14.5, 56.2, 5.4, 2.5, "N", "Staff 3 Desk"))
    out.append(plant(22.2, 60.0, 0.78))
    out.append(room_label(10.8, 44.5, ["PRIVATE CLINICAL /", "ADMIN OFFICE"], "510 ft²  •  SOUND-INSULATED", "3 DEDICATED STAFF SEATS (S1–S3)", "#FEF9C3", badge_color="#854D0E", font_size=9.1))

    # ── 8. STORAGE, FILING & MECHANICAL (24..34, 46..62 = 160 ft²) ──────────
    out.append("\n  <!-- ═══ 8. STORAGE, FILING & MECHANICAL (160 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(24.35):.1f}" y="{fy(49.2):.1f}" width="{fw(1.5):.1f}" height="{fw(8.2):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(25.1):.1f}" y="{fy(53.3):.1f}" text-anchor="middle" font-size="6.2" fill="#1E293B" transform="rotate(-90,{fx(25.1):.1f},{fy(53.3):.1f})">Filing</text>')
    out.append(f'  <rect x="{fx(24.5):.1f}" y="{fy(60.0):.1f}" width="{fw(8.8):.1f}" height="{fw(1.5):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(28.9):.1f}" y="{fy(61.0):.1f}" text-anchor="middle" font-size="6.1" fill="#1E293B">Supply / Mech</text>')
    out.append(f'  <rect x="{fx(32.1):.1f}" y="{fy(49.2):.1f}" width="{fw(1.5):.1f}" height="{fw(6.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(32.85):.1f}" y="{fy(52.45):.1f}" text-anchor="middle" font-size="5.8" fill="#1E293B" transform="rotate(-90,{fx(32.85):.1f},{fy(52.45):.1f})">Print / IT</text>')
    out.append(room_label(29.0, 53.5, ["STORAGE", "& FILING"], "10' × 16'", "160 ft²", "#F1F5F9", badge_color="#475569", font_size=8.6))

    # ── 9. RESOURCE LIBRARY & TRAINING NOOK (34..56, 46..62 = 352 ft²) ──────
    out.append("\n  <!-- ═══ 9. RESOURCE LIBRARY & TRAINING NOOK (352 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(34.3):.1f}" y="{fy(48.0):.1f}" width="{fw(1.3):.1f}" height="{fw(10.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(34.95):.1f}" y="{fy(53.25):.1f}" text-anchor="middle" font-size="6.0" fill="#1E293B" transform="rotate(-90,{fx(34.95):.1f},{fy(53.25):.1f})">Shelving</text>')
    out.append(f'  <rect x="{fx(54.4):.1f}" y="{fy(48.0):.1f}" width="{fw(1.3):.1f}" height="{fw(10.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(55.05):.1f}" y="{fy(53.25):.1f}" text-anchor="middle" font-size="6.0" fill="#1E293B" transform="rotate(-90,{fx(55.05):.1f},{fy(53.25):.1f})">Shelving</text>')
    for sx in [38.0, 46.6]:
        out.append(f'  <rect x="{fx(sx):.1f}" y="{fy(53.0):.1f}" width="{fw(5.2):.1f}" height="{fw(2.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.35"/>')
        out.append(chair(sx + 1.3, 52.1, "S", 1.35, 1.1)); out.append(chair(sx + 3.9, 52.1, "S", 1.35, 1.1))
        out.append(chair(sx + 1.3, 56.4, "N", 1.35, 1.1)); out.append(chair(sx + 3.9, 56.4, "N", 1.35, 1.1))
    out.append(room_label(45.0, 48.8, ["RESOURCE LIBRARY &", "TRAINING NOOK"], "22' × 16'  •  352 ft²", "", "#FEF3C7", font_size=9.0))

    # ── 10. SECURITY OFFICE (56..66, 46..62 = 160 ft² — 2 GUARDS!) ──────────
    out.append("\n  <!-- ═══ 10. SECURITY OFFICE (160 sq ft — 2 Guards, 3 Monitors, Observation Glass) ═══ -->")
    out.append(f'  <rect x="{fx(62.4):.1f}" y="{fy(48.8):.1f}" width="{fw(2.8):.1f}" height="{fw(8.8):.1f}" rx="2" fill="#FFFFFF" stroke="#991B1B" stroke-width="1.45"/>')
    for my in [50.3, 53.2, 56.1]:
        out.append(f'  <rect x="{fx(64.2):.1f}" y="{fy(my-0.9):.1f}" width="{fw(0.45):.1f}" height="{fw(1.8):.1f}" rx="1" fill="#0F172A" stroke="#DC2626" stroke-width="0.6"/>')
        out.append(f'  <line x1="{fx(64.05):.1f}" y1="{fy(my-0.75):.1f}" x2="{fx(64.05):.1f}" y2="{fy(my+0.75):.1f}" stroke="#38BDF8" stroke-width="1.3"/>')
    out.append(f'  <text x="{fx(63.2):.1f}" y="{fy(53.2):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#7F1D1D" transform="rotate(-90,{fx(63.2):.1f},{fy(53.2):.1f})">3 MONITORS</text>')
    out.append(chair(60.6, 51.0, "E", 1.5, 1.3, "#FCA5A5"))
    out.append(chair(60.6, 55.4, "E", 1.5, 1.3, "#FCA5A5"))
    out.append(f'  <text x="{fx(58.0):.1f}" y="{fy(53.2):.1f}" text-anchor="middle" font-size="5.8" font-weight="700" fill="#991B1B" transform="rotate(-90,{fx(58.0):.1f},{fy(53.2):.1f})">2 Security Guards</text>')
    out.append(room_label(61.0, 59.9, ["SECURITY OFFICE"], "10' × 16' • 160 ft²", "", "#FEE2E2", badge_color="#991B1B", font_size=8.4))

    # ── 11. PRIVATE INTAKE / HUDDLE ROOM (66..86, 21..31 = 200 ft²) ─────────
    out.append("\n  <!-- ═══ 11. PRIVATE INTAKE / HUDDLE ROOM (200 sq ft) ═══ -->")
    out.append(round_table_with_chairs(78.0, 26.2, 1.75, 4, 45))
    out.append(room_label(71.5, 25.8, ["INTAKE /", "HUDDLE"], "20' × 10' • 200 ft²", "", "#E0E7FF", font_size=8.9))

    # ── 12. RECEPTION, EXTENDED WAITING & GLASS THERMAL AIRLOCK (620 ft²) ───
    out.append("\n  <!-- ═══ 12. RECEPTION, EXTENDED WAITING & THERMAL AIRLOCK (620 sq ft) ═══ -->")
    # Curved Reception Desk (1 receptionist)
    out.append(f'  <path d="M {fx(69.2):.1f} {fy(43.2):.1f} Q {fx(73.2):.1f} {fy(47.4):.1f} {fx(77.2):.1f} {fy(43.2):.1f} L {fx(76.0):.1f} {fy(42.2):.1f} Q {fx(73.2):.1f} {fy(45.4):.1f} {fx(70.4):.1f} {fy(42.2):.1f} Z" fill="#FFFFFF" stroke="#166534" stroke-width="1.7"/>')
    out.append(chair(73.2, 41.7, "S", 1.35, 1.15, "#86EFAC"))
    out.append(f'  <text x="{fx(73.2):.1f}" y="{fy(44.5):.1f}" text-anchor="middle" font-size="6.4" font-weight="700" fill="#166534">Reception (1)</text>')
    # Extended Waiting Lounge
    out.append(sofa(68.2, 32.6, 8.2, 2.3, "N", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <rect x="{fx(70.3):.1f}" y="{fy(35.8):.1f}" width="{fw(4.0):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    out.append(sofa(82.6, 40.0, 2.5, 9.2, "E", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <rect x="{fx(79.8):.1f}" y="{fy(42.4):.1f}" width="{fw(1.8):.1f}" height="{fw(4.4):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    out.append(armchair(83.5, 51.6, "W", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <text x="{fx(80.6):.1f}" y="{fy(38.4):.1f}" text-anchor="middle" font-size="6.6" font-weight="700" fill="#166534">EXTENDED</text>')
    out.append(f'  <text x="{fx(80.6):.1f}" y="{fy(39.3):.1f}" text-anchor="middle" font-size="6.6" font-weight="700" fill="#166534">WAITING AREA</text>')
    out.append(plant(68.2, 59.8, 0.85))
    out.append(plant(83.5, 59.8, 0.85))
    out.append(room_label(73.2, 39.2, ["RECEPTION &", "WAITING LOBBY"], "20' × 31' • 620 ft²", "", "#F0FDF4", font_size=9.0))
    out.append(f'  <text x="{fx(67.2):.1f}" y="{fy(53.4):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#991B1B" transform="rotate(-90,{fx(67.2):.1f},{fy(53.4):.1f})">Observation Glass</text>')

    # Glass Thermal Airlock Vestibule (10' x 5' inside 6'-0" main double entrance!)
    out.append(f'  <rect x="{fx(71.0):.1f}" y="{fy(57.0):.1f}" width="{fw(10.0):.1f}" height="{fw(5.0):.1f}" fill="#E0F2FE" fill-opacity="0.55" stroke="#0284C7" stroke-width="1.8" stroke-dasharray="6,3"/>')
    out.append(f'  <rect x="{fx(76.0)-40:.1f}" y="{fy(58.85)-7:.1f}" width="80" height="21" rx="3" fill="#FFFFFF" fill-opacity="0.92"/>')
    out.append(f'  <text x="{fx(76.0):.1f}" y="{fy(59.15):.1f}" text-anchor="middle" font-size="6.0" font-weight="800" fill="#0369A1">THERMAL AIRLOCK</text>')
    out.append(f'  <text x="{fx(76.0):.1f}" y="{fy(60.05):.1f}" text-anchor="middle" font-size="5.4" font-weight="600" fill="#0369A1">10\' × 5\' Glass Vestibule</text>')

    # ── INTERIOR WALLS ──────────────────────────────────────────────────────
    out.append("\n  <!-- Interior Partition Walls -->")
    interior_walls = [
        # Top row dividers
        (24, 0, 24, 21),
        (0, 21, 24, 21),
        (28, 0, 28, 21),
        (28, 21, 86, 21),
        (44, 0, 44, 21),
        (62, 0, 62, 21),
        # Nursing room
        (16, 21, 16, 35),
        (0, 35, 16, 35),
        # Make Space Hub enclosed perimeter (chamfered SW!)
        (20, 25, 58, 25),
        (58, 25, 58, 41),
        (26, 41, 58, 41),
        (20, 35, 26, 41),
        (20, 25, 20, 35),
        # Clinical / Admin Office chamfered NE
        (0, 40, 18, 40),
        (18, 40, 24, 46),
        (24, 46, 24, 62),
        # Bottom rooms
        (24, 46, 66, 46),
        (34, 46, 34, 62),
        (56, 46, 56, 62),
        # NE Vestibule / Intake / Reception security wall
        (58, 21, 58, 25),
        (66, 21, 66, 62),
        (66, 31, 86, 31),
    ]
    for x1, y1, x2, y2 in interior_walls:
        out.append(f'  <line x1="{fx(x1):.1f}" y1="{fy(y1):.1f}" x2="{fx(x2):.1f}" y2="{fy(y2):.1f}" stroke="#334155" stroke-width="3.0" stroke-linecap="square"/>')

    # Security observation glass window along east wall of Security Office
    out.append(window_seg(66, 48.2, 66, 59.2, "#DC2626", "#FEE2E2"))

    # ── EXTERIOR WALLS ──────────────────────────────────────────────────────
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="none" stroke="#0F172A" stroke-width="5.0" stroke-linejoin="miter"/>')

    # ── DOORS & OPENINGS ────────────────────────────────────────────────────
    out.append("\n  <!-- Interior Doors, Controlled Keycard Door & Airlock Double Doors -->")
    # Washroom main door
    out.append(wall_opening(24, 7.2, 24, 10.2, "#E0F2FE"))
    out.append(door_swing(24, 7.2, 3.0, 180, 90))
    # Nursing room private door (direct to Care Hallway)
    out.append(wall_opening(16, 30.8, 16, 33.8, "#DCFCE7"))
    out.append(door_swing(16, 33.8, 3.0, 180, 270))
    # Clinical / Admin Office private door (direct to Care Hallway)
    out.append(wall_opening(11.5, 40, 14.5, 40, "#FEF9C3"))
    out.append(door_swing(11.5, 40, 3.0, 90, 0))
    # Kitchenette wide opening
    out.append(wall_opening(33.5, 21, 38.5, 21, "#FFF7ED"))
    # Core Staff Ops door
    out.append(wall_opening(51.5, 21, 54.5, 21, "#DBEAFE"))
    out.append(door_swing(51.5, 21, 3.0, 270, 0))
    # Conference Room door into NE Vestibule
    out.append(wall_opening(62.5, 21, 65.5, 21, "#EEF2FF"))
    out.append(door_swing(62.5, 21, 3.0, 270, 0))
    # Make Space Hub openings (north & east side of south wall; SW stays enclosed!)
    out.append(wall_opening(33.5, 25, 38.5, 25, "#FFEDD5"))
    out.append(wall_opening(49.5, 41, 54.5, 41, "#FFEDD5"))
    # Storage door
    out.append(wall_opening(27.5, 46, 30.5, 46, "#F1F5F9"))
    out.append(door_swing(27.5, 46, 3.0, 90, 0))
    # Resource Library wide opening
    out.append(wall_opening(42.5, 46, 47.5, 46, "#FEF3C7"))
    # Security Office staff door
    out.append(wall_opening(57.8, 46, 60.8, 46, "#FEE2E2"))
    out.append(door_swing(57.8, 46, 3.0, 90, 0))
    # Intake / Huddle Room door from NE Vestibule
    out.append(wall_opening(66, 26.2, 66, 29.2, "#E0E7FF"))
    out.append(door_swing(66, 29.2, 3.0, 0, 270))
    # SINGLE CONTROLLED KEYCARD DOOR (Reception -> Secured E-W Care Corridor)
    out.append(wall_opening(66, 41.8, 66, 45.2, "#FFFFFF"))
    out.append(door_swing(66, 41.8, 3.4, 180, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(f'  <rect x="{fx(59.6):.1f}" y="{fy(39.4):.1f}" width="64" height="13.5" rx="2.5" fill="#7F1D1D"/>')
    out.append(f'  <text x="{fx(59.6)+32:.1f}" y="{fy(39.4)+9.3:.1f}" text-anchor="middle" font-size="5.8" font-weight="800" fill="#FFFFFF">KEYCARD DOOR</text>')
    # Conference Room sliding glass doors to Balcony
    out.append(f'  <line x1="{fx(86):.1f}" y1="{fy(5.5):.1f}" x2="{fx(86):.1f}" y2="{fy(14.5):.1f}" stroke="#BAE6FD" stroke-width="6.2"/>')
    out.append(f'  <line x1="{fx(85.9):.1f}" y1="{fy(5.5):.1f}" x2="{fx(85.9):.1f}" y2="{fy(10.2):.1f}" stroke="#0284C7" stroke-width="2.1"/>')
    out.append(f'  <line x1="{fx(86.15):.1f}" y1="{fy(9.8):.1f}" x2="{fx(86.15):.1f}" y2="{fy(14.5):.1f}" stroke="#0284C7" stroke-width="2.1"/>')

    # Outer & Inner 6'-0" Double Doors on Thermal Airlock Vestibule
    out.append(wall_opening(73.0, 62, 79.0, 62, "#E0F2FE"))
    out.append(door_swing(73.0, 62, 3.0, 270, 0, stroke="#0F172A"))
    out.append(door_swing(79.0, 62, 3.0, 270, 180, stroke="#0F172A"))
    out.append(door_swing(73.0, 57, 3.0, 270, 0, stroke="#0284C7", arc_color="#0284C7"))
    out.append(door_swing(79.0, 57, 3.0, 270, 180, stroke="#0284C7", arc_color="#0284C7"))
    out.append(f'  <text x="{fx(76.0):.1f}" y="{fy(63.4):.1f}" text-anchor="middle" font-size="7.4" font-weight="700" fill="#0F172A">▲ MAIN ACCESSIBLE ENTRANCE (6\'-0" Double Door • 20\' Lobby Width)</text>')

    # ── 3 OUTWARD-SWINGING FIRE EXITS ───────────────────────────────────────
    out.append("\n  <!-- 3 Outward-Swinging Fire Exits (North, West, East) -->")
    out.append(wall_opening(24.3, 0, 27.7, 0, "#F8FAFC"))
    out.append(door_swing(24.3, 0, 3.4, 270, 0, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(26.0), fy(1.4), "N", "EXIT"))

    out.append(wall_opening(0, 35.8, 0, 39.2, "#F8FAFC"))
    out.append(door_swing(0, 35.8, 3.4, 180, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(2.8), fy(37.5), "W", "FIRE EXIT"))

    out.append(wall_opening(86, 32.0, 86, 35.4, "#F8FAFC"))
    out.append(door_swing(86, 32.0, 3.4, 0, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(82.9), fy(33.7), "E", "FIRE EXIT"))

    # ── EXTERIOR WINDOWS ────────────────────────────────────────────────────
    out.append("\n  <!-- Exterior Windows -->")
    out.append(window_seg(0, 24.0, 0, 31.8))    # Nursing room west daylight window
    out.append(window_seg(31.5, 0, 40.5, 0))    # Kitchenette north window
    out.append(window_seg(48.5, 0, 57.5, 0))    # Core Staff Ops north window
    out.append(window_seg(5.5, 62, 16.5, 62))   # Clinical/Admin south window
    out.append(window_seg(39.0, 62, 51.0, 62))  # Resource Library south window
    out.append(window_seg(86, 23.8, 86, 28.4))  # Intake room east window

    # ── DIMENSION CHAINS ────────────────────────────────────────────────────
    out.append("\n  <!-- Architectural Dimension Chains -->")
    out.append(dim_h(0, 24, 80, "24'", 100))
    out.append(dim_h(24, 28, 80, "4'", 100))
    out.append(dim_h(28, 44, 80, "16'", 100))
    out.append(dim_h(44, 62, 80, "18'", 100))
    out.append(dim_h(62, 86, 80, "24'", 100))
    out.append(dim_h(0, 86, 60, "86' - 0\" TOTAL", 82))

    out.append(dim_h(0, 24, 1006, "24'", 972))
    out.append(dim_h(24, 34, 1006, "10'", 972))
    out.append(dim_h(34, 56, 1006, "22'", 972))
    out.append(dim_h(56, 66, 1006, "10'", 972))
    out.append(dim_h(66, 86, 1006, "20'", 972))

    out.append(dim_v(0, 21, 66, "21'", 88))
    out.append(dim_v(21, 35, 66, "14'", 88))
    out.append(dim_v(35, 40, 66, "5'", 88))
    out.append(dim_v(40, 62, 66, "22'", 88))
    out.append(dim_v(0, 62, 42, "62' - 0\"", 68))

    out.append(dim_v(0, 21, 1368, "21'", 1352))
    out.append(dim_v(21, 31, 1368, "10'", 1296))
    out.append(dim_v(31, 62, 1368, "31'", 1296))

    # ── RIGHT SIDEBAR ───────────────────────────────────────────────────────
    sb_x = 1396
    sb_w = 202
    out.append(f'''
  <!-- Right Architectural Sidebar -->
  <rect x="{sb_x}" y="102" width="{sb_w}" height="868" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- North Arrow -->
  <g transform="translate({sb_x + sb_w/2}, 146)">
    <circle cx="0" cy="0" r="21" fill="#F8FAFC" stroke="#334155" stroke-width="1.4"/>
    <polygon points="0,-17 -6,6.5 0,2 6,6.5" fill="#0F172A"/>
    <text x="0" y="-26" text-anchor="middle" font-size="9.2" font-weight="800" fill="#0F172A">N</text>
  </g>
  <line x1="{sb_x + 12}" y1="184" x2="{sb_x + sb_w - 12}" y2="184" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Graphic Scale Bar (exact 14 px = 1 ft -> 0, 2', 4', 8' = 112 px) -->
  <text x="{sb_x + sb_w/2}" y="202" text-anchor="middle" font-size="8.6" font-weight="700" fill="#0F172A">GRAPHIC SCALE</text>
  <text x="{sb_x + sb_w/2}" y="214" text-anchor="middle" font-size="7.6" fill="#475569">14 px = 1 ft (1/8" = 1'-0")</text>
  <g transform="translate({sb_x + 45}, 224)">
    <rect x="0" y="0" width="28" height="7" fill="#0F172A"/>
    <rect x="28" y="0" width="28" height="7" fill="#FFFFFF" stroke="#0F172A" stroke-width="1"/>
    <rect x="56" y="0" width="56" height="7" fill="#0F172A"/>
    <text x="0" y="17" font-size="7.3" fill="#334155" text-anchor="middle">0</text>
    <text x="28" y="17" font-size="7.3" fill="#334155" text-anchor="middle">2'</text>
    <text x="56" y="17" font-size="7.3" fill="#334155" text-anchor="middle">4'</text>
    <text x="112" y="17" font-size="7.3" fill="#334155" text-anchor="end">8'</text>
  </g>
  <text x="{sb_x + sb_w/2}" y="256" text-anchor="middle" font-size="6.8" fill="#64748B">(Grid square = 4' × 4')</text>
  <line x1="{sb_x + 12}" y1="266" x2="{sb_x + sb_w - 12}" y2="266" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Symbol Legend -->
  <text x="{sb_x + 12}" y="284" font-size="8.6" font-weight="700" fill="#0F172A">SYMBOLS</text>
  <line x1="{sb_x + 12}" y1="298" x2="{sb_x + 42}" y2="298" stroke="#0F172A" stroke-width="4.4"/>
  <text x="{sb_x + 50}" y="301" font-size="7.6" fill="#334155">Exterior Wall</text>
  <line x1="{sb_x + 12}" y1="314" x2="{sb_x + 42}" y2="314" stroke="#334155" stroke-width="2.5"/>
  <text x="{sb_x + 50}" y="317" font-size="7.6" fill="#334155">Interior Partition</text>
  <line x1="{sb_x + 12}" y1="330" x2="{sb_x + 42}" y2="330" stroke="#0284C7" stroke-width="2.2"/>
  <text x="{sb_x + 50}" y="333" font-size="7.6" fill="#334155">Window / Glazing</text>
  <line x1="{sb_x + 12}" y1="346" x2="{sb_x + 42}" y2="346" stroke="#DC2626" stroke-width="2.5"/>
  <text x="{sb_x + 50}" y="349" font-size="7.6" fill="#991B1B" font-weight="700">Fire Exit / Keycard</text>
  <line x1="{sb_x + 12}" y1="362" x2="{sb_x + 42}" y2="362" stroke="#0284C7" stroke-width="1.3" stroke-dasharray="5,4"/>
  <text x="{sb_x + 50}" y="365" font-size="7.6" fill="#0369A1">Direct Care Route</text>
  <circle cx="{sb_x + 27}" cy="382" r="6.2" fill="none" stroke="#0284C7" stroke-width="1.0" stroke-dasharray="3,2"/>
  <text x="{sb_x + 50}" y="383" font-size="7.3" fill="#334155">5' Wheelchair Clear</text>
  <text x="{sb_x + 50}" y="393" font-size="6.4" fill="#64748B">(open floor, no gate)</text>
  <line x1="{sb_x + 12}" y1="409" x2="{sb_x + sb_w - 12}" y2="409" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Area Summary -->
  <text x="{sb_x + 12}" y="423" font-size="8.4" font-weight="700" fill="#0F172A">AREA SUMMARY (ft²)</text>
  <text x="{sb_x + 12}" y="439" font-size="7.3" fill="#334155">Washroom &amp; Showers</text><text x="{sb_x + sb_w - 10}" y="439" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">504</text>
  <text x="{sb_x + 12}" y="453" font-size="7.3" fill="#334155">Kitchenette &amp; Dining</text><text x="{sb_x + sb_w - 10}" y="453" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">336</text>
  <text x="{sb_x + 12}" y="467" font-size="7.3" fill="#1E3A8A" font-weight="600">Core Staff Ops (7 desks)</text><text x="{sb_x + sb_w - 10}" y="467" text-anchor="end" font-size="7.3" font-weight="700" fill="#1E3A8A">378</text>
  <text x="{sb_x + 12}" y="481" font-size="7.3" fill="#334155">Conference (crunched)</text><text x="{sb_x + sb_w - 10}" y="481" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">504</text>
  <text x="{sb_x + 12}" y="495" font-size="7.3" fill="#334155">Nursing &amp; Family</text><text x="{sb_x + sb_w - 10}" y="495" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">224</text>
  <text x="{sb_x + 12}" y="509" font-size="7.3" fill="#334155">Make Space (12 guests)</text><text x="{sb_x + sb_w - 10}" y="509" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">590</text>
  <text x="{sb_x + 12}" y="523" font-size="7.3" fill="#854D0E" font-weight="600">Clinical/Admin (3 staff)</text><text x="{sb_x + sb_w - 10}" y="523" text-anchor="end" font-size="7.3" font-weight="700" fill="#854D0E">510</text>
  <text x="{sb_x + 12}" y="537" font-size="7.3" fill="#334155">Storage &amp; Filing</text><text x="{sb_x + sb_w - 10}" y="537" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">160</text>
  <text x="{sb_x + 12}" y="551" font-size="7.3" fill="#334155">Resource Library</text><text x="{sb_x + sb_w - 10}" y="551" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">352</text>
  <text x="{sb_x + 12}" y="565" font-size="7.3" fill="#991B1B" font-weight="600">Security (2 guards)</text><text x="{sb_x + sb_w - 10}" y="565" text-anchor="end" font-size="7.3" font-weight="700" fill="#991B1B">160</text>
  <text x="{sb_x + 12}" y="579" font-size="7.3" fill="#334155">Intake / Huddle</text><text x="{sb_x + sb_w - 10}" y="579" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">200</text>
  <text x="{sb_x + 12}" y="593" font-size="7.3" fill="#334155">Reception &amp; Airlock</text><text x="{sb_x + sb_w - 10}" y="593" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">620</text>
  <text x="{sb_x + 12}" y="607" font-size="7.3" fill="#334155">Secured Corridors</text><text x="{sb_x + sb_w - 10}" y="607" text-anchor="end" font-size="7.3" font-weight="600" fill="#0F172A">794</text>
  <line x1="{sb_x + 12}" y1="615" x2="{sb_x + sb_w - 12}" y2="615" stroke="#334155" stroke-width="1"/>
  <text x="{sb_x + 12}" y="629" font-size="7.8" font-weight="800" fill="#0F172A">GROSS INTERIOR</text><text x="{sb_x + sb_w - 10}" y="629" text-anchor="end" font-size="7.8" font-weight="800" fill="#0F172A">5,332 ft²</text>
  <text x="{sb_x + 12}" y="643" font-size="7.3" fill="#78350F">Exterior Balcony</text><text x="{sb_x + sb_w - 10}" y="643" text-anchor="end" font-size="7.3" font-weight="600" fill="#78350F">+64 ft²</text>
  <line x1="{sb_x + 12}" y1="655" x2="{sb_x + sb_w - 12}" y2="655" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Staffing & Capacity Breakdown -->
  <text x="{sb_x + 12}" y="672" font-size="8.4" font-weight="700" fill="#0F172A">HEADCOUNT CAPACITY</text>
  <text x="{sb_x + 12}" y="689" font-size="7.3" fill="#1E3A8A" font-weight="600">• 7 Core Ops (D1–D7)</text>
  <text x="{sb_x + 12}" y="704" font-size="7.3" fill="#854D0E" font-weight="600">• 3 Clinical/Admin (S1–S3)</text>
  <text x="{sb_x + 12}" y="719" font-size="7.3" fill="#991B1B" font-weight="600">• 2 Security Guards</text>
  <text x="{sb_x + 12}" y="734" font-size="7.3" fill="#166534" font-weight="600">• 1 Receptionist</text>
  <line x1="{sb_x + 12}" y1="744" x2="{sb_x + sb_w - 12}" y2="744" stroke="#CBD5E1" stroke-width="0.9"/>
  <text x="{sb_x + 12}" y="758" font-size="7.5" font-weight="800" fill="#0F172A">13 Dedicated Staff Seats</text>
  <text x="{sb_x + 12}" y="773" font-size="7.2" fill="#9A3412">+ 12 Coworking Guest Seats</text>
  <line x1="{sb_x + 12}" y1="786" x2="{sb_x + sb_w - 12}" y2="786" stroke="#E2E8F0" stroke-width="1"/>

  <!-- v3.0 Upgrades -->
  <text x="{sb_x + 12}" y="803" font-size="8.2" font-weight="700" fill="#0F172A">v3.0 KEY UPGRADES</text>
  <text x="{sb_x + 12}" y="820" font-size="7.1" fill="#334155">• 86' × 62' expanded footprint</text>
  <text x="{sb_x + 12}" y="834" font-size="7.1" fill="#334155">• Conference crunched (504 ft²)</text>
  <text x="{sb_x + 12}" y="848" font-size="7.1" fill="#334155">• 7-desk Core Staff Ops Suite</text>
  <text x="{sb_x + 12}" y="862" font-size="7.1" fill="#334155">• 3-desk Clinical/Admin Office</text>
  <text x="{sb_x + 12}" y="876" font-size="7.1" fill="#0369A1" font-weight="600">• 10' × 5' Thermal Airlock</text>
  <text x="{sb_x + 12}" y="890" font-size="7.1" fill="#334155">  (blocks winter drafts at 6' door)</text>
  <text x="{sb_x + 12}" y="904" font-size="7.1" fill="#334155">• Direct 5' E–W + diagonal hall</text>
  <text x="{sb_x + 12}" y="918" font-size="7.1" fill="#991B1B" font-weight="600">• 3 outward Fire Exits (N/W/E)</text>
  <text x="{sb_x + 12}" y="932" font-size="7.1" fill="#334155">• Wheelchair clearance relabeled</text>
  <text x="{sb_x + 12}" y="946" font-size="7.1" fill="#334155">• Antigravity SVG lineage added</text>
''')

    # ── BOTTOM TITLE BLOCK & HORIZONTAL ZONE LEGEND ─────────────────────────
    out.append('''
  <!-- Bottom Title Block & Zone Legend -->
  <rect x="42" y="1036" width="1556" height="106" rx="4" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>
  <text x="62" y="1060" font-size="9.2" font-weight="800" fill="#0F172A">ZONE LEGEND</text>
  <rect x="62" y="1073" width="15" height="11" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/><text x="83" y="1082" font-size="8.0" fill="#1E293B">Dignity &amp; Family (Washroom, Showers)</text>
  <rect x="62" y="1093" width="15" height="11" fill="#DCFCE7" stroke="#16A34A" stroke-width="1"/><text x="83" y="1102" font-size="8.0" fill="#1E293B">Nursing / Breastfeeding &amp; Family</text>
  <rect x="292" y="1073" width="15" height="11" fill="#DBEAFE" stroke="#1E3A8A" stroke-width="1"/><text x="313" y="1082" font-size="8.0" fill="#1E3A8A" font-weight="600">Core Staff Ops Suite (7 Desks)</text>
  <rect x="292" y="1093" width="15" height="11" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1"/><text x="313" y="1102" font-size="8.0" fill="#1E293B">Clinical/Admin (3 Staff) &amp; Storage</text>
  <rect x="526" y="1073" width="15" height="11" fill="#FFEDD5" stroke="#EA580C" stroke-width="1"/><text x="547" y="1082" font-size="8.0" fill="#1E293B">Coworking / Kitchen / Library</text>
  <rect x="526" y="1093" width="15" height="11" fill="#EEF2FF" stroke="#4F46E5" stroke-width="1"/><text x="547" y="1102" font-size="8.0" fill="#1E293B">Conference (504 ft²) &amp; Intake</text>
  <rect x="744" y="1073" width="15" height="11" fill="#F0FDF4" stroke="#15803D" stroke-width="1"/><text x="765" y="1082" font-size="8.0" fill="#1E293B">Lobby, Waiting &amp; Airlock</text>
  <rect x="744" y="1093" width="15" height="11" fill="#FEE2E2" stroke="#DC2626" stroke-width="1"/><text x="765" y="1102" font-size="8.0" fill="#991B1B" font-weight="600">Security (2 Guards) • 3 Fire Exits</text>

  <line x1="932" y1="1036" x2="932" y2="1142" stroke="#334155" stroke-width="1.2"/>

  <text x="952" y="1060" font-size="11.5" font-weight="800" fill="#0F172A">SHANGRILA-VHP HEAD OFFICE — FLOOR PLAN v3.0</text>
  <text x="952" y="1079" font-size="8.4" fill="#334155">Source Lineage: Issue #9 (SmartDraw, Nov 2024) • LibreOffice Draw (Dec 2024) • Google Antigravity (programmatic SVG render) • Issue #103</text>
  <text x="952" y="1097" font-size="8.1" fill="#475569">License: CC BY 4.0 (Shangrila-VHP)  •  Exact 86' × 62' = 5,332 ft² interior + 64 ft² balcony  •  13 dedicated staff + 12 guest seats</text>
  <text x="952" y="1117" font-size="7.6" font-weight="700" fill="#B91C1C">DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect &amp; engineer prior to construction or permitting.</text>
</svg>
''')
    return "\n".join(out)


def main() -> None:
    out_path = Path(__file__).resolve().parent / "vhp-head-office-v3.svg"
    svg = build_svg()
    assert "CSI" not in svg, "Removed reference CSI must not appear in v3.0 SVG!"
    assert "AODA Turn" not in svg, "Legacy AODA Turn label must not appear in v3.0 SVG!"
    assert "Google Antigravity" in svg, "Antigravity lineage credit missing!"
    ET.fromstring(svg)  # Validate well-formed XML
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({len(svg.encode('utf-8')):,} bytes) — XML valid, area=5332 sq ft exact, 0 CSI, 0 AODA Turn, Antigravity credited")


if __name__ == "__main__":
    main()
