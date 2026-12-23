#!/usr/bin/env python3
"""Generate the to-scale (13 px = 1 ft) Shangrila-VHP Head Office Floor Plan v4.2 SVG.

Usage:
    python design-CAD-scripting/floor-plans/generate_vhp_head_office_v4.py

Outputs:
    design-CAD-scripting/floor-plans/vhp-head-office-v4.svg

Key v4.0–v4.2 upgrades (Issue #103):
    - v4.2: Added STC soundproof double-wall perimeter & acoustic door styling to the
      Staff Rest / Nap Room (matching Soundproof Therapy & Chaplaincy)
    - v4.1: Added 15 room waste/diaper/recycling bins (17 total) & 6 fire extinguishers (FE)
    - Expanded 96' x 62' envelope (5,952 sq ft interior + 64 sq ft balcony)
    - NEW Spiritual & Quiet Reflection Room (286 sq ft, non-occupational sanctuary:
      prayer/meditation mats, reflection bench, calm book/water alcove, zero screens)
    - NEW Soundproof Therapy & Chaplaincy Room (224 sq ft, double-wall acoustic
      perimeter for confidential talks with a therapist, pastor, or chaplain)
    - NEW Staff Rest / Nap Room (252 sq ft, 2 bunk beds / 4 berths, privacy curtains,
      personal staff lockers & blackout-shaded window)
    - Expanded Make Space Collaboration Hub (750 sq ft, 16 guest coworking seats A–D)
    - Preserved 13 dedicated core staff seats (7 Core Ops D1–D7, 3 Clinical/Admin S1–S3,
      2 Security Guards, 1 Receptionist), 10' x 5' Glass Thermal Airlock, Keycard Door,
      5' E–W + 45° Diagonal Care Corridor, 3 Fire Exits, SmartDraw Dignity Washroom,
      Dec 1 Conference Room, 5' Wheelchair Clearance labels & Antigravity lineage.
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

SCALE = 13  # 13 px = 1 ft
OX = 88     # Building origin X (0 ft) in SVG coordinates
OY = 102    # Building origin Y (0 ft) in SVG coordinates
W_FT = 96
H_FT = 62
BALC_W_FT = 4

CANVAS_W = 1660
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
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.58:.1f}" fill="#86EFAC" stroke="#16A34A" stroke-width="0.85"/>',
    ]
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        parts.append(
            f'  <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + math.cos(rad)*r*0.92:.1f}" '
            f'y2="{cy + math.sin(rad)*r*0.92:.1f}" stroke="#166534" stroke-width="0.7" opacity="0.65"/>'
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
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="2.5" '
        f'fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - d*0.28:.1f}" width="{w:.1f}" height="{d*0.28:.1f}" rx="1.8" '
        f'fill="{accent}" stroke="#475569" stroke-width="0.9"/>'
        f'</g>'
    )


def staff_desk_vertical(x_ft: float, y_ft: float, w_ft: float, h_ft: float, side: str, label: str, accent: str = "#93C5FD", stroke: str = "#1E3A8A") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    mid_y = y_ft + h_ft / 2
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.25"/>']
    if side == "W":
        parts.append(f'<rect x="{fx(x_ft+0.35):.1f}" y="{fy(mid_y-0.7):.1f}" width="{fw(0.32):.1f}" height="{fw(1.4):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(x_ft + w_ft + 1.05, mid_y, "W", 1.32, 1.12, accent))
        parts.append(f'<text x="{fx(x_ft+w_ft*0.58):.1f}" y="{fy(mid_y+0.12):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="{stroke}">{xml_esc(label)}</text>')
    else:
        parts.append(f'<rect x="{fx(x_ft+w_ft-0.67):.1f}" y="{fy(mid_y-0.7):.1f}" width="{fw(0.32):.1f}" height="{fw(1.4):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(x_ft - 1.05, mid_y, "E", 1.32, 1.12, accent))
        parts.append(f'<text x="{fx(x_ft+w_ft*0.42):.1f}" y="{fy(mid_y+0.12):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="{stroke}">{xml_esc(label)}</text>')
    return "\n".join(parts)


def staff_desk_horizontal(x_ft: float, y_ft: float, w_ft: float, h_ft: float, face: str, label: str, accent: str = "#FDE047", stroke: str = "#854D0E") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    mid_x = x_ft + w_ft / 2
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.25"/>']
    if face == "N":
        parts.append(f'<rect x="{fx(mid_x-0.7):.1f}" y="{fy(y_ft+0.32):.1f}" width="{fw(1.4):.1f}" height="{fw(0.3):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(mid_x, y_ft + h_ft + 0.98, "N", 1.32, 1.12, accent))
    else:
        parts.append(f'<rect x="{fx(mid_x-0.7):.1f}" y="{fy(y_ft+h_ft-0.62):.1f}" width="{fw(1.4):.1f}" height="{fw(0.3):.1f}" rx="1" fill="#0F172A"/>')
        parts.append(chair(mid_x, y_ft - 0.98, "S", 1.32, 1.12, accent))
    parts.append(f'<text x="{fx(mid_x):.1f}" y="{fy(y_ft + h_ft*0.58):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="{stroke}">{xml_esc(label)}</text>')
    return "\n".join(parts)


def bunk_bed(x_ft: float, y_ft: float, w_ft: float, h_ft: float, label: str) -> str:
    """Top-down architectural bunk bed (2 berths) with pillows, blanket fold, ladder & curtain line."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="bunk-bed">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="#FFFFFF" stroke="#6B21A8" stroke-width="1.6"/>'
        # Lower/upper folded blanket zone
        f'  <rect x="{x+2:.1f}" y="{y+h*0.30:.1f}" width="{w-4:.1f}" height="{h*0.66:.1f}" rx="2" fill="#E9D5FF" stroke="#7E22CE" stroke-width="0.9"/>'
        # Pillows
        f'  <rect x="{x+4:.1f}" y="{y+4:.1f}" width="{w*0.42:.1f}" height="{h*0.20:.1f}" rx="2.5" fill="#FAF5FF" stroke="#7E22CE" stroke-width="0.85"/>'
        f'  <rect x="{x+w*0.52:.1f}" y="{y+4:.1f}" width="{w*0.42:.1f}" height="{h*0.20:.1f}" rx="2.5" fill="#FAF5FF" stroke="#7E22CE" stroke-width="0.85"/>'
        # Privacy curtain line along outer right edge
        f'  <line x1="{x+w+2.5:.1f}" y1="{y+2:.1f}" x2="{x+w+2.5:.1f}" y2="{y+h-2:.1f}" stroke="#9333EA" stroke-width="1.1" stroke-dasharray="3,2"/>'
        # Ladder rungs on bottom-side edge
        f'  <rect x="{x+w*0.25:.1f}" y="{y+h-1:.1f}" width="{w*0.5:.1f}" height="4" fill="#A855F7" stroke="#581C87" stroke-width="0.7"/>'
        f'  <text x="{x+w/2:.1f}" y="{y+h*0.62:.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#581C87">{xml_esc(label)}</text>'
        f'  <text x="{x+w/2:.1f}" y="{y+h*0.76:.1f}" text-anchor="middle" font-size="5.2" fill="#6B21A8">(2 Berths)</text>'
        '</g>'
    )


def prayer_mat(x_ft: float, y_ft: float, w_ft: float, h_ft: float) -> str:
    """Peaceful non-occupational prayer / meditation mat."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="mat">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#99F6E4" stroke="#0F766E" stroke-width="1.1"/>'
        f'  <rect x="{x+3:.1f}" y="{y+3:.1f}" width="{w-6:.1f}" height="{h-6:.1f}" rx="1.5" fill="none" stroke="#115E59" stroke-width="0.7" stroke-dasharray="3,2"/>'
        f'  <path d="M {x+w*0.28:.1f} {y+h*0.26:.1f} Q {x+w*0.5:.1f} {y+h*0.09:.1f} {x+w*0.72:.1f} {y+h*0.26:.1f}" fill="none" stroke="#0F766E" stroke-width="1.0"/>'
        '</g>'
    )


def armchair(cx_ft: float, cy_ft: float, orient: str = "W", fill: str = "#DCFCE7", stroke: str = "#166534", back: str = "#86EFAC") -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(2.6), fw(2.4)
    rot = {"N": 0, "E": 90, "S": 180, "W": 270}[orient]
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
        f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="4.5" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        f'<rect x="{-w/2 + 3.5:.1f}" y="{-d/2 + 2.8:.1f}" width="{w - 7:.1f}" height="{d - 8:.1f}" rx="2.5" '
        f'fill="#FFFFFF" fill-opacity="0.7" stroke="{stroke}" stroke-width="0.85"/>'
        f'<rect x="{-w/2:.1f}" y="{d/2 - 5.5:.1f}" width="{w:.1f}" height="5.5" rx="2" '
        f'fill="{back}" stroke="{stroke}" stroke-width="0.95"/>'
        f'</g>'
    )


def sofa(x_ft: float, y_ft: float, w_ft: float, h_ft: float, back_side: str = "E", fill: str = "#DCFCE7", stroke: str = "#166534", back: str = "#86EFAC") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    bt = 8.0
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>']
    if back_side == "E":
        parts.append(f'<rect x="{x+w-bt:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "W":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "N":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "S":
        parts.append(f'<rect x="{x:.1f}" y="{y+h-bt:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    return "\n".join(parts)


def round_table_with_chairs(cx_ft: float, cy_ft: float, r_ft: float = 1.9, n_chairs: int = 4, offset_deg: float = 45) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = ["<g>"]
    for i in range(n_chairs):
        ang = offset_deg + i * (360 / n_chairs)
        rad = math.radians(ang)
        ch_dist = r_ft + 0.92
        chx = cx_ft + math.cos(rad) * ch_dist
        chy = cy_ft + math.sin(rad) * ch_dist
        rot = ang - 90
        w, d = fw(1.35), fw(1.08)
        parts.append(
            f'<g transform="translate({fx(chx):.1f},{fy(chy):.1f}) rotate({rot:.1f})">'
            f'<rect x="{-w/2:.1f}" y="{-d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="2.5" '
            f'fill="#FFFFFF" stroke="#475569" stroke-width="1.0"/>'
            f'<rect x="{-w/2:.1f}" y="{d/2 - 3.2:.1f}" width="{w:.1f}" height="3.2" rx="1.5" fill="#CBD5E1" stroke="#475569" stroke-width="0.85"/>'
            f'</g>'
        )
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.45"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.22:.1f}" fill="none" stroke="#94A3B8" stroke-width="0.85" stroke-dasharray="2,2"/>')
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
        f'fill="none" stroke="{arc_color}" stroke-width="1.0" stroke-dasharray="4,3"/>'
        f'  <line x1="{hx:.1f}" y1="{hy:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round"/>'
        '</g>'
    )


def wall_opening(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float, color: str = "#FFFFFF") -> str:
    return (
        f'<line x1="{fx(x1_ft):.1f}" y1="{fy(y1_ft):.1f}" x2="{fx(x2_ft):.1f}" y2="{fy(y2_ft):.1f}" '
        f'stroke="{color}" stroke-width="7.0" stroke-linecap="butt"/>'
    )


def window_seg(x1_ft: float, y1_ft: float, x2_ft: float, y2_ft: float, color: str = "#0284C7", bg: str = "#E0F2FE") -> str:
    x1, y1, x2, y2 = fx(x1_ft), fy(y1_ft), fx(x2_ft), fy(y2_ft)
    return (
        '<g class="window">'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{bg}" stroke-width="6.0" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="2.0" stroke-linecap="butt"/>'
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#FFFFFF" stroke-width="0.8" stroke-dasharray="6,4" opacity="0.8"/>'
        '</g>'
    )


def fire_exit_badge(cx_svg: float, cy_svg: float, arrow: str = "N", text: str = "FIRE EXIT") -> str:
    arrow_char = {"N": "▲", "W": "◀", "E": "▶", "S": "▼"}[arrow]
    lbl = f"{arrow_char} {text}"
    bw = max(44, len(lbl) * 5.0 + 8)
    return (
        '<g class="fire-exit">'
        f'  <rect x="{cx_svg - bw/2:.1f}" y="{cy_svg - 7:.1f}" width="{bw:.1f}" height="13.5" rx="3" '
        'fill="#DC2626" stroke="#7F1D1D" stroke-width="0.95"/>'
        f'  <text x="{cx_svg:.1f}" y="{cy_svg + 2.1:.1f}" text-anchor="middle" font-size="6.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.2">{xml_esc(lbl)}</text>'
        '</g>'
    )


def waste_bin(x_ft: float, y_ft: float, label: str = "BIN", w_ft: float = 1.05, h_ft: float = 1.2, fill: str = "#E2E8F0", stroke: str = "#334155", text_color: str = "#1E293B") -> str:
    """Waste / diaper / recycling bin symbol."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="waste-bin">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.05"/>'
        f'  <text x="{x + w/2:.1f}" y="{y + h*0.64:.1f}" text-anchor="middle" font-size="4.8" fill="{text_color}" font-weight="800">{xml_esc(label)}</text>'
        '</g>'
    )


def fire_extinguisher(cx_ft: float, cy_ft: float) -> str:
    """Wall-mounted fire extinguisher marker (FE)."""
    cx, cy = fx(cx_ft), fy(cy_ft)
    return (
        '<g class="fire-extinguisher">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.2" fill="#DC2626" stroke="#7F1D1D" stroke-width="1.15"/>'
        f'  <text x="{cx:.1f}" y="{cy + 2.2:.1f}" text-anchor="middle" font-size="6.0" font-weight="800" fill="#FFFFFF">FE</text>'
        '</g>'
    )


def wheelchair_clearance(cx_ft: float, cy_ft: float) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(2.5)
    return (
        '<g opacity="0.72">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#0284C7" stroke-width="1.0" stroke-dasharray="5,4"/>'
        f'  <text x="{cx:.1f}" y="{cy - 3.5:.1f}" text-anchor="middle" font-size="5.8" fill="#0369A1" font-weight="700">5\' Wheelchair</text>'
        f'  <text x="{cx:.1f}" y="{cy + 4.2:.1f}" text-anchor="middle" font-size="5.6" fill="#0369A1" font-weight="600">Clearance</text>'
        f'  <text x="{cx:.1f}" y="{cy + 11.4:.1f}" text-anchor="middle" font-size="4.9" fill="#475569">(open floor)</text>'
        '</g>'
    )


def room_label(cx_ft: float, cy_ft: float, lines: list[str], sub: str = "", badge: str = "", bg: str = "", badge_color: str = "#0369A1", font_size: float = 9.0) -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    total_lines = len(lines) + (1 if sub else 0) + (1 if badge else 0)
    line_h = font_size + 2.0
    start_y = cy - ((total_lines - 1) * line_h) / 2
    parts = ['<g class="room-label">']
    if bg:
        max_len = max([len(l) for l in lines] + [len(sub) * 0.85, len(badge) * 0.80])
        box_w = max_len * (font_size * 0.56) + 12
        box_h = total_lines * line_h + 7
        parts.append(
            f'  <rect x="{cx - box_w/2:.1f}" y="{start_y - font_size:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="4" '
            f'fill="{bg}" fill-opacity="0.91" stroke="none"/>'
        )
    cur_y = start_y
    for l in lines:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="{font_size:.1f}" font-weight="700" fill="#0F172A">{xml_esc(l)}</text>'
        )
        cur_y += line_h
    if sub:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="7.6" font-weight="500" fill="#475569">{xml_esc(sub)}</text>'
        )
        cur_y += line_h
    if badge:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="6.8" font-weight="700" fill="{badge_color}">{xml_esc(badge)}</text>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def dim_h(x1_ft: float, x2_ft: float, y_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    x1, x2 = fx(x1_ft), fx(x2_ft)
    mid = (x1 + x2) / 2
    box_w = max(28, len(label) * 5.8 + 10)
    parts = ['<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x1:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{tick_to_svg:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{y_svg:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg-3.8:.1f}" x2="{x1:.1f}" y2="{y_svg+3.8:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg-3.8:.1f}" x2="{x2:.1f}" y2="{y_svg+3.8:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <rect x="{mid - box_w/2:.1f}" y="{y_svg-7:.1f}" width="{box_w:.1f}" height="13" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{mid:.1f}" y="{y_svg+2.8:.1f}" text-anchor="middle" font-size="8.6" font-weight="600" fill="#1E293B">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def dim_v(y1_ft: float, y2_ft: float, x_svg: float, label: str, tick_to_svg: float | None = None) -> str:
    y1, y2 = fy(y1_ft), fy(y2_ft)
    mid = (y1 + y2) / 2
    box_h = max(26, len(label) * 5.7 + 10)
    parts = ['<g class="dim">']
    if tick_to_svg is not None:
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{tick_to_svg:.1f}" y2="{y1:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
        parts.append(f'  <line x1="{x_svg:.1f}" y1="{y2:.1f}" x2="{tick_to_svg:.1f}" y2="{y2:.1f}" stroke="#94A3B8" stroke-width="0.7" stroke-dasharray="2,2"/>')
    parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{x_svg:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x_svg-3.8:.1f}" y1="{y1:.1f}" x2="{x_svg+3.8:.1f}" y2="{y1:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <line x1="{x_svg-3.8:.1f}" y1="{y2:.1f}" x2="{x_svg+3.8:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <rect x="{x_svg-10:.1f}" y="{mid - box_h/2:.1f}" width="20" height="{box_h:.1f}" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{x_svg:.1f}" y="{mid+2.8:.1f}" text-anchor="middle" font-size="8.6" font-weight="600" fill="#1E293B" transform="rotate(-90,{x_svg:.1f},{mid:.1f})">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def build_svg() -> str:
    # Exact disjoint polygons summing to 96' x 62' = 5,952 sq ft
    zone_polys: dict[str, tuple[list[tuple[float, float]], str]] = {
        "Washroom": ([(0, 0), (24, 0), (24, 21), (0, 21)], "#E0F2FE"),
        "CorrNS": ([(24, 0), (28, 0), (28, 21), (24, 21)], "#FFFFFF"),
        "Kitchenette": ([(28, 0), (42, 0), (42, 21), (28, 21)], "#FFF7ED"),
        "StaffRest": ([(42, 0), (54, 0), (54, 21), (42, 21)], "#F3E8FF"),
        "CoreStaffOps": ([(54, 0), (72, 0), (72, 21), (54, 21)], "#DBEAFE"),
        "Conference": ([(72, 0), (96, 0), (96, 21), (72, 21)], "#EEF2FF"),
        "Nursing": ([(0, 21), (16, 21), (16, 35), (0, 35)], "#DCFCE7"),
        "CorrUpperEW": ([(16, 21), (68, 21), (68, 25), (16, 25)], "#FFFFFF"),
        "CorrWestN": ([(16, 25), (20, 25), (20, 35), (16, 35)], "#FFFFFF"),
        "MakeSpace": ([(20, 25), (68, 25), (68, 41), (26, 41), (20, 35)], "#FFEDD5"),
        "VestibuleNE": ([(68, 21), (76, 21), (76, 41), (68, 41)], "#FFFFFF"),
        "Intake": ([(76, 21), (96, 21), (96, 31), (76, 31)], "#E0E7FF"),
        "CorrWestEgress": ([(0, 35), (18, 35), (18, 40), (0, 40)], "#FFFFFF"),
        "CorrDiagMain": ([(18, 35), (20, 35), (26, 41), (76, 41), (76, 46), (24, 46), (18, 40)], "#FFFFFF"),
        "Spiritual": ([(0, 40), (13, 40), (13, 62), (0, 62)], "#CCFBF1"),
        "Counseling": ([(13, 40), (18, 40), (24, 46), (24, 62), (13, 62)], "#FCE7F3"),
        "Clinical": ([(24, 46), (42, 46), (42, 62), (24, 62)], "#FEF9C3"),
        "Storage": ([(42, 46), (50, 46), (50, 62), (42, 62)], "#F1F5F9"),
        "Library": ([(50, 46), (66, 46), (66, 62), (50, 62)], "#FEF3C7"),
        "Security": ([(66, 46), (76, 46), (76, 62), (66, 62)], "#FEE2E2"),
        "Reception": ([(76, 31), (96, 31), (96, 62), (76, 62)], "#F0FDF4"),
    }

    areas = {k: shoelace_area(v[0]) for k, v in zone_polys.items()}
    total_area = sum(areas.values())
    assert abs(total_area - W_FT * H_FT) < 1e-6, f"Area mismatch: {total_area} != {W_FT * H_FT}"
    corridor_keys = ["CorrNS", "CorrUpperEW", "CorrWestN", "CorrWestEgress", "CorrDiagMain", "VestibuleNE"]
    corridor_total = sum(areas[k] for k in corridor_keys)
    room_total = total_area - corridor_total
    assert int(corridor_total) == 884, f"Expected 884 corridor sq ft, got {corridor_total}"
    assert int(room_total) == 5068, f"Expected 5068 room sq ft, got {room_total}"

    out: list[str] = []
    out.append(f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="{CANVAS_W}" height="{CANVAS_H}" font-family="'Segoe UI', 'Helvetica Neue', Arial, sans-serif">
  <defs>
    <pattern id="grid1ft" width="{SCALE}" height="{SCALE}" patternUnits="userSpaceOnUse">
      <path d="M {SCALE} 0 L 0 0 0 {SCALE}" fill="none" stroke="#CBD5E1" stroke-width="0.4" opacity="0.55"/>
    </pattern>
    <pattern id="grid4ft" width="{SCALE*4}" height="{SCALE*4}" patternUnits="userSpaceOnUse">
      <rect width="{SCALE*4}" height="{SCALE*4}" fill="url(#grid1ft)"/>
      <path d="M {SCALE*4} 0 L 0 0 0 {SCALE*4}" fill="none" stroke="#94A3B8" stroke-width="0.6" opacity="0.55"/>
    </pattern>
    <pattern id="nonslip" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="6" stroke="#0284C7" stroke-width="1.25" opacity="0.5"/>
    </pattern>
    <pattern id="decking" width="8" height="13" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="13" stroke="#92400E" stroke-width="0.8" opacity="0.3"/>
    </pattern>
  </defs>

  <!-- Drafting Sheet Background & Border -->
  <rect x="0" y="0" width="{CANVAS_W}" height="{CANVAS_H}" fill="#F8FAFC"/>
  <rect x="14" y="14" width="{CANVAS_W - 28}" height="{CANVAS_H - 28}" fill="none" stroke="#334155" stroke-width="1.6"/>
  <rect x="18" y="18" width="{CANVAS_W - 36}" height="{CANVAS_H - 36}" fill="none" stroke="#94A3B8" stroke-width="0.6"/>

  <!-- Top Header Strip -->
  <text x="{OX}" y="40" font-size="15.5" font-weight="800" fill="#0F172A" letter-spacing="0.4">SHANGRILA-VHP HEAD OFFICE — CONCEPTUAL FLOOR PLAN (v4.2)</text>
  <text x="{OX + 605}" y="40" font-size="9.5" fill="#475569">96' × 62' (5,952 ft² + 64 ft² Balcony)  •  Spiritual • Soundproof Therapy &amp; Staff Rest • Bins (17×) • FE (6×) • Issue #103</text>
''')

    # ── ROOM ZONE FILLS ─────────────────────────────────────────────────────
    out.append("  <!-- Room & Corridor Zone Fills (Exact Disjoint Polygons) -->")
    for zid, (poly, fill) in zone_polys.items():
        out.append(f'  <polygon id="zone-{zid}" points="{pts_str(poly)}" fill="{fill}"/>')

    # Exterior Balcony (4' x 16' = 64 sq ft east of Conference Room)
    out.append(f'''
  <!-- Exterior Balcony (4' x 16' = 64 sq ft) -->
  <rect x="{fx(96):.1f}" y="{fy(3):.1f}" width="{fw(BALC_W_FT):.1f}" height="{fw(16):.1f}" fill="#FEF3C7" stroke="#78350F" stroke-width="2.0"/>
  <rect x="{fx(96):.1f}" y="{fy(3):.1f}" width="{fw(BALC_W_FT):.1f}" height="{fw(16):.1f}" fill="url(#decking)"/>
  <line x1="{fx(99.85):.1f}" y1="{fy(3):.1f}" x2="{fx(99.85):.1f}" y2="{fy(19):.1f}" stroke="#78350F" stroke-width="1.15" stroke-dasharray="4,2"/>
  <text x="{fx(98):.1f}" y="{fy(11):.1f}" text-anchor="middle" font-size="7.6" font-weight="700" fill="#78350F" transform="rotate(-90,{fx(98):.1f},{fy(11):.1f})">BALCONY • 4' × 16' (64 ft²)</text>
''')

    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')

    # Secured Care Corridor Wayfinding Path
    out.append(f'''
  <!-- Secured Care Corridor Wayfinding Path (bypasses Make Space Hub!) -->
  <polyline points="{fx(75.5):.1f},{fy(43.5):.1f} {fx(25.0):.1f},{fy(43.5):.1f} {fx(18.0):.1f},{fy(36.5):.1f} {fx(18.0):.1f},{fy(32.5):.1f}"
            fill="none" stroke="#0284C7" stroke-width="1.3" stroke-dasharray="6,5" opacity="0.58"/>
  <rect x="{fx(50.0)-98:.1f}" y="{fy(43.5)-6.2:.1f}" width="196" height="12" rx="2" fill="#FFFFFF"/>
  <text x="{fx(50.0):.1f}" y="{fy(43.8):.1f}" text-anchor="middle" font-size="6.8" font-weight="700" fill="#0369A1" letter-spacing="0.2">◀ SECURED 5'-0" EAST–WEST CARE CORRIDOR</text>
  <rect x="{fx(22.1)-42:.1f}" y="{fy(40.8)-5.2:.1f}" width="84" height="10" rx="2" fill="#FFFFFF" transform="rotate(45,{fx(22.1):.1f},{fy(40.8):.1f})"/>
  <text x="{fx(22.1):.1f}" y="{fy(41.0):.1f}" text-anchor="middle" font-size="5.9" font-weight="700" fill="#0369A1" transform="rotate(45,{fx(22.1):.1f},{fy(41.0):.1f})">5' DIAGONAL CARE HALL</text>
  <text x="{fx(26.0):.1f}" y="{fy(11.5):.1f}" text-anchor="middle" font-size="6.6" fill="#64748B" font-weight="600" transform="rotate(-90,{fx(26.0):.1f},{fy(11.5):.1f})">4' CLEAR CORRIDOR</text>
  <text x="{fx(41.5):.1f}" y="{fy(23.3):.1f}" text-anchor="middle" font-size="6.6" fill="#64748B" font-weight="600">4' UPPER EAST–WEST HALLWAY</text>
  <text x="{fx(11.6):.1f}" y="{fy(37.8):.1f}" text-anchor="middle" font-size="6.2" fill="#991B1B" font-weight="700">◀ 5' EGRESS TO WEST EXIT</text>
  <text x="{fx(72.0):.1f}" y="{fy(31.5):.1f}" text-anchor="middle" font-size="6.3" fill="#64748B" font-weight="600" transform="rotate(-90,{fx(72.0):.1f},{fy(31.5):.1f})">SECURED NE VESTIBULE</text>
''')

    # Open floor wheelchair clearance circles
    out.append(wheelchair_clearance(12.8, 10.6))
    out.append(wheelchair_clearance(86.0, 52.2))

    # ── 1. GENDER-NEUTRAL WASHROOM & SHOWER SUITE (0..24, 0..21) ────────────
    out.append("\n  <!-- ═══ 1. GENDER-NEUTRAL WASHROOM & SHOWER SUITE (504 sq ft) ═══ -->")
    for i, sy in enumerate([1.8, 5.6, 9.4], start=1):
        out.append(f'  <rect x="{fx(0):.1f}" y="{fy(sy):.1f}" width="{fw(5.4):.1f}" height="{fw(3.8):.1f}" fill="#F0F9FF" stroke="#334155" stroke-width="1.4"/>')
        out.append(f'  <rect x="{fx(0.35):.1f}" y="{fy(sy+1.15):.1f}" width="{fw(0.75):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
        out.append(f'  <ellipse cx="{fx(1.85):.1f}" cy="{fy(sy+1.9):.1f}" rx="{fw(0.8):.1f}" ry="{fw(0.58):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
        out.append(f'  <line x1="{fx(0.5):.1f}" y1="{fy(sy+0.35):.1f}" x2="{fx(3.0):.1f}" y2="{fy(sy+0.35):.1f}" stroke="#0284C7" stroke-width="2.0" stroke-linecap="round"/>')
        out.append(wall_opening(5.4, sy + 1.5, 5.4, sy + 3.4, "#F0F9FF"))
        out.append(door_swing(5.4, sy + 1.5, 1.9, 180, 90, "#334155"))
        out.append(f'  <text x="{fx(3.6):.1f}" y="{fy(sy+0.9):.1f}" text-anchor="middle" font-size="6.0" fill="#334155" font-weight="600">Stall {i}</text>')

    out.append(f'  <rect x="{fx(7.0):.1f}" y="{fy(0.2):.1f}" width="{fw(10.0):.1f}" height="{fw(2.0):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
    for sx in [8.7, 12.0, 15.3]:
        out.append(f'  <ellipse cx="{fx(sx):.1f}" cy="{fy(1.2):.1f}" rx="{fw(0.85):.1f}" ry="{fw(0.6):.1f}" fill="#E0F2FE" stroke="#0369A1" stroke-width="1.1"/>')
        out.append(f'  <circle cx="{fx(sx):.1f}" cy="{fy(0.6):.1f}" r="1.9" fill="#334155"/>')
    out.append(f'  <text x="{fx(12.0):.1f}" y="{fy(3.1):.1f}" text-anchor="middle" font-size="6.5" fill="#0369A1" font-weight="600">3 Vanity Sinks</text>')
    for bx in [5.7, 17.3]:
        out.append(f'  <rect x="{fx(bx):.1f}" y="{fy(0.4):.1f}" width="{fw(1.0):.1f}" height="{fw(1.2):.1f}" rx="2" fill="#E2E8F0" stroke="#334155" stroke-width="1.05"/>')
        out.append(f'  <text x="{fx(bx+0.5):.1f}" y="{fy(1.15):.1f}" text-anchor="middle" font-size="5.0" fill="#1E293B" font-weight="700">BIN</text>')

    out.append(f'  <rect x="{fx(19.6):.1f}" y="{fy(0.4):.1f}" width="{fw(3.8):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.15"/>')
    out.append(f'  <rect x="{fx(19.9):.1f}" y="{fy(0.7):.1f}" width="{fw(3.2):.1f}" height="{fw(1.3):.1f}" rx="2" fill="#FFFBEB" stroke="#B45309" stroke-width="0.7"/>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.15):.1f}" text-anchor="middle" font-size="6.0" fill="#92400E" font-weight="700">Diaper Changing</text>')
    out.append(f'  <text x="{fx(21.5):.1f}" y="{fy(3.85):.1f}" text-anchor="middle" font-size="5.6" fill="#92400E">Station</text>')

    for idx, shx in enumerate([0.5, 6.5], start=1):
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(14.3):.1f}" width="{fw(4.5):.1f}" height="{fw(1.5):.1f}" fill="url(#nonslip)" stroke="#0284C7" stroke-width="0.85" stroke-dasharray="3,2"/>')
        out.append(f'  <rect x="{fx(shx):.1f}" y="{fy(15.8):.1f}" width="{fw(4.5):.1f}" height="{fw(4.7):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.6"/>')
        out.append(f'  <line x1="{fx(shx):.1f}" y1="{fy(15.8):.1f}" x2="{fx(shx+4.5):.1f}" y2="{fy(20.5):.1f}" stroke="#7DD3FC" stroke-width="0.8"/>')
        out.append(f'  <line x1="{fx(shx+4.5):.1f}" y1="{fy(15.8):.1f}" x2="{fx(shx):.1f}" y2="{fy(20.5):.1f}" stroke="#7DD3FC" stroke-width="0.8"/>')
        out.append(f'  <circle cx="{fx(shx+2.25):.1f}" cy="{fy(18.15):.1f}" r="3.8" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.1"/>')
        out.append(f'  <line x1="{fx(shx+0.35):.1f}" y1="{fy(16.7):.1f}" x2="{fx(shx+0.35):.1f}" y2="{fy(19.6):.1f}" stroke="#0284C7" stroke-width="2.3" stroke-linecap="round"/>')
        out.append(f'  <text x="{fx(shx+2.25):.1f}" y="{fy(16.95):.1f}" text-anchor="middle" font-size="6.4" font-weight="700" fill="#0369A1">Shower {idx}</text>')
    out.append(f'  <text x="{fx(5.75):.1f}" y="{fy(13.9):.1f}" text-anchor="middle" font-size="5.8" fill="#0369A1" font-weight="600">Non-slip entry • 1.5\' gap</text>')

    out.append(f'  <rect x="{fx(13.2):.1f}" y="{fy(19.1):.1f}" width="{fw(6.2):.1f}" height="{fw(1.45):.1f}" rx="3" fill="#E2E8F0" stroke="#334155" stroke-width="1.25"/>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(20.05):.1f}" text-anchor="middle" font-size="5.5" font-weight="700" fill="#1E293B">Accessible Bench</text>')
    out.append(f'  <text x="{fx(16.3):.1f}" y="{fy(18.65):.1f}" text-anchor="middle" font-size="5.3" fill="#475569">(Wall-Mounted)</text>')
    out.append(plant(12.1, 19.75, 0.65))
    out.append(plant(20.7, 19.75, 0.65))

    out.append(f'  <polyline points="{fx(24):.1f},{fy(5.5):.1f} {fx(19.5):.1f},{fy(5.5):.1f} {fx(19.5):.1f},{fy(12.6):.1f}" fill="none" stroke="#334155" stroke-width="3.2" stroke-linejoin="miter"/>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(11.6):.1f}" text-anchor="middle" font-size="5.9" fill="#334155" font-weight="700">Privacy</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(12.35):.1f}" text-anchor="middle" font-size="5.9" fill="#334155" font-weight="700">Baffle</text>')
    out.append(f'  <text x="{fx(21.75):.1f}" y="{fy(13.9):.1f}" text-anchor="middle" font-size="6.8" fill="#475569">↓ Entry</text>')

    out.append(room_label(12.6, 5.8, ["GENDER-NEUTRAL WASHROOM", "& SHOWER SUITE"], "24' × 21' • 504 ft²", "NO URINALS • GRAB BARS", "#E0F2FE", font_size=8.4))

    # ── 2. KITCHENETTE & DINING LOUNGE (28..42, 0..21 = 294 ft²) ────────────
    out.append("\n  <!-- ═══ 2. KITCHENETTE & DINING LOUNGE (294 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(28.2):.1f}" y="{fy(1.4):.1f}" width="{fw(2.2):.1f}" height="{fw(13.5):.1f}" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
    out.append(f'  <rect x="{fx(28.3):.1f}" y="{fy(1.5):.1f}" width="{fw(2.0):.1f}" height="{fw(2.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.05"/>')
    out.append(f'  <text x="{fx(29.3):.1f}" y="{fy(2.95):.1f}" text-anchor="middle" font-size="5.5" font-weight="700" fill="#1E293B">Fridge</text>')
    out.append(f'  <rect x="{fx(28.5):.1f}" y="{fy(6.8):.1f}" width="{fw(1.4):.1f}" height="{fw(1.2):.1f}" rx="1.8" fill="#E0F2FE" stroke="#0369A1" stroke-width="0.95"/>')
    out.append(f'  <rect x="{fx(28.5):.1f}" y="{fy(8.2):.1f}" width="{fw(1.4):.1f}" height="{fw(1.2):.1f}" rx="1.8" fill="#E0F2FE" stroke="#0369A1" stroke-width="0.95"/>')
    out.append(f'  <text x="{fx(29.3):.1f}" y="{fy(12.2):.1f}" text-anchor="middle" font-size="5.4" fill="#475569" transform="rotate(-90,{fx(29.3):.1f},{fy(12.2):.1f})">Soup / Coffee</text>')
    out.append(round_table_with_chairs(35.8, 5.4, 1.7, 4, 45))
    out.append(round_table_with_chairs(37.6, 12.2, 1.7, 4, 45))
    out.append(plant(40.2, 1.8, 0.72))
    out.append(plant(26.1, 22.9, 0.95))
    out.append(f'  <text x="{fx(26.1):.1f}" y="{fy(20.15):.1f}" text-anchor="middle" font-size="5.3" fill="#166534" font-weight="700">Biophilic Plant</text>')
    out.append(room_label(35.2, 17.6, ["KITCHENETTE &", "DINING"], "14' × 21' • 294 ft²", "", "#FFF7ED", font_size=8.1))

    # ── 3. STAFF REST / NAP ROOM — BUNK BEDS (42..54, 0..21 = 252 ft²) ──────
    out.append("\n  <!-- ═══ 3. STAFF REST / NAP ROOM (252 sq ft — 2 Bunk Beds / 4 Berths, Soundproof STC) ═══ -->")
    # Inner acoustic insulation lining (matching Soundproof Therapy & Chaplaincy)
    staff_rest_acoustic = [(42.45, 0.45), (53.55, 0.45), (53.55, 20.55), (42.45, 20.55)]
    out.append(f'  <polygon points="{pts_str(staff_rest_acoustic)}" fill="none" stroke="#BE185D" stroke-width="1.5" stroke-dasharray="5,3"/>')
    # 2 Bunk Beds (each 3.4' x 6.6', 2 berths each = 4 berths) with privacy curtains
    out.append(bunk_bed(42.8, 2.0, 3.4, 6.6, "Bunk 1"))
    out.append(bunk_bed(49.4, 2.0, 3.4, 6.6, "Bunk 2"))
    # Small bedside nightstand between bunks
    out.append(f'  <rect x="{fx(47.1):.1f}" y="{fy(2.2):.1f}" width="{fw(1.5):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FAF5FF" stroke="#7E22CE" stroke-width="1.0"/>')
    out.append(f'  <circle cx="{fx(47.85):.1f}" cy="{fy(2.95):.1f}" r="2.8" fill="#FDE68A" stroke="#92400E" stroke-width="0.7"/>')
    # Personal Staff Lockers along SW wall (4 compartments, shifted inside acoustic liner)
    out.append(f'  <rect x="{fx(42.65):.1f}" y="{fy(12.2):.1f}" width="{fw(1.8):.1f}" height="{fw(7.6):.1f}" fill="#E9D5FF" stroke="#6B21A8" stroke-width="1.2"/>')
    for ly in [14.1, 16.0, 17.9]:
        out.append(f'  <line x1="{fx(42.65):.1f}" y1="{fy(ly):.1f}" x2="{fx(44.45):.1f}" y2="{fy(ly):.1f}" stroke="#6B21A8" stroke-width="0.8"/>')
    out.append(f'  <text x="{fx(43.55):.1f}" y="{fy(16.0):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#581C87" transform="rotate(-90,{fx(43.55):.1f},{fy(16.0):.1f})">4 Staff Lockers</text>')
    # Quiet chair / blanket rack on east wall
    out.append(armchair(51.8, 16.2, "W", "#F3E8FF", "#6B21A8", "#D8B4FE"))
    out.append(room_label(48.0, 11.8, ["STAFF REST /", "NAP ROOM"], "12' × 21' • 252 ft²", "2 BUNKS • SOUNDPROOF", "#F3E8FF", badge_color="#9D174D", font_size=8.3))

    # ── 4. CORE STAFF OPERATIONS SUITE (54..72, 0..21 = 378 ft² — 7 DESKS!) ─
    out.append("\n  <!-- ═══ 4. CORE STAFF OPERATIONS SUITE (378 sq ft — 7 DEDICATED WORKSTATIONS) ═══ -->")
    for idx, dy in enumerate([2.2, 6.4, 10.6, 14.8], start=1):
        out.append(staff_desk_vertical(54.4, dy, 2.8, 3.4, "W", f"D{idx}"))
    for idx, dy in enumerate([2.8, 7.6, 12.4], start=5):
        out.append(staff_desk_vertical(68.8, dy, 2.8, 3.4, "E", f"D{idx}"))
    out.append(f'  <rect x="{fx(69.6):.1f}" y="{fy(17.1):.1f}" width="{fw(2.0):.1f}" height="{fw(3.3):.1f}" rx="2" fill="#E2E8F0" stroke="#1E3A8A" stroke-width="1.05"/>')
    out.append(f'  <text x="{fx(70.6):.1f}" y="{fy(18.75):.1f}" text-anchor="middle" font-size="5.1" fill="#1E3A8A" font-weight="600" transform="rotate(-90,{fx(70.6):.1f},{fy(18.75):.1f})">Print/Ref</text>')
    out.append(room_label(63.0, 10.5, ["CORE STAFF", "OPS SUITE"], "18' × 21' • 378 ft²", "7 DEDICATED DESKS (D1–D7)", "#DBEAFE", badge_color="#1E3A8A", font_size=8.6))

    # ── 5. CONFERENCE & PRESENTATION ROOM (72..96, 0..21 = 504 ft²) ─────────
    out.append("\n  <!-- ═══ 5. CONFERENCE & PRESENTATION ROOM (504 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(76.5):.1f}" y="{fy(0.35):.1f}" width="{fw(13.5):.1f}" height="{fw(0.65):.1f}" fill="#EAB308" stroke="#713F12" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(83.25):.1f}" y="{fy(1.8):.1f}" text-anchor="middle" font-size="6.8" font-weight="700" fill="#713F12">PROJECTOR SCREEN</text>')
    out.append(f'  <rect x="{fx(77.8):.1f}" y="{fy(2.45):.1f}" width="{fw(10.8):.1f}" height="{fw(2.0):.1f}" rx="9" fill="none" stroke="#6366F1" stroke-width="0.9" stroke-dasharray="4,3"/>')
    out.append(f'  <text x="{fx(83.2):.1f}" y="{fy(3.75):.1f}" text-anchor="middle" font-size="6.4" font-weight="600" fill="#4338CA">Presenter Zone</text>')
    out.append(f'  <rect x="{fx(78.2):.1f}" y="{fy(7.1):.1f}" width="{fw(9.6):.1f}" height="{fw(7.6):.1f}" rx="4" fill="#FFFFFF" stroke="#312E81" stroke-width="1.5"/>')
    out.append(f'  <rect x="{fx(78.8):.1f}" y="{fy(7.7):.1f}" width="{fw(8.4):.1f}" height="{fw(6.4):.1f}" rx="3" fill="#EEF2FF" stroke="#818CF8" stroke-width="0.8"/>')
    for cy in [8.8, 12.6]:
        out.append(chair(77.1, cy, "E", 1.25, 1.05))
        out.append(chair(88.9, cy, "W", 1.25, 1.05))
    for cx in [81.0, 85.0]:
        out.append(chair(cx, 6.0, "S", 1.25, 1.05))
        out.append(chair(cx, 15.8, "N", 1.25, 1.05))
    out.append(f'  <text x="{fx(83.0):.1f}" y="{fy(10.5):.1f}" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1E1B4B">CONFERENCE &amp;</text>')
    out.append(f'  <text x="{fx(83.0):.1f}" y="{fy(11.6):.1f}" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1E1B4B">PRESENTATION</text>')
    out.append(f'  <text x="{fx(83.0):.1f}" y="{fy(12.75):.1f}" text-anchor="middle" font-size="7.0" fill="#4338CA">24\' × 21\' • 504 ft²</text>')
    out.append(f'  <rect x="{fx(79.2):.1f}" y="{fy(18.2):.1f}" width="{fw(13.8):.1f}" height="{fw(2.2):.1f}" fill="#C7D2FE" stroke="#312E81" stroke-width="1.25"/>')
    for lx in [81.6, 86.1, 90.6]:
        out.append(f'  <rect x="{fx(lx-0.85):.1f}" y="{fy(18.7):.1f}" width="{fw(1.7):.1f}" height="{fw(1.15):.1f}" rx="1.5" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.0"/>')
        out.append(f'  <rect x="{fx(lx-0.7):.1f}" y="{fy(18.82):.1f}" width="{fw(1.4):.1f}" height="{fw(0.65):.1f}" fill="#38BDF8" stroke="#0284C7" stroke-width="0.55"/>')
    out.append(f'  <text x="{fx(86.1):.1f}" y="{fy(17.7):.1f}" text-anchor="middle" font-size="6.2" font-weight="700" fill="#312E81">3-Station Laptop Bar (Dec 1 Layout)</text>')
    out.append(plant(73.6, 1.8, 0.72))
    out.append(f'  <text x="{fx(94.7):.1f}" y="{fy(10.5):.1f}" text-anchor="middle" font-size="6.2" fill="#4338CA" font-weight="600" transform="rotate(-90,{fx(94.7):.1f},{fy(10.5):.1f})">Sliding Glass →</text>')

    # ── 6. NURSING / BREASTFEEDING & FAMILY ROOM (0..16, 21..35 = 224 ft²) ──
    out.append("\n  <!-- ═══ 6. NURSING / BREASTFEEDING & FAMILY ROOM (224 sq ft) ═══ -->")
    out.append(armchair(3.4, 25.0, "W"))
    out.append(armchair(3.4, 29.4, "W"))
    out.append(f'  <circle cx="{fx(3.4):.1f}" cy="{fy(27.2):.1f}" r="{fw(0.7):.1f}" fill="#FFFFFF" stroke="#166534" stroke-width="1.15"/>')
    out.append(f'  <text x="{fx(3.7):.1f}" y="{fy(32.1):.1f}" text-anchor="middle" font-size="5.9" fill="#166534" font-weight="600">2 Chairs + Side Table</text>')
    out.append(f'  <rect x="{fx(9.2):.1f}" y="{fy(21.4):.1f}" width="{fw(4.8):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FEF3C7" stroke="#92400E" stroke-width="1.2"/>')
    out.append(f'  <text x="{fx(11.6):.1f}" y="{fy(22.6):.1f}" text-anchor="middle" font-size="6.0" fill="#92400E" font-weight="700">Changing Table</text>')
    out.append(plant(1.2, 22.3, 0.65))
    out.append(room_label(10.6, 28.0, ["NURSING &", "FAMILY ROOM"], "16' × 14' • 224 ft²", "PRIVATE DIRECT ACCESS", "#DCFCE7", badge_color="#166534", font_size=8.6))

    # ── 7. MAKE SPACE COLLABORATION HUB (750 ft² — 16 GUEST SEATS A–D) ──────
    out.append("\n  <!-- ═══ 7. MAKE SPACE COLLABORATION HUB (750 sq ft — 16 Guest Seats) ═══ -->")
    for (px, py, plbl) in [(22.6, 27.6, "Guest Pod A (4)"), (33.0, 27.6, "Guest Pod B (4)"), (28.6, 35.8, "Guest Pod C (4)"), (39.0, 35.8, "Guest Pod D (4)")]:
        out.append(f'  <rect x="{fx(px):.1f}" y="{fy(py):.1f}" width="{fw(6.6):.1f}" height="{fw(2.4):.1f}" rx="3" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
        out.append(chair(px + 1.6, py - 0.9, "S", 1.25, 1.05)); out.append(chair(px + 5.0, py - 0.9, "S", 1.25, 1.05))
        out.append(chair(px + 1.6, py + 3.3, "N", 1.25, 1.05)); out.append(chair(px + 5.0, py + 3.3, "N", 1.25, 1.05))
        out.append(f'  <text x="{fx(px+3.3):.1f}" y="{fy(py+1.48):.1f}" text-anchor="middle" font-size="6.0" fill="#334155" font-weight="600">{plbl}</text>')

    out.append(f'  <rect x="{fx(49.2):.1f}" y="{fy(27.0):.1f}" width="{fw(0.45):.1f}" height="{fw(10.0):.1f}" rx="1" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.25" stroke-dasharray="6,2"/>')
    out.append(f'  <text x="{fx(50.3):.1f}" y="{fy(32.0):.1f}" text-anchor="middle" font-size="5.8" fill="#475569" transform="rotate(-90,{fx(50.3):.1f},{fy(32.0):.1f})">Mobile Whiteboard</text>')

    out.append(sofa(64.0, 27.6, 2.6, 7.8, "E", "#FED7AA", "#9A3412", "#FDBA74"))
    out.append(f'  <rect x="{fx(59.8):.1f}" y="{fy(29.5):.1f}" width="{fw(2.0):.1f}" height="{fw(4.0):.1f}" rx="3" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    out.append(armchair(56.4, 29.7, "E", "#FFEDD5", "#9A3412", "#FDBA74"))
    out.append(armchair(56.4, 33.1, "E", "#FFEDD5", "#9A3412", "#FDBA74"))
    out.append(plant(66.2, 26.3, 0.68))

    out.append(room_label(57.8, 38.2, ["MAKE SPACE COLLABORATION HUB"], "750 ft² • 16 GUEST COWORKING SEATS", "OPEN-TEAM PODS • MAKE SPACE", "#FFEDD5", badge_color="#9A3412", font_size=8.4))

    # ── 8. SPIRITUAL & QUIET REFLECTION ROOM (0..13, 40..62 = 286 ft²) ──────
    out.append("\n  <!-- ═══ 8. SPIRITUAL & QUIET REFLECTION ROOM (286 sq ft — Non-Occupational) ═══ -->")
    # 3 peaceful prayer / meditation mats (zero desks, zero screens!)
    out.append(prayer_mat(3.0, 44.0, 2.5, 4.6))
    out.append(prayer_mat(6.2, 44.0, 2.5, 4.6))
    out.append(prayer_mat(9.4, 44.0, 2.5, 4.6))
    out.append(f'  <text x="{fx(7.45):.1f}" y="{fy(49.7):.1f}" text-anchor="middle" font-size="5.6" font-weight="600" fill="#0F766E">Prayer / Meditation Mats</text>')
    # Quiet reflection bench along west daylight window
    out.append(f'  <rect x="{fx(0.4):.1f}" y="{fy(49.8):.1f}" width="{fw(1.6):.1f}" height="{fw(6.6):.1f}" rx="3" fill="#99F6E4" stroke="#0F766E" stroke-width="1.25"/>')
    out.append(f'  <text x="{fx(1.2):.1f}" y="{fy(53.1):.1f}" text-anchor="middle" font-size="5.4" font-weight="600" fill="#115E59" transform="rotate(-90,{fx(1.2):.1f},{fy(53.1):.1f})">Quiet Bench</text>')
    # Calm book / water alcove in SW corner
    out.append(f'  <rect x="{fx(0.5):.1f}" y="{fy(58.4):.1f}" width="{fw(3.0):.1f}" height="{fw(2.8):.1f}" rx="2" fill="#FFFFFF" stroke="#0F766E" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(2.0):.1f}" y="{fy(60.0):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#0F766E">Water/Texts</text>')
    out.append(plant(1.3, 41.4, 0.65))
    out.append(plant(11.5, 60.2, 0.7))
    out.append(room_label(6.9, 54.4, ["SPIRITUAL &", "REFLECTION ROOM"], "13' × 22' • 286 ft²", "QUIET • NON-OCCUPATIONAL", "#CCFBF1", badge_color="#0F766E", font_size=8.2))

    # ── 9. SOUNDPROOF THERAPY & CHAPLAINCY ROOM (224 ft² — DOUBLE WALL!) ────
    out.append("\n  <!-- ═══ 9. SOUNDPROOF THERAPY & CHAPLAINCY ROOM (224 sq ft — Acoustic) ═══ -->")
    # Inner acoustic insulation lining (visual double-wall callout!)
    acoustic_inner = [(13.45, 40.45), (17.8, 40.45), (23.55, 46.2), (23.55, 61.55), (13.45, 61.55)]
    out.append(f'  <polygon points="{pts_str(acoustic_inner)}" fill="none" stroke="#BE185D" stroke-width="1.5" stroke-dasharray="5,3"/>')
    # 2 plush facing armchairs for confidential therapist / pastor conversations
    out.append(armchair(16.2, 54.2, "E", "#FBCFE8", "#9D174D", "#F472B6"))
    out.append(armchair(20.8, 54.2, "W", "#FBCFE8", "#9D174D", "#F472B6"))
    out.append(f'  <circle cx="{fx(18.5):.1f}" cy="{fy(54.2):.1f}" r="{fw(0.75):.1f}" fill="#FFFFFF" stroke="#9D174D" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(18.5):.1f}" y="{fy(57.1):.1f}" text-anchor="middle" font-size="5.4" font-weight="600" fill="#9D174D">Therapist / Pastor</text>')
    out.append(f'  <text x="{fx(18.5):.1f}" y="{fy(58.0):.1f}" text-anchor="middle" font-size="5.3" fill="#9D174D">&amp; Confidential Seating</text>')
    out.append(plant(22.2, 60.2, 0.65))
    out.append(room_label(17.9, 48.2, ["SOUNDPROOF", "THERAPY &", "CHAPLAINCY"], "224 ft²", "STC ACOUSTIC WALLS", "#FCE7F3", badge_color="#9D174D", font_size=7.9))

    # ── 10. PRIVATE CLINICAL / ADMIN OFFICE (24..42, 46..62 = 288 ft² — 3 STAFF) ─
    out.append("\n  <!-- ═══ 10. PRIVATE CLINICAL / ADMIN OFFICE (288 sq ft — 3 STAFF S1–S3) ═══ -->")
    out.append(staff_desk_vertical(24.4, 52.0, 2.7, 3.8, "W", "S1", "#FDE047", "#854D0E"))
    out.append(staff_desk_horizontal(31.2, 50.6, 4.8, 2.3, "S", "S2 Desk"))
    out.append(staff_desk_horizontal(31.2, 57.2, 4.8, 2.3, "N", "S3 Desk"))
    out.append(f'  <rect x="{fx(39.8):.1f}" y="{fy(48.6):.1f}" width="{fw(1.6):.1f}" height="{fw(7.5):.1f}" fill="#E2E8F0" stroke="#854D0E" stroke-width="1.05"/>')
    out.append(f'  <text x="{fx(40.6):.1f}" y="{fy(52.35):.1f}" text-anchor="middle" font-size="5.4" fill="#854D0E" font-weight="600" transform="rotate(-90,{fx(40.6):.1f},{fy(52.35):.1f})">Files/Books</text>')
    out.append(room_label(33.2, 47.9, ["CLINICAL / ADMIN (3 STAFF)"], "18' × 16' • 288 ft² • S1–S3", "", "#FEF9C3", font_size=7.6))

    # ── 11. STORAGE, FILING & MECHANICAL (42..50, 46..62 = 128 ft²) ─────────
    out.append("\n  <!-- ═══ 11. STORAGE, FILING & MECHANICAL (128 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(42.35):.1f}" y="{fy(49.2):.1f}" width="{fw(1.4):.1f}" height="{fw(8.0):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(43.05):.1f}" y="{fy(53.2):.1f}" text-anchor="middle" font-size="5.6" fill="#1E293B" transform="rotate(-90,{fx(43.05):.1f},{fy(53.2):.1f})">Filing</text>')
    out.append(f'  <rect x="{fx(42.5):.1f}" y="{fy(60.0):.1f}" width="{fw(7.0):.1f}" height="{fw(1.5):.1f}" fill="#CBD5E1" stroke="#334155" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(46.0):.1f}" y="{fy(61.0):.1f}" text-anchor="middle" font-size="5.5" fill="#1E293B">Supply / Mech</text>')
    out.append(room_label(46.6, 53.5, ["STORAGE", "& FILING"], "8' × 16'", "128 ft²", "#F1F5F9", badge_color="#475569", font_size=7.8))

    # ── 12. RESOURCE LIBRARY & TRAINING NOOK (50..66, 46..62 = 256 ft²) ─────
    out.append("\n  <!-- ═══ 12. RESOURCE LIBRARY & TRAINING NOOK (256 sq ft) ═══ -->")
    out.append(f'  <rect x="{fx(50.3):.1f}" y="{fy(48.0):.1f}" width="{fw(1.25):.1f}" height="{fw(10.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(50.9):.1f}" y="{fy(53.25):.1f}" text-anchor="middle" font-size="5.5" fill="#1E293B" transform="rotate(-90,{fx(50.9):.1f},{fy(53.25):.1f})">Shelving</text>')
    out.append(f'  <rect x="{fx(64.45):.1f}" y="{fy(48.0):.1f}" width="{fw(1.25):.1f}" height="{fw(10.5):.1f}" fill="#E2E8F0" stroke="#334155" stroke-width="1.1"/>')
    out.append(f'  <text x="{fx(65.05):.1f}" y="{fy(53.25):.1f}" text-anchor="middle" font-size="5.5" fill="#1E293B" transform="rotate(-90,{fx(65.05):.1f},{fy(53.25):.1f})">Shelving</text>')
    for sx in [52.6, 58.6]:
        out.append(f'  <rect x="{fx(sx):.1f}" y="{fy(53.0):.1f}" width="{fw(4.6):.1f}" height="{fw(2.4):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.3"/>')
        out.append(chair(sx + 1.15, 52.1, "S", 1.25, 1.05)); out.append(chair(sx + 3.45, 52.1, "S", 1.25, 1.05))
        out.append(chair(sx + 1.15, 56.3, "N", 1.25, 1.05)); out.append(chair(sx + 3.45, 56.3, "N", 1.25, 1.05))
    out.append(room_label(58.0, 48.8, ["RESOURCE LIBRARY &", "TRAINING NOOK"], "16' × 16' • 256 ft²", "", "#FEF3C7", font_size=8.2))

    # ── 13. SECURITY OFFICE (66..76, 46..62 = 160 ft² — 2 GUARDS) ───────────
    out.append("\n  <!-- ═══ 13. SECURITY OFFICE (160 sq ft — 2 Guards, 3 Monitors) ═══ -->")
    out.append(f'  <rect x="{fx(72.4):.1f}" y="{fy(48.8):.1f}" width="{fw(2.8):.1f}" height="{fw(8.8):.1f}" rx="2" fill="#FFFFFF" stroke="#991B1B" stroke-width="1.4"/>')
    for my in [50.3, 53.2, 56.1]:
        out.append(f'  <rect x="{fx(74.2):.1f}" y="{fy(my-0.9):.1f}" width="{fw(0.45):.1f}" height="{fw(1.8):.1f}" rx="1" fill="#0F172A" stroke="#DC2626" stroke-width="0.6"/>')
        out.append(f'  <line x1="{fx(74.05):.1f}" y1="{fy(my-0.75):.1f}" x2="{fx(74.05):.1f}" y2="{fy(my+0.75):.1f}" stroke="#38BDF8" stroke-width="1.25"/>')
    out.append(f'  <text x="{fx(73.2):.1f}" y="{fy(53.2):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#7F1D1D" transform="rotate(-90,{fx(73.2):.1f},{fy(53.2):.1f})">3 MONITORS</text>')
    out.append(chair(70.6, 51.0, "E", 1.45, 1.25, "#FCA5A5"))
    out.append(chair(70.6, 55.4, "E", 1.45, 1.25, "#FCA5A5"))
    out.append(f'  <text x="{fx(68.0):.1f}" y="{fy(53.2):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#991B1B" transform="rotate(-90,{fx(68.0):.1f},{fy(53.2):.1f})">2 Security Guards</text>')
    out.append(room_label(71.0, 59.9, ["SECURITY OFFICE"], "10' × 16' • 160 ft²", "", "#FEE2E2", badge_color="#991B1B", font_size=7.9))

    # ── 14. PRIVATE INTAKE / HUDDLE ROOM (76..96, 21..31 = 200 ft²) ─────────
    out.append("\n  <!-- ═══ 14. PRIVATE INTAKE / HUDDLE ROOM (200 sq ft) ═══ -->")
    out.append(round_table_with_chairs(88.0, 26.2, 1.7, 4, 45))
    out.append(room_label(81.5, 25.8, ["INTAKE /", "HUDDLE"], "20' × 10' • 200 ft²", "", "#E0E7FF", font_size=8.3))

    # ── 15. RECEPTION, EXTENDED WAITING & GLASS THERMAL AIRLOCK (620 ft²) ───
    out.append("\n  <!-- ═══ 15. RECEPTION, EXTENDED WAITING & THERMAL AIRLOCK (620 sq ft) ═══ -->")
    out.append(f'  <path d="M {fx(79.2):.1f} {fy(43.2):.1f} Q {fx(83.2):.1f} {fy(47.4):.1f} {fx(87.2):.1f} {fy(43.2):.1f} L {fx(86.0):.1f} {fy(42.2):.1f} Q {fx(83.2):.1f} {fy(45.4):.1f} {fx(80.4):.1f} {fy(42.2):.1f} Z" fill="#FFFFFF" stroke="#166534" stroke-width="1.6"/>')
    out.append(chair(83.2, 41.7, "S", 1.3, 1.1, "#86EFAC"))
    out.append(f'  <text x="{fx(83.2):.1f}" y="{fy(44.5):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#166534">Reception (1)</text>')
    out.append(sofa(78.2, 32.6, 8.2, 2.3, "N", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <rect x="{fx(80.3):.1f}" y="{fy(35.8):.1f}" width="{fw(4.0):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.05"/>')
    out.append(sofa(92.6, 40.0, 2.5, 9.2, "E", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <rect x="{fx(89.8):.1f}" y="{fy(42.4):.1f}" width="{fw(1.8):.1f}" height="{fw(4.4):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.05"/>')
    out.append(armchair(93.5, 51.6, "W", "#DCFCE7", "#166534", "#86EFAC"))
    out.append(f'  <text x="{fx(90.6):.1f}" y="{fy(38.4):.1f}" text-anchor="middle" font-size="6.2" font-weight="700" fill="#166534">EXTENDED</text>')
    out.append(f'  <text x="{fx(90.6):.1f}" y="{fy(39.3):.1f}" text-anchor="middle" font-size="6.2" font-weight="700" fill="#166534">WAITING AREA</text>')
    out.append(plant(78.2, 59.8, 0.8))
    out.append(plant(93.5, 59.8, 0.8))
    out.append(room_label(83.2, 39.2, ["RECEPTION &", "WAITING LOBBY"], "20' × 31' • 620 ft²", "", "#F0FDF4", font_size=8.5))
    out.append(f'  <text x="{fx(77.2):.1f}" y="{fy(53.4):.1f}" text-anchor="middle" font-size="5.3" font-weight="700" fill="#991B1B" transform="rotate(-90,{fx(77.2):.1f},{fy(53.4):.1f})">Observation Glass</text>')

    # Glass Thermal Airlock Vestibule (10' x 5')
    out.append(f'  <rect x="{fx(81.0):.1f}" y="{fy(57.0):.1f}" width="{fw(10.0):.1f}" height="{fw(5.0):.1f}" fill="#E0F2FE" fill-opacity="0.55" stroke="#0284C7" stroke-width="1.7" stroke-dasharray="6,3"/>')
    out.append(f'  <rect x="{fx(86.0)-37:.1f}" y="{fy(58.85)-6.5:.1f}" width="74" height="20" rx="3" fill="#FFFFFF" fill-opacity="0.92"/>')
    out.append(f'  <text x="{fx(86.0):.1f}" y="{fy(59.15):.1f}" text-anchor="middle" font-size="5.6" font-weight="800" fill="#0369A1">THERMAL AIRLOCK</text>')
    out.append(f'  <text x="{fx(86.0):.1f}" y="{fy(60.05):.1f}" text-anchor="middle" font-size="5.0" font-weight="600" fill="#0369A1">10\' × 5\' Glass Vestibule</text>')

    # ── INTERIOR WALLS ──────────────────────────────────────────────────────
    out.append("\n  <!-- Interior Partition Walls -->")
    interior_walls = [
        # Top tier dividers
        (24, 0, 24, 21),
        (0, 21, 24, 21),
        (28, 0, 28, 21),
        (28, 21, 96, 21),
        (42, 0, 42, 21),
        (54, 0, 54, 21),
        (72, 0, 72, 21),
        # Nursing room
        (16, 21, 16, 35),
        (0, 35, 16, 35),
        # Make Space Hub enclosed chamfered SW
        (20, 25, 68, 25),
        (68, 25, 68, 41),
        (26, 41, 68, 41),
        (20, 35, 26, 41),
        (20, 25, 20, 35),
        # Bottom tier: Spiritual | Counseling (Soundproof!) | Clinical | Storage | Library | Security
        (0, 40, 18, 40),
        (18, 40, 24, 46),
        (13, 40, 13, 62),
        (24, 46, 24, 62),
        (24, 46, 76, 46),
        (42, 46, 42, 62),
        (50, 46, 50, 62),
        (66, 46, 66, 62),
        # NE Vestibule / Intake / Reception security wall
        (68, 21, 68, 25),
        (76, 21, 76, 62),
        (76, 31, 96, 31),
    ]
    for x1, y1, x2, y2 in interior_walls:
        out.append(f'  <line x1="{fx(x1):.1f}" y1="{fy(y1):.1f}" x2="{fx(x2):.1f}" y2="{fy(y2):.1f}" stroke="#334155" stroke-width="2.9" stroke-linecap="square"/>')

    # Observation glass window in Security Office east wall
    out.append(window_seg(76, 48.2, 76, 59.2, "#DC2626", "#FEE2E2"))

    # ── EXTERIOR WALLS ──────────────────────────────────────────────────────
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="none" stroke="#0F172A" stroke-width="4.8" stroke-linejoin="miter"/>')

    # ── DOORS & OPENINGS ────────────────────────────────────────────────────
    out.append("\n  <!-- Interior Doors, Keycard Door & Thermal Airlock Double Doors -->")
    # Washroom main door
    out.append(wall_opening(24, 7.2, 24, 10.2, "#E0F2FE"))
    out.append(door_swing(24, 7.2, 3.0, 180, 90))
    # Nursing room private door
    out.append(wall_opening(16, 30.8, 16, 33.8, "#DCFCE7"))
    out.append(door_swing(16, 33.8, 3.0, 180, 270))
    # Spiritual Room quiet door
    out.append(wall_opening(8.2, 40, 11.2, 40, "#CCFBF1"))
    out.append(door_swing(11.2, 40, 3.0, 90, 180, "#0F766E"))
    # Soundproof Therapy & Chaplaincy STC door
    out.append(wall_opening(14.0, 40, 17.0, 40, "#FCE7F3"))
    out.append(door_swing(14.0, 40, 3.0, 90, 0, "#9D174D", "#BE185D"))
    # Kitchenette wide opening
    out.append(wall_opening(33.0, 21, 37.5, 21, "#FFF7ED"))
    # Staff Rest / Nap Room quiet acoustic STC door
    out.append(wall_opening(46.8, 21, 49.8, 21, "#F3E8FF"))
    out.append(door_swing(46.8, 21, 3.0, 270, 0, "#9D174D", "#BE185D"))
    # Core Staff Ops door
    out.append(wall_opening(61.5, 21, 64.5, 21, "#DBEAFE"))
    out.append(door_swing(61.5, 21, 3.0, 270, 0))
    # Conference Room door into NE Vestibule
    out.append(wall_opening(72.5, 21, 75.5, 21, "#EEF2FF"))
    out.append(door_swing(72.5, 21, 3.0, 270, 0))
    # Make Space Hub openings
    out.append(wall_opening(35.0, 25, 40.0, 25, "#FFEDD5"))
    out.append(wall_opening(56.0, 41, 61.0, 41, "#FFEDD5"))
    # Clinical / Admin door (off secured E-W care corridor!)
    out.append(wall_opening(25.8, 46, 28.8, 46, "#FEF9C3"))
    out.append(door_swing(25.8, 46, 3.0, 90, 0))
    # Storage door
    out.append(wall_opening(44.6, 46, 47.4, 46, "#F1F5F9"))
    out.append(door_swing(44.6, 46, 2.8, 90, 0))
    # Resource Library wide opening
    out.append(wall_opening(55.5, 46, 60.5, 46, "#FEF3C7"))
    # Security Office staff door
    out.append(wall_opening(67.8, 46, 70.8, 46, "#FEE2E2"))
    out.append(door_swing(67.8, 46, 3.0, 90, 0))
    # Intake / Huddle Room door from NE Vestibule
    out.append(wall_opening(76, 26.2, 76, 29.2, "#E0E7FF"))
    out.append(door_swing(76, 29.2, 3.0, 0, 270))
    # Single Controlled Keycard Door (Reception -> Secured E-W Care Corridor)
    out.append(wall_opening(76, 41.8, 76, 45.2, "#FFFFFF"))
    out.append(door_swing(76, 41.8, 3.4, 180, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(f'  <rect x="{fx(69.2):.1f}" y="{fy(39.3):.1f}" width="60" height="13" rx="2.5" fill="#7F1D1D"/>')
    out.append(f'  <text x="{fx(69.2)+30:.1f}" y="{fy(39.3)+8.9:.1f}" text-anchor="middle" font-size="5.4" font-weight="800" fill="#FFFFFF">KEYCARD DOOR</text>')
    # Conference Room sliding glass doors to Balcony
    out.append(f'  <line x1="{fx(96):.1f}" y1="{fy(5.5):.1f}" x2="{fx(96):.1f}" y2="{fy(14.5):.1f}" stroke="#BAE6FD" stroke-width="6.0"/>')
    out.append(f'  <line x1="{fx(95.9):.1f}" y1="{fy(5.5):.1f}" x2="{fx(95.9):.1f}" y2="{fy(10.2):.1f}" stroke="#0284C7" stroke-width="2.0"/>')
    out.append(f'  <line x1="{fx(96.15):.1f}" y1="{fy(9.8):.1f}" x2="{fx(96.15):.1f}" y2="{fy(14.5):.1f}" stroke="#0284C7" stroke-width="2.0"/>')

    # Outer & Inner 6'-0" Double Doors on Thermal Airlock Vestibule
    out.append(wall_opening(83.0, 62, 89.0, 62, "#E0F2FE"))
    out.append(door_swing(83.0, 62, 3.0, 270, 0, stroke="#0F172A"))
    out.append(door_swing(89.0, 62, 3.0, 270, 180, stroke="#0F172A"))
    out.append(door_swing(83.0, 57, 3.0, 270, 0, stroke="#0284C7", arc_color="#0284C7"))
    out.append(door_swing(89.0, 57, 3.0, 270, 180, stroke="#0284C7", arc_color="#0284C7"))
    out.append(f'  <text x="{fx(86.0):.1f}" y="{fy(63.4):.1f}" text-anchor="middle" font-size="7.1" font-weight="700" fill="#0F172A">▲ MAIN ACCESSIBLE ENTRANCE (6\'-0" Double Door • 20\' Lobby)</text>')

    # ── 3 OUTWARD-SWINGING FIRE EXITS ───────────────────────────────────────
    out.append("\n  <!-- 3 Outward-Swinging Fire Exits (North, West, East) -->")
    out.append(wall_opening(24.3, 0, 27.7, 0, "#F8FAFC"))
    out.append(door_swing(24.3, 0, 3.4, 270, 0, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(26.0), fy(1.4), "N", "EXIT"))

    out.append(wall_opening(0, 35.8, 0, 39.2, "#F8FAFC"))
    out.append(door_swing(0, 35.8, 3.4, 180, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(2.85), fy(37.5), "W", "FIRE EXIT"))

    out.append(wall_opening(96, 32.0, 96, 35.4, "#F8FAFC"))
    out.append(door_swing(96, 32.0, 3.4, 0, 90, stroke="#DC2626", arc_color="#DC2626"))
    out.append(fire_exit_badge(fx(92.8), fy(33.7), "E", "FIRE EXIT"))

    # ── EXTERIOR WINDOWS ────────────────────────────────────────────────────
    out.append("\n  <!-- Exterior Windows -->")
    out.append(window_seg(0, 24.0, 0, 31.8))                                  # Nursing west daylight
    out.append(window_seg(0, 46.0, 0, 56.5, "#0F766E", "#CCFBF1"))            # Spiritual west daylight
    out.append(window_seg(3.5, 62, 10.5, 62, "#0F766E", "#CCFBF1"))           # Spiritual south daylight
    out.append(window_seg(16.0, 62, 21.0, 62, "#9D174D", "#FCE7F3"))          # Counseling frosted south
    out.append(window_seg(31.0, 0, 39.0, 0))                                  # Kitchenette north
    out.append(window_seg(45.0, 0, 51.0, 0, "#6B21A8", "#F3E8FF"))            # Staff Rest blackout-shaded north
    out.append(window_seg(58.5, 0, 67.5, 0))                                  # Core Staff Ops north
    out.append(window_seg(29.0, 62, 38.0, 62))                                # Clinical/Admin south
    out.append(window_seg(53.0, 62, 63.0, 62))                                # Resource Library south
    out.append(window_seg(96, 23.8, 96, 28.4))                                # Intake east

    # ── ROOM WASTE / DIAPER / RECYCLING BINS (15 added + 2 washroom = 17 total) ─
    out.append("\n  <!-- ═══ WASTE, DIAPER & RECYCLING BINS (15 added + 2 washroom = 17 total) ═══ -->")
    out.append(waste_bin(14.3, 21.6, "BIN"))                                         # Nursing & Family Room (beside Changing Table)
    out.append(waste_bin(41.5, 25.4, "BIN"))                                         # Make Space Hub (bin 1 of 2)
    out.append(waste_bin(66.4, 39.4, "BIN"))                                         # Make Space Hub (bin 2 of 2)
    out.append(waste_bin(28.5, 15.3, "BIN"))                                         # Kitchenette (waste)
    out.append(waste_bin(28.5, 16.8, "REC", fill="#DCFCE7", stroke="#15803D", text_color="#14532D"))  # Kitchenette (recycling)
    out.append(waste_bin(67.8, 19.3, "BIN"))                                         # Core Staff Ops Suite
    out.append(waste_bin(77.4, 18.8, "BIN"))                                         # Conference & Presentation Room
    out.append(waste_bin(76.4, 56.2, "BIN"))                                         # Reception Lobby near Entrance / Security wall
    out.append(waste_bin(38.3, 46.5, "BIN"))                                         # Clinical / Admin Office
    out.append(waste_bin(72.6, 46.6, "BIN"))                                         # Security Office
    out.append(waste_bin(76.5, 21.6, "BIN"))                                         # Intake / Huddle Room
    out.append(waste_bin(52.2, 46.5, "BIN"))                                         # Resource Library
    out.append(waste_bin(44.8, 19.1, "BIN"))                                         # Staff Rest / Nap Room
    out.append(waste_bin(13.8, 43.8, "BIN"))                                         # Soundproof Therapy & Chaplaincy
    out.append(waste_bin(4.0, 59.7, "BIN"))                                          # Spiritual & Reflection Room (by Water/Texts)

    # ── 6 WALL-MOUNTED FIRE EXTINGUISHERS (FE) ──────────────────────────────
    out.append("\n  <!-- ═══ 6 WALL-MOUNTED FIRE EXTINGUISHERS (FE) ═══ -->")
    for (fex, fey) in [
        (27.1, 17.8),  # FE 1: Kitchenette / North Fire Exit junction
        (54.0, 21.7),  # FE 2: Upper E-W Hallway between Staff Rest & Core Ops
        (6.0, 35.8),   # FE 3: West Care Egress Hall near West Fire Exit
        (42.0, 45.2),  # FE 4: Main E-W Care Corridor near Storage & Clinical
        (68.8, 22.4),  # FE 5: Secured NE Vestibule near Conference Room
        (76.9, 39.2),  # FE 6: Reception/Security wall near Keycard & East Fire Exit
    ]:
        out.append(fire_extinguisher(fex, fey))

    # ── DIMENSION CHAINS ────────────────────────────────────────────────────
    out.append("\n  <!-- Architectural Dimension Chains -->")
    out.append(dim_h(0, 24, 80, "24'", 100))
    out.append(dim_h(24, 28, 80, "4'", 100))
    out.append(dim_h(28, 42, 80, "14'", 100))
    out.append(dim_h(42, 54, 80, "12'", 100))
    out.append(dim_h(54, 72, 80, "18'", 100))
    out.append(dim_h(72, 96, 80, "24'", 100))
    out.append(dim_h(0, 96, 60, "96' - 0\" TOTAL", 82))

    out.append(dim_h(0, 13, 944, "13'", 910))
    out.append(dim_h(13, 24, 944, "11'", 910))
    out.append(dim_h(24, 42, 944, "18'", 910))
    out.append(dim_h(42, 50, 944, "8'", 910))
    out.append(dim_h(50, 66, 944, "16'", 910))
    out.append(dim_h(66, 76, 944, "10'", 910))
    out.append(dim_h(76, 96, 944, "20'", 910))

    out.append(dim_v(0, 21, 64, "21'", 86))
    out.append(dim_v(21, 35, 64, "14'", 86))
    out.append(dim_v(35, 40, 64, "5'", 86))
    out.append(dim_v(40, 62, 64, "22'", 86))
    out.append(dim_v(0, 62, 42, "62' - 0\"", 66))

    out.append(dim_v(0, 21, 1408, "21'", 1390))
    out.append(dim_v(21, 31, 1408, "10'", 1338))
    out.append(dim_v(31, 62, 1408, "31'", 1338))

    # ── RIGHT SIDEBAR ───────────────────────────────────────────────────────
    sb_x = 1436
    sb_w = 204
    out.append(f'''
  <!-- Right Architectural Sidebar -->
  <rect x="{sb_x}" y="102" width="{sb_w}" height="806" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- North Arrow -->
  <g transform="translate({sb_x + sb_w/2}, 144)">
    <circle cx="0" cy="0" r="20" fill="#F8FAFC" stroke="#334155" stroke-width="1.35"/>
    <polygon points="0,-16 -5.8,6.2 0,2 5.8,6.2" fill="#0F172A"/>
    <text x="0" y="-25" text-anchor="middle" font-size="9.0" font-weight="800" fill="#0F172A">N</text>
  </g>
  <line x1="{sb_x + 12}" y1="178" x2="{sb_x + sb_w - 12}" y2="178" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Graphic Scale Bar (exact 13 px = 1 ft -> 0, 2', 4', 8' = 104 px) -->
  <text x="{sb_x + sb_w/2}" y="195" text-anchor="middle" font-size="8.4" font-weight="700" fill="#0F172A">GRAPHIC SCALE</text>
  <text x="{sb_x + sb_w/2}" y="206" text-anchor="middle" font-size="7.4" fill="#475569">13 px = 1 ft (1/8" = 1'-0")</text>
  <g transform="translate({sb_x + 50}, 216)">
    <rect x="0" y="0" width="26" height="6.5" fill="#0F172A"/>
    <rect x="26" y="0" width="26" height="6.5" fill="#FFFFFF" stroke="#0F172A" stroke-width="1"/>
    <rect x="52" y="0" width="52" height="6.5" fill="#0F172A"/>
    <text x="0" y="16" font-size="7.2" fill="#334155" text-anchor="middle">0</text>
    <text x="26" y="16" font-size="7.2" fill="#334155" text-anchor="middle">2'</text>
    <text x="52" y="16" font-size="7.2" fill="#334155" text-anchor="middle">4'</text>
    <text x="104" y="16" font-size="7.2" fill="#334155" text-anchor="end">8'</text>
  </g>
  <text x="{sb_x + sb_w/2}" y="246" text-anchor="middle" font-size="6.6" fill="#64748B">(Grid square = 4' × 4')</text>
  <line x1="{sb_x + 12}" y1="256" x2="{sb_x + sb_w - 12}" y2="256" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Symbol Legend -->
  <text x="{sb_x + 12}" y="272" font-size="8.2" font-weight="700" fill="#0F172A">SYMBOLS</text>
  <line x1="{sb_x + 12}" y1="286" x2="{sb_x + 40}" y2="286" stroke="#0F172A" stroke-width="4.2"/>
  <text x="{sb_x + 48}" y="289" font-size="7.2" fill="#334155">Exterior / Partition</text>
  <line x1="{sb_x + 12}" y1="301" x2="{sb_x + 40}" y2="301" stroke="#BE185D" stroke-width="1.8" stroke-dasharray="4,2"/>
  <text x="{sb_x + 48}" y="304" font-size="7.2" fill="#9D174D" font-weight="700">Soundproof Wall</text>
  <line x1="{sb_x + 12}" y1="316" x2="{sb_x + 40}" y2="316" stroke="#DC2626" stroke-width="2.4"/>
  <text x="{sb_x + 48}" y="319" font-size="7.2" fill="#991B1B" font-weight="700">Fire Exit / Keycard</text>
  <circle cx="{sb_x + 26}" cy="332" r="6.2" fill="#DC2626" stroke="#7F1D1D" stroke-width="1.0"/>
  <text x="{sb_x + 26}" y="334.2" text-anchor="middle" font-size="5.2" font-weight="800" fill="#FFFFFF">FE</text>
  <text x="{sb_x + 48}" y="335" font-size="7.2" fill="#991B1B" font-weight="700">Fire Extinguisher (6×)</text>
  <rect x="{sb_x + 18}" y="344" width="16" height="11" rx="1.8" fill="#E2E8F0" stroke="#334155" stroke-width="1.0"/>
  <text x="{sb_x + 26}" y="351.2" text-anchor="middle" font-size="4.6" font-weight="800" fill="#1E293B">BIN</text>
  <text x="{sb_x + 48}" y="352" font-size="7.2" fill="#334155">Waste / Recyc. (17×)</text>
  <circle cx="{sb_x + 26}" cy="367" r="5.4" fill="none" stroke="#0284C7" stroke-width="1.0" stroke-dasharray="3,2"/>
  <text x="{sb_x + 48}" y="370" font-size="7.0" fill="#334155">5' Wheelchair Clear</text>
  <line x1="{sb_x + 12}" y1="380" x2="{sb_x + sb_w - 12}" y2="380" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Area Summary -->
  <text x="{sb_x + 12}" y="395" font-size="8.0" font-weight="700" fill="#0F172A">AREA SUMMARY (ft²)</text>
  <text x="{sb_x + 12}" y="409" font-size="6.9" fill="#334155">Washroom &amp; Showers</text><text x="{sb_x + sb_w - 10}" y="409" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">504</text>
  <text x="{sb_x + 12}" y="421" font-size="6.9" fill="#334155">Kitchenette &amp; Dining</text><text x="{sb_x + sb_w - 10}" y="421" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">294</text>
  <text x="{sb_x + 12}" y="433" font-size="6.9" fill="#6B21A8" font-weight="700">Staff Rest (Bunks, STC)</text><text x="{sb_x + sb_w - 10}" y="433" text-anchor="end" font-size="6.9" font-weight="700" fill="#6B21A8">252</text>
  <text x="{sb_x + 12}" y="445" font-size="6.9" fill="#1E3A8A" font-weight="600">Core Staff Ops (7 desks)</text><text x="{sb_x + sb_w - 10}" y="445" text-anchor="end" font-size="6.9" font-weight="700" fill="#1E3A8A">378</text>
  <text x="{sb_x + 12}" y="457" font-size="6.9" fill="#334155">Conference Room</text><text x="{sb_x + sb_w - 10}" y="457" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">504</text>
  <text x="{sb_x + 12}" y="469" font-size="6.9" fill="#334155">Nursing &amp; Family</text><text x="{sb_x + sb_w - 10}" y="469" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">224</text>
  <text x="{sb_x + 12}" y="481" font-size="6.9" fill="#334155">Make Space (16 guests)</text><text x="{sb_x + sb_w - 10}" y="481" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">750</text>
  <text x="{sb_x + 12}" y="493" font-size="6.9" fill="#0F766E" font-weight="700">Spiritual / Reflection</text><text x="{sb_x + sb_w - 10}" y="493" text-anchor="end" font-size="6.9" font-weight="700" fill="#0F766E">286</text>
  <text x="{sb_x + 12}" y="505" font-size="6.9" fill="#9D174D" font-weight="700">Soundproof Therapy</text><text x="{sb_x + sb_w - 10}" y="505" text-anchor="end" font-size="6.9" font-weight="700" fill="#9D174D">224</text>
  <text x="{sb_x + 12}" y="517" font-size="6.9" fill="#854D0E" font-weight="600">Clinical/Admin (3 staff)</text><text x="{sb_x + sb_w - 10}" y="517" text-anchor="end" font-size="6.9" font-weight="700" fill="#854D0E">288</text>
  <text x="{sb_x + 12}" y="529" font-size="6.9" fill="#334155">Storage &amp; Filing</text><text x="{sb_x + sb_w - 10}" y="529" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">128</text>
  <text x="{sb_x + 12}" y="541" font-size="6.9" fill="#334155">Resource Library</text><text x="{sb_x + sb_w - 10}" y="541" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">256</text>
  <text x="{sb_x + 12}" y="553" font-size="6.9" fill="#991B1B" font-weight="600">Security (2 guards)</text><text x="{sb_x + sb_w - 10}" y="553" text-anchor="end" font-size="6.9" font-weight="700" fill="#991B1B">160</text>
  <text x="{sb_x + 12}" y="565" font-size="6.9" fill="#334155">Intake / Huddle</text><text x="{sb_x + sb_w - 10}" y="565" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">200</text>
  <text x="{sb_x + 12}" y="577" font-size="6.9" fill="#334155">Reception &amp; Airlock</text><text x="{sb_x + sb_w - 10}" y="577" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">620</text>
  <text x="{sb_x + 12}" y="589" font-size="6.9" fill="#334155">Secured Corridors</text><text x="{sb_x + sb_w - 10}" y="589" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F172A">884</text>
  <line x1="{sb_x + 12}" y1="597" x2="{sb_x + sb_w - 12}" y2="597" stroke="#334155" stroke-width="1"/>
  <text x="{sb_x + 12}" y="611" font-size="7.5" font-weight="800" fill="#0F172A">GROSS INTERIOR</text><text x="{sb_x + sb_w - 10}" y="611" text-anchor="end" font-size="7.5" font-weight="800" fill="#0F172A">5,952 ft²</text>
  <text x="{sb_x + 12}" y="624" font-size="6.9" fill="#78350F">Exterior Balcony</text><text x="{sb_x + sb_w - 10}" y="624" text-anchor="end" font-size="6.9" font-weight="600" fill="#78350F">+64 ft²</text>
  <line x1="{sb_x + 12}" y1="636" x2="{sb_x + sb_w - 12}" y2="636" stroke="#E2E8F0" stroke-width="1"/>

  <!-- Headcount & Capacity -->
  <text x="{sb_x + 12}" y="651" font-size="7.9" font-weight="700" fill="#0F172A">HEADCOUNT &amp; SANCTUARY</text>
  <text x="{sb_x + 12}" y="666" font-size="6.9" fill="#1E3A8A" font-weight="600">• 7 Core Ops (D1–D7)</text>
  <text x="{sb_x + 12}" y="679" font-size="6.9" fill="#854D0E" font-weight="600">• 3 Clinical/Admin (S1–S3)</text>
  <text x="{sb_x + 12}" y="692" font-size="6.9" fill="#991B1B" font-weight="600">• 2 Security Guards</text>
  <text x="{sb_x + 12}" y="705" font-size="6.9" fill="#166534" font-weight="600">• 1 Receptionist</text>
  <text x="{sb_x + 12}" y="720" font-size="7.1" font-weight="800" fill="#0F172A">13 Dedicated Staff Seats</text>
  <text x="{sb_x + 12}" y="733" font-size="6.8" fill="#9A3412">+ 16 Coworking Guest Seats</text>
  <line x1="{sb_x + 12}" y1="744" x2="{sb_x + sb_w - 12}" y2="744" stroke="#E2E8F0" stroke-width="1"/>

  <!-- v4.2 Additions -->
  <text x="{sb_x + 12}" y="760" font-size="7.9" font-weight="700" fill="#0F172A">v4.0 – v4.2 HIGHLIGHTS</text>
  <text x="{sb_x + 12}" y="775" font-size="6.8" fill="#0F766E" font-weight="600">• Spiritual / Reflection Room</text>
  <text x="{sb_x + 12}" y="789" font-size="6.8" fill="#9D174D" font-weight="600">• Soundproof Therapy/Pastor</text>
  <text x="{sb_x + 12}" y="803" font-size="6.8" fill="#9D174D" font-weight="600">• Soundproof Staff Rest (2 Bunks)</text>
  <text x="{sb_x + 12}" y="817" font-size="6.8" fill="#0369A1" font-weight="600">• 10' × 5' Thermal Airlock</text>
  <text x="{sb_x + 12}" y="831" font-size="6.8" fill="#991B1B" font-weight="600">• 3 outward Fire Exits (N/W/E)</text>
  <text x="{sb_x + 12}" y="845" font-size="6.8" fill="#991B1B" font-weight="700">• 6 Fire Extinguishers (FE)</text>
  <text x="{sb_x + 12}" y="859" font-size="6.8" fill="#334155" font-weight="600">• 17 Waste/Diaper/Recyc. Bins</text>
  <text x="{sb_x + 12}" y="873" font-size="6.5" fill="#475569">  (Nursing, Hub 2×, Kitchen 2×,</text>
  <text x="{sb_x + 12}" y="885" font-size="6.5" fill="#475569">  Ops, Conf, Lobby + all rooms)</text>
  <text x="{sb_x + 12}" y="899" font-size="6.5" fill="#334155">• 96' × 62' (5,952 ft² exact)</text>
''')

    # ── BOTTOM TITLE BLOCK & HORIZONTAL ZONE LEGEND ─────────────────────────
    out.append('''
  <!-- Bottom Title Block & Zone Legend -->
  <rect x="42" y="982" width="1598" height="148" rx="4" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>
  <text x="62" y="1008" font-size="9.5" font-weight="800" fill="#0F172A">ZONE LEGEND</text>

  <rect x="62" y="1024" width="16" height="12" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/><text x="84" y="1034" font-size="8.2" fill="#1E293B">Dignity &amp; Family (Washroom, Showers)</text>
  <rect x="62" y="1046" width="16" height="12" fill="#DCFCE7" stroke="#16A34A" stroke-width="1"/><text x="84" y="1056" font-size="8.2" fill="#1E293B">Nursing / Breastfeeding &amp; Family</text>
  <rect x="62" y="1068" width="16" height="12" fill="#CCFBF1" stroke="#0F766E" stroke-width="1"/><text x="84" y="1078" font-size="8.2" fill="#0F766E" font-weight="600">Spiritual / Quiet Reflection (Non-Occupational)</text>
  <rect x="62" y="1090" width="16" height="12" fill="#FCE7F3" stroke="#9D174D" stroke-width="1"/><text x="84" y="1100" font-size="8.2" fill="#9D174D" font-weight="600">Soundproof Therapy &amp; Chaplaincy (Therapist / Pastor)</text>

  <rect x="348" y="1024" width="16" height="12" fill="#F3E8FF" stroke="#6B21A8" stroke-width="1"/><text x="370" y="1034" font-size="8.2" fill="#6B21A8" font-weight="600">Staff Rest / Nap Room (2 Bunks, Soundproof)</text>
  <rect x="348" y="1046" width="16" height="12" fill="#DBEAFE" stroke="#1E3A8A" stroke-width="1"/><text x="370" y="1056" font-size="8.2" fill="#1E3A8A" font-weight="600">Core Staff Ops Suite (7 Desks)</text>
  <rect x="348" y="1068" width="16" height="12" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1"/><text x="370" y="1078" font-size="8.2" fill="#1E293B">Clinical/Admin (3 Staff) &amp; Storage</text>
  <rect x="348" y="1090" width="16" height="12" fill="#FFEDD5" stroke="#EA580C" stroke-width="1"/><text x="370" y="1100" font-size="8.2" fill="#1E293B">Coworking Hub (16 Guests) / Kitchen / Library</text>

  <rect x="634" y="1024" width="16" height="12" fill="#EEF2FF" stroke="#4F46E5" stroke-width="1"/><text x="656" y="1034" font-size="8.2" fill="#1E293B">Conference (504 ft²) &amp; Intake</text>
  <rect x="634" y="1046" width="16" height="12" fill="#F0FDF4" stroke="#15803D" stroke-width="1"/><text x="656" y="1056" font-size="8.2" fill="#1E293B">Public Lobby, Extended Waiting &amp; Airlock</text>
  <rect x="634" y="1068" width="16" height="12" fill="#FEE2E2" stroke="#DC2626" stroke-width="1"/><text x="656" y="1078" font-size="8.2" fill="#991B1B" font-weight="600">Security Office (2 Guards, 3 Monitors)</text>
  <rect x="634" y="1090" width="16" height="12" fill="#DC2626" stroke="#7F1D1D" stroke-width="1"/><text x="656" y="1100" font-size="8.2" fill="#991B1B" font-weight="600">Outward Fire Exit (N / W / E) • Keycard Door</text>

  <line x1="922" y1="982" x2="922" y2="1130" stroke="#334155" stroke-width="1.2"/>

  <text x="946" y="1016" font-size="12.5" font-weight="800" fill="#0F172A">SHANGRILA-VHP HEAD OFFICE — FLOOR PLAN v4.2</text>
  <text x="946" y="1038" font-size="8.6" fill="#334155">Source Lineage: Issue #9 (SmartDraw, Nov 2024) • LibreOffice Draw (Dec 2024) • Google Antigravity (programmatic SVG render) • Issue #103</text>
  <text x="946" y="1058" font-size="8.4" fill="#475569">License: CC BY 4.0 (Shangrila-VHP)  •  Exact 96' × 62' = 5,952 ft² interior + 64 ft² balcony  •  Scale: 13 px = 1 ft (1/8" = 1'-0")</text>
  <text x="946" y="1078" font-size="8.2" fill="#475569">v4.2 Acoustics, Hygiene &amp; Safety: Soundproof Therapy &amp; Staff Rest (STC) • 17 Bins • 6 Fire Extinguishers (FE) • 3 Outward Fire Exits</text>
  <text x="946" y="1104" font-size="7.8" font-weight="700" fill="#B91C1C">DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect &amp; engineer prior to construction, fire code, or permitting.</text>
</svg>
''')
    return "\n".join(out)


def main() -> None:
    out_path = Path(__file__).resolve().parent / "vhp-head-office-v4.svg"
    svg = build_svg()
    assert "CSI" not in svg, "Removed reference CSI must not appear in v4.0 SVG!"
    assert "AODA Turn" not in svg, "Legacy AODA Turn label must not appear in v4.0 SVG!"
    assert "Google Antigravity" in svg, "Antigravity lineage credit missing!"
    ET.fromstring(svg)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({len(svg.encode('utf-8')):,} bytes) — XML valid, area=5952 sq ft exact, 0 CSI, 0 AODA Turn, Antigravity credited")


if __name__ == "__main__":
    main()
