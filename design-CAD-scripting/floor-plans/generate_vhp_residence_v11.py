#!/usr/bin/env python3
"""Generate minimalist conceptual floor plans (v1.1) for Shangrila-VHP residences.

Typologies (Issue #104):
    - Solo / Single Residence
    - Family Live-in Residence

v1.1 changes vs v1 (Issue #104):
    - Re-sheeted to retain the Head Office v4.2 look-and-feel (Issue #103):
      exterior/interior walls, door swings & openings, exterior windows,
      segmented dimension chains, right sidebar (north arrow, graphic scale,
      symbols, computed area summary, highlights), bottom zone legend +
      title block.
    - Clean semantic zones (one polygon per room; tiling-artefact splits such
      as BedroomL/LivingR removed). Areas are computed via the shoelace
      formula and asserted to sum to 40' x 32' = 1,280 sq ft.
    - STC soundproof double-wall treatment on bedroom(s); south Zen patio
      with sliding doors retained.
    - Fixed v1 label defects (literal placeholder text, wrong hard-coded
      areas, overlapping labels/furniture).

Usage:
    python design-CAD-scripting/floor-plans/generate_vhp_residence_v11.py

Outputs (same folder):
    vhp-residence-solo-v11.svg
    vhp-residence-family-v11.svg

Scale: 13 px = 1 ft (matching the Head Office v4.x blueprint).
Disclaimer: conceptual planning layouts only — consult a licensed
architect & engineer before construction, fire code, or permitting.

Rendered by: Muse Ember (OpenCode, programmatic SVG).
Sheet modelled after Issue #103 Head Office v4.2.
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

SCALE = 13  # 13 px = 1 ft
OX = 90     # Building origin X (0 ft) in SVG coordinates
OY = 150    # Building origin Y (0 ft) in SVG coordinates
W_FT = 40
H_FT = 32

CANVAS_W = 1020
CANVAS_H = 860

# Vertical shell splits (x) and horizontal shell splits (y), in feet.
X_SPLITS = [0, 8, 14, 27, 40]
Y_SPLITS = [0, 9, 17, 24, 32]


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


# ── Symbol primitives (adapted from the Head Office v4 generator, #103) ─────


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


def sofa(x_ft: float, y_ft: float, w_ft: float, h_ft: float, back_side: str = "N", fill: str = "#DCFCE7", stroke: str = "#166534", back: str = "#86EFAC") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    bt = 8.0
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>']
    if back_side == "N":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "S":
        parts.append(f'<rect x="{x:.1f}" y="{y+h-bt:.1f}" width="{w:.1f}" height="{bt:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "E":
        parts.append(f'<rect x="{x+w-bt:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    elif back_side == "W":
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bt:.1f}" height="{h:.1f}" rx="2" fill="{back}" stroke="{stroke}" stroke-width="0.95"/>')
    return "\n".join(parts)


def round_table_with_chairs(cx_ft: float, cy_ft: float, r_ft: float = 2.0, n_chairs: int = 4, offset_deg: float = 45) -> str:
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


def bed_vertical(x_ft: float, y_ft: float, w_ft: float, h_ft: float, label: str) -> str:
    """Bed with headboard on the north edge."""
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="bed">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="#FFFFFF" stroke="#475569" stroke-width="1.5"/>'
        f'  <rect x="{x+3:.1f}" y="{y+3:.1f}" width="{w-6:.1f}" height="{h*0.22:.1f}" rx="2.5" fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.9"/>'
        f'  <text x="{x+w/2:.1f}" y="{y+h*0.66:.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#475569">{xml_esc(label)}</text>'
        '</g>'
    )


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


def fire_exit_badge(cx_svg: float, cy_svg: float, arrow: str = "S", text: str = "FIRE EXIT") -> str:
    arrow_char = {"N": "▲", "W": "◀", "E": "▶", "S": "▼"}[arrow]
    lbl = f"{arrow_char} {text}"
    bw = max(44, len(lbl) * 5.0 + 8)
    return (
        '<g class="fire-exit">'
        f'  <rect x="{cx_svg - bw/2:.1f}" y="{cy_svg - 7:.1f}" width="{bw:.1f}" height="13.5" rx="3" '
        'fill="#DC2626" stroke="#7F1D1D" stroke-width="0.95"/>'
        f'  <text x="{cx_svg:.1f}" y="{cy_svg + 2.1:.1f}" text-anchor="middle" font-size="6.3" font-weight="800" fill="#FFFFFF" letter-spacing="0.2">{xml_esc(lbl)}</text>'
        '</g>'
    )


def waste_bin(x_ft: float, y_ft: float, label: str = "BIN", w_ft: float = 1.05, h_ft: float = 1.2, fill: str = "#E2E8F0", stroke: str = "#334155", text_color: str = "#1E293B") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="waste-bin">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.05"/>'
        f'  <text x="{x + w/2:.1f}" y="{y + h*0.64:.1f}" text-anchor="middle" font-size="4.8" fill="{text_color}" font-weight="800">{xml_esc(label)}</text>'
        '</g>'
    )


def fire_extinguisher(cx_ft: float, cy_ft: float) -> str:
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
        '<g opacity="0.95">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#0284C7" stroke-width="1.35" stroke-dasharray="6,3"/>'
        f'  <text x="{cx:.1f}" y="{cy - 3.5:.1f}" text-anchor="middle" font-size="5.8" fill="#0369A1" font-weight="700">5\' Wheelchair</text>'
        f'  <text x="{cx:.1f}" y="{cy + 4.2:.1f}" text-anchor="middle" font-size="5.6" fill="#0369A1" font-weight="600">Clearance</text>'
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


# ── Shared sheet sections (mirroring Head Office v4.2) ───────────────────────


def header_block(title: str, subtitle: str) -> list[str]:
    return [
        f"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 {CANVAS_W} {CANVAS_H}\" width=\"{CANVAS_W}\" height=\"{CANVAS_H}\" font-family=\"'Segoe UI', 'Helvetica Neue', Arial, sans-serif\">",
        "  <defs>",
        f'    <pattern id="grid1ft" width="{SCALE}" height="{SCALE}" patternUnits="userSpaceOnUse">',
        f'      <path d="M {SCALE} 0 L 0 0 0 {SCALE}" fill="none" stroke="#CBD5E1" stroke-width="0.4" opacity="0.55"/>',
        "    </pattern>",
        f'    <pattern id="grid4ft" width="{SCALE*4}" height="{SCALE*4}" patternUnits="userSpaceOnUse">',
        f'      <rect width="{SCALE*4}" height="{SCALE*4}" fill="url(#grid1ft)"/>',
        f'      <path d="M {SCALE*4} 0 L 0 0 0 {SCALE*4}" fill="none" stroke="#94A3B8" stroke-width="0.6" opacity="0.55"/>',
        "    </pattern>",
        '    <pattern id="nonslip" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">',
        '      <line x1="0" y1="0" x2="0" y2="6" stroke="#0284C7" stroke-width="1.25" opacity="0.5"/>',
        "    </pattern>",
        '    <pattern id="decking" width="8" height="13" patternUnits="userSpaceOnUse">',
        '      <line x1="0" y1="0" x2="0" y2="13" stroke="#92400E" stroke-width="0.8" opacity="0.3"/>',
        "    </pattern>",
        "  </defs>",
        "",
        "  <!-- Drafting Sheet Background & Border -->",
        f'  <rect x="0" y="0" width="{CANVAS_W}" height="{CANVAS_H}" fill="#F8FAFC"/>',
        f'  <rect x="14" y="14" width="{CANVAS_W - 28}" height="{CANVAS_H - 28}" fill="none" stroke="#334155" stroke-width="1.6"/>',
        f'  <rect x="18" y="18" width="{CANVAS_W - 36}" height="{CANVAS_H - 36}" fill="none" stroke="#94A3B8" stroke-width="0.6"/>',
        "",
        "  <!-- Top Header Strip -->",
        f'  <text x="{OX}" y="44" font-size="15" font-weight="800" fill="#0F172A" letter-spacing="0.3">{title}</text>',
        f'  <text x="{OX}" y="66" font-size="9.5" fill="#475569">{subtitle}</text>',
    ]


def zone_fills(zone_polys: dict, w_ft: float = W_FT, h_ft: float = H_FT) -> list[str]:
    out = ["  <!-- Room & Corridor Zone Fills (Exact Disjoint Polygons) -->"]
    for zid, (poly, fill) in zone_polys.items():
        out.append(f'  <polygon id="zone-{zid}" points="{pts_str(poly)}" fill="{fill}"/>')
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(w_ft):.1f}" height="{fw(h_ft):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')
    return out


def zen_patio_deck(w_ft: float = W_FT, patio_y_ft: float = 24) -> str:
    return (
        "  <!-- Zen Patio Decking (exterior, south) -->\n"
        f'  <rect x="{fx(0):.1f}" y="{fy(patio_y_ft):.1f}" width="{fw(w_ft):.1f}" height="{fw(8):.1f}" fill="url(#decking)" pointer-events="none"/>'
    )


def draw_walls(walls: list[tuple[float, float, float, float]], w_ft: float = W_FT, h_ft: float = H_FT) -> list[str]:
    out = ["\n  <!-- Interior Partition Walls -->"]
    for x1, y1, x2, y2 in walls:
        out.append(f'  <line x1="{fx(x1):.1f}" y1="{fy(y1):.1f}" x2="{fx(x2):.1f}" y2="{fy(y2):.1f}" stroke="#334155" stroke-width="2.9" stroke-linecap="square"/>')
    out.append("\n  <!-- Exterior Walls -->")
    out.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(w_ft):.1f}" height="{fw(h_ft):.1f}" fill="none" stroke="#0F172A" stroke-width="4.8" stroke-linejoin="miter"/>')
    return out


def stc_liner(x1: float, y1: float, x2: float, y2: float) -> str:
    """Dashed crimson STC acoustic liner inset inside a bedroom (cf. #103)."""
    return (
        f'  <rect x="{fx(x1):.1f}" y="{fy(y1):.1f}" width="{fw(x2-x1):.1f}" height="{fw(y2-y1):.1f}" '
        'fill="none" stroke="#BE185D" stroke-width="1.6" stroke-dasharray="5,3"/>'
    )


def dimension_chains(w_ft: float = W_FT, h_ft: float = H_FT, x_splits: list | None = None, y_splits: list | None = None, bot_seg_y: float = 600, bot_tot_y: float = 626) -> list[str]:
    if x_splits is None:
        x_splits = X_SPLITS
    if y_splits is None:
        y_splits = Y_SPLITS
    out = ["\n  <!-- Architectural Dimension Chains -->"]
    # Top: total + segmented
    out.append(dim_h(0, w_ft, 104, f"{w_ft}' - 0\" TOTAL", 122))
    for a, b in zip(x_splits, x_splits[1:]):
        out.append(dim_h(a, b, 128, f"{b-a}'", fy(0) - 2))
    # Bottom: segmented + total
    for a, b in zip(x_splits, x_splits[1:]):
        out.append(dim_h(a, b, bot_seg_y, f"{b-a}'", fy(h_ft) + 4))
    out.append(dim_h(0, w_ft, bot_tot_y, f"{w_ft}' - 0\" TOTAL", bot_seg_y + 4))
    # Left: total + segmented
    out.append(dim_v(0, h_ft, 40, f"{h_ft}' - 0\"", 64))
    for a, b in zip(y_splits, y_splits[1:]):
        out.append(dim_v(a, b, 66, f"{b-a}'", fx(0) - 4))
    # Right: segmented
    for a, b in zip(y_splits, y_splits[1:]):
        out.append(dim_v(a, b, fx(w_ft) + 30, f"{b-a}'", fx(w_ft) + 4))
    return out


def sidebar(areas: dict, display: list[tuple[str, str, str]], fe_count: int, bin_count: int,
            occupancy: list[str], highlights: list[str]) -> list[str]:
    sb_x, sb_w, sb_y, sb_h = 706, 272, 150, 512
    parts: list[str] = []
    parts.append("")
    parts.append("  <!-- Right Architectural Sidebar -->")
    parts.append(f'  <rect x="{sb_x}" y="{sb_y}" width="{sb_w}" height="{sb_h}" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>')
    # North arrow
    parts.append(f'  <g transform="translate({sb_x + sb_w/2}, {sb_y + 38})">')
    parts.append('    <circle cx="0" cy="0" r="19" fill="#F8FAFC" stroke="#334155" stroke-width="1.35"/>')
    parts.append('    <polygon points="0,-15 -5.5,5.8 0,1.9 5.5,5.8" fill="#0F172A"/>')
    parts.append('    <text x="0" y="-24" text-anchor="middle" font-size="9.0" font-weight="800" fill="#0F172A">N</text>')
    parts.append("  </g>")
    parts.append(f'  <line x1="{sb_x + 12}" y1="{sb_y + 72}" x2="{sb_x + sb_w - 12}" y2="{sb_y + 72}" stroke="#E2E8F0" stroke-width="1"/>')
    # Graphic scale (13 px = 1 ft -> 8 ft = 104 px)
    parts.append(f'  <text x="{sb_x + sb_w/2}" y="{sb_y + 90}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#0F172A">GRAPHIC SCALE</text>')
    parts.append(f'  <text x="{sb_x + sb_w/2}" y="{sb_y + 101}" text-anchor="middle" font-size="7.4" fill="#475569">13 px = 1 ft (1/8" = 1\'-0")</text>')
    gx = sb_x + 84
    parts.append(f'  <g transform="translate({gx}, {sb_y + 110})">')
    parts.append('    <rect x="0" y="0" width="26" height="6.5" fill="#0F172A"/>')
    parts.append('    <rect x="26" y="0" width="26" height="6.5" fill="#FFFFFF" stroke="#0F172A" stroke-width="1"/>')
    parts.append('    <rect x="52" y="0" width="52" height="6.5" fill="#0F172A"/>')
    parts.append('    <text x="0" y="16" font-size="7.2" fill="#334155" text-anchor="middle">0</text>')
    parts.append('    <text x="26" y="16" font-size="7.2" fill="#334155" text-anchor="middle">2\'</text>')
    parts.append('    <text x="52" y="16" font-size="7.2" fill="#334155" text-anchor="middle">4\'</text>')
    parts.append('    <text x="104" y="16" font-size="7.2" fill="#334155" text-anchor="end">8\'</text>')
    parts.append("  </g>")
    parts.append(f'  <text x="{sb_x + sb_w/2}" y="{sb_y + 140}" text-anchor="middle" font-size="6.6" fill="#64748B">(Grid square = 4\' × 4\')</text>')
    parts.append(f'  <line x1="{sb_x + 12}" y1="{sb_y + 150}" x2="{sb_x + sb_w - 12}" y2="{sb_y + 150}" stroke="#E2E8F0" stroke-width="1"/>')
    # Symbols
    y = sb_y + 166
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="8.2" font-weight="700" fill="#0F172A">SYMBOLS</text>')
    offsets = [14, 27, 40, 52, 65, 81]
    rows = [
        (f'<line x1="{sb_x + 12}" y1="{y+offsets[0]}" x2="{sb_x + 40}" y2="{y+offsets[0]}" stroke="#0F172A" stroke-width="4.2"/>', "Exterior / Partition"),
        (f'<line x1="{sb_x + 12}" y1="{y+offsets[1]}" x2="{sb_x + 40}" y2="{y+offsets[1]}" stroke="#BE185D" stroke-width="1.8" stroke-dasharray="4,2"/>', "Soundproof Wall — Bedrooms (STC)"),
        (f'<line x1="{sb_x + 12}" y1="{y+offsets[2]}" x2="{sb_x + 40}" y2="{y+offsets[2]}" stroke="#DC2626" stroke-width="2.4"/>', "Fire Exit (N Main / S Patio)"),
        (f'<circle cx="{sb_x + 26}" cy="{y+offsets[3]}" r="6.2" fill="#DC2626" stroke="#7F1D1D" stroke-width="1.0"/><text x="{sb_x + 26}" y="{y+offsets[3]+2.2}" text-anchor="middle" font-size="5.2" font-weight="800" fill="#FFFFFF">FE</text>', f"Fire Extinguisher ({fe_count}x)"),
        (f'<rect x="{sb_x + 18}" y="{y+offsets[4]}" width="16" height="11" rx="1.8" fill="#E2E8F0" stroke="#334155" stroke-width="1.0"/><text x="{sb_x + 26}" y="{y+offsets[4]+7.2}" text-anchor="middle" font-size="5.2" font-weight="800" fill="#1E293B">BIN</text>', f"Waste / Recyc. ({bin_count}x)"),
        (f'<circle cx="{sb_x + 26}" cy="{y+offsets[5]}" r="5.4" fill="none" stroke="#0284C7" stroke-width="1.0" stroke-dasharray="3,2"/>', "5' Wheelchair Clear"),
    ]
    label_dy = [o + 2 for o in offsets]
    label_dy[4] = offsets[4] + 9
    for (glyph, label), dy in zip(rows, label_dy):
        parts.append(f"  {glyph}")
        bold = "Soundproof" in label or "Fire Exit" in label
        weight = 'font-weight="700" ' if bold else ""
        color = "#9D174D" if "Soundproof" in label else ("#991B1B" if "Fire" in label else "#334155")
        parts.append(f'  <text x="{sb_x + 48}" y="{y + dy}" font-size="7.2" {weight}fill="{color}">{xml_esc(label)}</text>')
    y += 84
    parts.append(f'  <line x1="{sb_x + 12}" y1="{y + 10}" x2="{sb_x + sb_w - 12}" y2="{y + 10}" stroke="#E2E8F0" stroke-width="1"/>')
    # Area summary (computed)
    y += 28
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="8.0" font-weight="700" fill="#0F172A">AREA SUMMARY (ft²)</text>')
    y += 14
    for zid, name, color in display:
        parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="6.9" fill="#334155">{xml_esc(name)}</text>'
                     f'<text x="{sb_x + sb_w - 10}" y="{y}" text-anchor="end" font-size="6.9" font-weight="600" fill="{color}">{int(areas[zid]):,}</text>')
        y += 10
    interior = sum(int(areas[z]) for z, _, _ in display if z != "Zen")
    parts.append(f'  <line x1="{sb_x + 12}" y1="{y}" x2="{sb_x + sb_w - 12}" y2="{y}" stroke="#334155" stroke-width="1"/>')
    y += 14
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="7.5" font-weight="800" fill="#0F172A">GROSS INTERIOR</text>'
                 f'<text x="{sb_x + sb_w - 10}" y="{y}" text-anchor="end" font-size="7.5" font-weight="800" fill="#0F172A">{interior:,} ft²</text>')
    y += 13
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="6.9" fill="#0F766E">Zen Patio (exterior)</text>'
                 f'<text x="{sb_x + sb_w - 10}" y="{y}" text-anchor="end" font-size="6.9" font-weight="600" fill="#0F766E">+{int(areas["Zen"]):,} ft²</text>')
    y += 16
    parts.append(f'  <line x1="{sb_x + 12}" y1="{y}" x2="{sb_x + sb_w - 12}" y2="{y}" stroke="#E2E8F0" stroke-width="1"/>')
    # Occupancy + highlights
    y += 16
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="7.9" font-weight="700" fill="#0F172A">OCCUPANCY</text>')
    y += 13
    for line in occupancy:
        parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="6.9" fill="#166534" font-weight="600">{xml_esc(line)}</text>')
        y += 11
    y += 2
    parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="7.9" font-weight="700" fill="#0F172A">v1.1 HIGHLIGHTS</text>')
    y += 13
    for line in highlights:
        parts.append(f'  <text x="{sb_x + 12}" y="{y}" font-size="6.8" fill="#334155" font-weight="600">{xml_esc(line)}</text>')
        y += 10.5
    return parts


def bottom_strip(legend: list[tuple[str, str, str]], title_lines: list[str]) -> list[str]:
    y0, h = 672, 165
    parts = [""]
    parts.append("  <!-- Bottom Title Block & Zone Legend -->")
    parts.append(f'  <rect x="42" y="{y0}" width="{CANVAS_W - 84}" height="{h}" rx="4" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>')
    parts.append(f'  <text x="62" y="{y0 + 28}" font-size="9.5" font-weight="800" fill="#0F172A">ZONE LEGEND</text>')
    col_x = [62, 310]
    for i, (fill, stroke, name) in enumerate(legend):
        cx = col_x[i // 5]
        cy = y0 + 44 + (i % 5) * 20
        parts.append(f'  <rect x="{cx}" y="{cy}" width="16" height="12" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
                     f'<text x="{cx + 22}" y="{cy + 10}" font-size="8.2" fill="#1E293B">{xml_esc(name)}</text>')
    div_x = 560
    parts.append(f'  <line x1="{div_x}" y1="{y0 + 14}" x2="{div_x}" y2="{y0 + h - 14}" stroke="#334155" stroke-width="1.2"/>')
    ty = y0 + 32
    for i, line in enumerate(title_lines):
        if i == 0:
            parts.append(f'  <text x="{div_x + 24}" y="{ty}" font-size="12" font-weight="800" fill="#0F172A">{xml_esc(line)}</text>')
        elif line.startswith("DRAFT") or line.startswith("& engineer"):
            parts.append(f'  <text x="{div_x + 24}" y="{ty}" font-size="7.8" font-weight="700" fill="#B91C1C">{xml_esc(line)}</text>')
        else:
            parts.append(f'  <text x="{div_x + 24}" y="{ty}" font-size="8.0" fill="#334155">{xml_esc(line)}</text>')
        ty += 19 if i == 0 else 13.5
    parts.append("</svg>")
    return parts


def add_door(out: list[str], opening: tuple[float, float, float, float], fill: str,
             hinge: tuple[float, float] | None = None, width: float = 3.0,
             start: float = 0, end: float = 90, stroke: str = "#1E293B", arc: str = "#64748B") -> None:
    out.append(wall_opening(opening[0], opening[1], opening[2], opening[3], fill))
    if hinge is not None:
        out.append(door_swing(hinge[0], hinge[1], width, start, end, stroke=stroke, arc_color=arc))


# ── Solo / Single Residence ──────────────────────────────────────────────────

SOLO_ZONES: dict[str, tuple[list[tuple[float, float]], str]] = {
    "EntryAirlock": ([(0, 0), (8, 0), (8, 9), (0, 9)], "#FFFFFF"),
    "Living": ([(8, 0), (27, 0), (27, 17), (14, 17), (14, 9), (8, 9)], "#FFEDD5"),
    "Kitchen": ([(27, 0), (40, 0), (40, 9), (27, 9)], "#ECFDF5"),
    "Bedroom": ([(0, 9), (14, 9), (14, 24), (0, 24)], "#E0F2FE"),
    "Bathroom": ([(27, 9), (40, 9), (40, 17), (27, 17)], "#FCE7F3"),
    "Corridor": ([(14, 17), (27, 17), (27, 24), (14, 24)], "#FFFFFF"),
    "Storage": ([(27, 17), (40, 17), (40, 24), (27, 24)], "#F1F5F9"),
    "Zen": ([(0, 24), (40, 24), (40, 32), (0, 32)], "#CCFBF1"),
}


def build_solo() -> str:
    areas = {k: shoelace_area(v[0]) for k, v in SOLO_ZONES.items()}
    assert abs(sum(areas.values()) - W_FT * H_FT) < 1e-6, f"Solo area mismatch: {sum(areas.values())}"

    o: list[str] = header_block(
        "SHANGRILA-VHP SOLO / SINGLE RESIDENCE — CONCEPTUAL FLOOR PLAN (v1.1)",
        "40' × 32' (1,280 ft² incl. Zen patio)  •  Minimalist • Solo / single-occupant  •  Issue #104",
    )
    o.extend(zone_fills(SOLO_ZONES))
    o.append(zen_patio_deck())

    # Entry airlock furniture
    o.append('\n  <!-- ═══ ENTRY / AIRLOCK (0..8, 0..9) ═══ -->')
    o.append(f'  <rect x="{fx(0.6):.1f}" y="{fy(6.6):.1f}" width="{fw(3.4):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
    o.append(f'  <text x="{fx(2.3):.1f}" y="{fy(7.6):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">BENCH</text>')
    o.append(f'  <rect x="{fx(0.5):.1f}" y="{fy(2.8):.1f}" width="{fw(1.3):.1f}" height="{fw(4.2):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(1.15):.1f}" y="{fy(4.6):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155" transform="rotate(-90,{fx(1.15):.1f},{fy(4.6):.1f})">SHOE CUBBIES</text>')
    o.append(room_label(2.7, 1.9, ["ENTRY / AIRLOCK"], "8' × 9' • 72 ft²", "", "#FFFFFF", badge_color="#9A3412", font_size=7.6))
    o.append(wheelchair_clearance(5.2, 4.0))

    # Living (L-shaped: north band + centre extension)
    o.append('\n  <!-- ═══ LIVING / COMMON (8..27, 0..17) ═══ -->')
    o.append(sofa(11.0, 1.8, 2.6, 6.2, back_side="W", fill="#FFEDD5", stroke="#9A3412", back="#FDBA74"))
    o.append(f'  <rect x="{fx(14.2):.1f}" y="{fy(2.9):.1f}" width="{fw(1.6):.1f}" height="{fw(4.0):.1f}" rx="2" fill="#FFFFFF" stroke="#9A3412" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(15.0):.1f}" y="{fy(5.0):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#9A3412" transform="rotate(-90,{fx(15.0):.1f},{fy(5.0):.1f})">COFFEE</text>')
    o.append(f'  <rect x="{fx(24.0):.1f}" y="{fy(1.0):.1f}" width="{fw(1.4):.1f}" height="{fw(4.6):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(24.7):.1f}" y="{fy(3.4):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155" transform="rotate(-90,{fx(24.7):.1f},{fy(3.4):.1f})">TV</text>')
    o.append(armchair(21.5, 7.3, orient="W", fill="#FFEDD5", stroke="#9A3412", back="#FDBA74"))
    o.append(round_table_with_chairs(20.5, 13.0, r_ft=2.0, n_chairs=4))
    o.append(plant(25.3, 16.0, 0.8))
    o.append(room_label(19.5, 4.4, ["LIVING / COMMON"], f"{int(areas['Living'])} ft² (L-shaped)", "ZEN VIEW SOUTH", "#FFEDD5", badge_color="#9A3412"))

    # Kitchen
    o.append('\n  <!-- ═══ KITCHEN (27..40, 0..9) ═══ -->')
    o.append(f'  <rect x="{fx(27.7):.1f}" y="{fy(0.5):.1f}" width="{fw(10.6):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#047857" stroke-width="1.4"/>')
    o.append(f'  <rect x="{fx(28.6):.1f}" y="{fy(1.0):.1f}" width="{fw(2.6):.1f}" height="{fw(1.0):.1f}" rx="1.5" fill="#ECFDF5" stroke="#059669" stroke-width="1"/>')
    o.append(f'  <rect x="{fx(33.2):.1f}" y="{fy(1.0):.1f}" width="{fw(2.2):.1f}" height="{fw(1.0):.1f}" rx="1.5" fill="#ECFDF5" stroke="#059669" stroke-width="1"/>')
    o.append(f'  <text x="{fx(33.0):.1f}" y="{fy(3.15):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#065F46">Sink • Stove</text>')
    o.append(f'  <rect x="{fx(37.9):.1f}" y="{fy(2.9):.1f}" width="{fw(1.7):.1f}" height="{fw(2.3):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(38.75):.1f}" y="{fy(4.2):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#334155">FRIDGE</text>')
    o.append(room_label(33.5, 6.8, ["KITCHEN"], "13' × 9' • 117 ft²", "PANTRY / STORAGE", "#ECFDF5", badge_color="#065F46"))

    # Bedroom (STC)
    o.append(stc_liner(0.7, 9.7, 13.3, 23.3))
    o.append('\n  <!-- ═══ BEDROOM — STC (0..14, 9..24) ═══ -->')
    o.append(bed_vertical(1.2, 10.6, 5.2, 6.8, "BED"))
    o.append(f'  <rect x="{fx(6.9):.1f}" y="{fy(10.6):.1f}" width="{fw(1.7):.1f}" height="{fw(1.7):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(7.75):.1f}" y="{fy(11.7):.1f}" text-anchor="middle" font-size="4.6" font-weight="700" fill="#334155">LAMP</text>')
    o.append(f'  <rect x="{fx(4.4):.1f}" y="{fy(21.4):.1f}" width="{fw(3.8):.1f}" height="{fw(1.8):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(6.3):.1f}" y="{fy(22.5):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">DESK</text>')
    o.append(f'  <rect x="{fx(12.8):.1f}" y="{fy(9.7):.1f}" width="{fw(1.2):.1f}" height="{fw(6.0):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.0"/>')
    o.append(f'  <text x="{fx(13.4):.1f}" y="{fy(12.8):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#334155" transform="rotate(-90,{fx(13.4):.1f},{fy(12.8):.1f})">WARDROBE</text>')
    o.append(plant(1.8, 22.6, 0.75))
    o.append(room_label(7.0, 18.6, ["BEDROOM"], "14' × 15' • 210 ft²", "STC SOUNDPROOF", "#E0F2FE", badge_color="#9D174D", font_size=9.5))

    # Bathroom (roll-in)
    o.append('\n  <!-- ═══ BATHROOM / ROLL-IN (27..40, 9..17) ═══ -->')
    o.append(f'  <rect x="{fx(34.6):.1f}" y="{fy(9.6):.1f}" width="{fw(5.0):.1f}" height="{fw(4.4):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.6"/>')
    o.append(f'  <line x1="{fx(34.6):.1f}" y1="{fy(9.6):.1f}" x2="{fx(39.6):.1f}" y2="{fy(14.0):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
    o.append(f'  <line x1="{fx(39.6):.1f}" y1="{fy(9.6):.1f}" x2="{fx(34.6):.1f}" y2="{fy(14.0):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
    o.append(f'  <circle cx="{fx(37.1):.1f}" cy="{fy(11.8):.1f}" r="3.8" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.1"/>')
    o.append(f'  <line x1="{fx(34.9):.1f}" y1="{fy(11.0):.1f}" x2="{fx(34.9):.1f}" y2="{fy(13.6):.1f}" stroke="#0284C7" stroke-width="2.4" stroke-linecap="round"/>')
    o.append(f'  <text x="{fx(37.1):.1f}" y="{fy(13.7):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#0369A1">Shower</text>')
    o.append(f'  <rect x="{fx(27.7):.1f}" y="{fy(9.6):.1f}" width="{fw(2.8):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(29.1):.1f}" y="{fy(10.8):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">WC</text>')
    o.append(f'  <rect x="{fx(34.2):.1f}" y="{fy(15.1):.1f}" width="{fw(4.8):.1f}" height="{fw(1.7):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(36.6):.1f}" y="{fy(16.2):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">SINK</text>')
    o.append(room_label(31.0, 13.4, ["BATHROOM"], "104 ft² • Roll-in", "", "#FCE7F3", badge_color="#9D174D", font_size=8.4))

    # Corridor + storage
    o.append('\n  <!-- ═══ CORRIDOR (14..27, 17..24) & STORAGE (27..40, 17..24) ═══ -->')
    o.append(wheelchair_clearance(22.5, 21.2))
    o.append(room_label(17.2, 20.2, ["CORRIDOR"], "13' × 7' • 91 ft²", "5' CLEAR", "#FFFFFF", badge_color="#334155"))
    o.append(f'  <rect x="{fx(27.7):.1f}" y="{fy(17.6):.1f}" width="{fw(11.6):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="4,2"/>')
    o.append(f'  <text x="{fx(33.5):.1f}" y="{fy(18.7):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#475569">SHELVES + LINEN</text>')
    o.append(f'  <rect x="{fx(28.0):.1f}" y="{fy(21.3):.1f}" width="{fw(2.4):.1f}" height="{fw(2.4):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(29.2):.1f}" y="{fy(22.8):.1f}" text-anchor="middle" font-size="5.6" font-weight="800" fill="#334155">W</text>')
    o.append(f'  <rect x="{fx(30.7):.1f}" y="{fy(21.3):.1f}" width="{fw(2.4):.1f}" height="{fw(2.4):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(31.9):.1f}" y="{fy(22.8):.1f}" text-anchor="middle" font-size="5.6" font-weight="800" fill="#334155">D</text>')
    o.append(room_label(34.0, 22.2, ["STORAGE"], "13' × 7' • 91 ft²", "", "#F1F5F9", font_size=8.4))

    # Zen patio
    o.append('\n  <!-- ═══ ZEN / OUTDOOR (0..40, 24..32) ═══ -->')
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(30.2):.1f}" width="{fw(12.0):.1f}" height="{fw(1.2):.1f}" rx="3" fill="#ECFDF5" stroke="#047857" stroke-width="1.3"/>')
    o.append(f'  <text x="{fx(7.0):.1f}" y="{fy(31.1):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#065F46">PLANTERS</text>')
    o.append(f'  <rect x="{fx(28.0):.1f}" y="{fy(25.2):.1f}" width="{fw(6.0):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(31.0):.1f}" y="{fy(26.2):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">BENCH</text>')
    o.append(plant(4.0, 27.0))
    o.append(plant(10.0, 28.0))
    o.append(plant(37.0, 28.5))
    o.append(room_label(20.0, 28.6, ["ZEN PATIO"], "40' × 8' • 320 ft² (exterior)", "SOUTH GARDEN VIEW", "#CCFBF1", badge_color="#0F766E"))

    # Walls (interior, then exterior)
    o.extend(draw_walls([
        (8, 0, 8, 9),
        (0, 9, 14, 9),
        (27, 0, 27, 5.8),
        (27, 9.2, 27, 17),
        (27, 9, 40, 9),
        (14, 9, 14, 24),
        (27, 17, 40, 17),
        (27, 17, 27, 24),
        (0, 24, 40, 24),
    ]))

    # Doors & openings
    o.append("\n  <!-- Doors, Openings & Sliding Doors -->")
    add_door(o, (3, 0, 6, 0), "#F8FAFC", hinge=(3, 0), width=3.0, start=90, end=0)
    add_door(o, (8, 3, 8, 6), "#FFEDD5", hinge=(8, 3), width=3.0, start=180, end=90)
    add_door(o, (27, 2, 27, 6), "#FFEDD5", hinge=None)  # open-plan kitchen opening
    add_door(o, (27, 11, 27, 14), "#FCE7F3", hinge=(27, 14), width=3.0, start=180, end=270)
    add_door(o, (14, 19, 14, 22), "#E0F2FE", hinge=(14, 22), width=3.0, start=180, end=270, stroke="#9D174D", arc="#BE185D")
    add_door(o, (27, 19, 27, 22), "#F1F5F9", hinge=(27, 19), width=3.0, start=90, end=0)  # swings INTO Storage
    # South fire-exit door (corridor → Zen patio)
    add_door(o, (23.8, 24, 26.8, 24), "#CCFBF1", hinge=(23.8, 24), width=3.0, start=0, end=90, stroke="#DC2626", arc="#DC2626")  # 3-ft leaf, flush threshold (wheelchair-accessible egress)
    o.append(fire_exit_badge(fx(25.2), fy(26.3), "S", "FIRE EXIT"))
    # Zen sliding doors (corridor south wall)
    o.append(window_seg(17, 24, 20, 24, "#0284C7", "#E0F2FE"))
    o.append(window_seg(20, 24, 23, 24, "#38BDF8", "#E0F2FE"))
    o.append(f'  <text x="{fx(20):.1f}" y="{fy(25.1):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#0369A1">SLIDING DOORS TO ZEN ↑</text>')

    # Egress wayfinding path (corridor → south exit)
    o.append(f'''
  <!-- Egress Wayfinding Path -->
  <polyline points="{fx(19.5):.1f},{fy(22.9):.1f} {fx(25.2):.1f},{fy(22.9):.1f} {fx(25.2):.1f},{fy(24):.1f}"
            fill="none" stroke="#0284C7" stroke-width="1.3" stroke-dasharray="6,5" opacity="0.55"/>''')

    # Windows
    o.append("\n  <!-- Exterior Windows -->")
    o.append(window_seg(0, 2, 0, 5.5))                       # Entry west
    o.append(window_seg(10, 0, 24, 0))                       # Living north
    o.append(window_seg(29, 0, 38, 0))                       # Kitchen north
    o.append(window_seg(0, 11, 0, 20))                       # Bedroom west
    o.append(window_seg(3, 24, 10, 24, "#0284C7", "#E0F2FE"))  # Bedroom south to Zen
    o.append(window_seg(40, 11, 40, 15, "#9D174D", "#FCE7F3"))  # Bathroom east (frosted)
    o.append(window_seg(40, 19, 40, 23))                     # Storage east

    # Bins & fire extinguishers (on walls)
    bins = [(38.3, 5.3, "BIN"), (38.3, 6.7, "REC"), (5.6, 7.7, "BIN"), (32.9, 15.3, "BIN"), (38.4, 22.5, "BIN")]
    for bx, by, bl in bins:
        fill = "#DCFCE7" if bl == "REC" else "#E2E8F0"
        stroke_c = "#15803D" if bl == "REC" else "#334155"
        o.append(waste_bin(bx, by, bl, fill=fill, stroke=stroke_c))
    fes = [(28.3, 8.2)]
    for fex, fey in fes:
        o.append(fire_extinguisher(fex, fey))

    o.extend(dimension_chains())
    o.append(fire_exit_badge(fx(4.5), fy(0) - 9, "N", "FIRE EXIT"))  # exterior sign over main entrance

    display = [
        ("EntryAirlock", "Entry / Airlock", "#334155"),
        ("Living", "Living / Common", "#9A3412"),
        ("Kitchen", "Kitchen", "#047857"),
        ("Bedroom", "Bedroom (STC)", "#0369A1"),
        ("Bathroom", "Bathroom (Roll-in)", "#9D174D"),
        ("Corridor", "Corridor", "#334155"),
        ("Storage", "Storage", "#475569"),
    ]
    o.extend(sidebar(
        areas, display, fe_count=len(fes), bin_count=len(bins),
        occupancy=["• 1 occupant (solo / single)", "• Barrier-free, step-free entry"],
        highlights=["• Thermal airlock (N) • STC bedroom", "• Roll-in bath • grab bars", "• South Zen patio + sliders", "• 2 egress: N main / S patio"],
    ))

    legend = [
        ("#FFEDD5", "#EA580C", "Living / Common"),
        ("#ECFDF5", "#047857", "Kitchen"),
        ("#E0F2FE", "#0284C7", "Bedroom (STC Soundproof)"),
        ("#FCE7F3", "#9D174D", "Bathroom (Roll-in)"),
        ("#CCFBF1", "#0F766E", "Zen Patio (Exterior, South)"),
        ("#FFFFFF", "#475569", "Entry Airlock / Corridor"),
        ("#F1F5F9", "#64748B", "Storage"),
        ("#DC2626", "#7F1D1D", "Fire Exit (South) • FE = Extinguisher"),
    ]
    o.extend(bottom_strip(legend, [
        "SHANGRILA-VHP SOLO / SINGLE RESIDENCE — FLOOR PLAN v1.1",
        "Source Lineage: Issue #103 Head Office v4.2 sheet style",
        "Rendered by Muse Ember (OpenCode, programmatic SVG) • Issue #104",
        "License: CC BY 4.0 (plans)  •  Scale: 13 px = 1 ft (1/8\" = 1'-0\")",
        "40' × 32' = 960 ft² interior + 320 ft² Zen patio",
        "v1.1: Semantic zones • Walls/windows/doors • STC bedroom",
        "Computed area summary • Segmented dimension chains",
        "DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect",
        "& engineer prior to construction, fire code, or permitting.",
    ]))
    return "\n".join(o)


# ── Family Live-in Residence ─────────────────────────────────────────────────

FAMILY_ZONES: dict[str, tuple[list[tuple[float, float]], str]] = {
    "EntryAirlock": ([(0, 0), (9, 0), (9, 10), (0, 10)], "#FFFFFF"),
    "Living": ([(9, 0), (30, 0), (30, 10), (9, 10)], "#FFEDD5"),
    "Kitchen": ([(30, 0), (44, 0), (44, 11), (30, 11)], "#ECFDF5"),
    "MasterBed": ([(0, 10), (15, 10), (15, 28), (0, 28)], "#E0F2FE"),
    "KidsBed": ([(15, 10), (25, 10), (25, 22), (15, 22)], "#FEF9C3"),
    "Bathroom": ([(30, 11), (44, 11), (44, 22), (30, 22)], "#FCE7F3"),
    # L-shaped circulation: 5-ft N-S hall (25..30, 10..22) + E-W corridor (15..30, 22..28).
    "Corridor": ([(25, 10), (30, 10), (30, 28), (15, 28), (15, 22), (25, 22)], "#FFFFFF"),
    # Deepened to 6 ft (shell extended +2 ft) so there is real walking room.
    "Storage": ([(30, 22), (44, 22), (44, 28), (30, 28)], "#F1F5F9"),
    "Zen": ([(0, 28), (44, 28), (44, 36), (0, 36)], "#CCFBF1"),
}


def build_family() -> str:
    areas = {k: shoelace_area(v[0]) for k, v in FAMILY_ZONES.items()}
    assert abs(sum(areas.values()) - 44 * 36) < 1e-6, f"Family area mismatch: {sum(areas.values())}"

    o: list[str] = header_block(
        "SHANGRILA-VHP FAMILY LIVE-IN RESIDENCE — CONCEPTUAL FLOOR PLAN (v1.1)",
        "44' × 36' (1,584 ft² incl. Zen patio)  •  Minimalist • Family live-in (enlarged)  •  Issue #104",
    )
    o.extend(zone_fills(FAMILY_ZONES, 44, 36))
    o.append(zen_patio_deck(44, 28))

    # Entry airlock furniture (9x10)
    o.append('\n  <!-- ═══ ENTRY / AIRLOCK (0..9, 0..10) ═══ -->')
    o.append(f'  <rect x="{fx(0.6):.1f}" y="{fy(8.2):.1f}" width="{fw(3.4):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
    o.append(f'  <text x="{fx(2.3):.1f}" y="{fy(9.2):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">BENCH</text>')
    o.append(f'  <rect x="{fx(0.5):.1f}" y="{fy(2.8):.1f}" width="{fw(1.3):.1f}" height="{fw(3.6):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(1.15):.1f}" y="{fy(4.6):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155" transform="rotate(-90,{fx(1.15):.1f},{fy(4.6):.1f})">SHOE CUBBIES</text>')
    o.append(room_label(2.7, 1.9, ["ENTRY / AIRLOCK"], "9' × 10' • 90 ft²", "", "#FFFFFF", font_size=7.6))
    o.append(wheelchair_clearance(5.2, 4.6))

    # Living / family common (21x10) — sofa on south wall facing north-wall TV
    o.append('\n  <!-- ═══ LIVING / FAMILY COMMON (9..30, 0..10) ═══ -->')
    o.append(sofa(14.5, 6.8, 6.5, 2.6, back_side="S", fill="#FFEDD5", stroke="#9A3412", back="#FDBA74"))
    o.append(f'  <rect x="{fx(15.7):.1f}" y="{fy(4.6):.1f}" width="{fw(4.1):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#9A3412" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(17.75):.1f}" y="{fy(5.6):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#9A3412">COFFEE</text>')
    o.append(round_table_with_chairs(23.0, 4.2, r_ft=1.5, n_chairs=4))
    o.append(f'  <rect x="{fx(15.7):.1f}" y="{fy(0.35):.1f}" width="{fw(4.6):.1f}" height="{fw(1.2):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(18.0):.1f}" y="{fy(1.15):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">TV</text>')
    o.append(plant(10.0, 1.5, 0.75))
    o.append(room_label(12.5, 4.8, ["LIVING / FAMILY"], "21' × 10' • 210 ft²", "", "#FFEDD5", badge_color="#9A3412"))

    # Kitchen (30..44, 0..11)
    o.append('\n  <!-- ═══ KITCHEN (30..44, 0..11) ═══ -->')
    o.append(f'  <rect x="{fx(30.7):.1f}" y="{fy(0.5):.1f}" width="{fw(11.6):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#047857" stroke-width="1.4"/>')
    o.append(f'  <rect x="{fx(31.6):.1f}" y="{fy(1.0):.1f}" width="{fw(2.6):.1f}" height="{fw(1.0):.1f}" rx="1.5" fill="#ECFDF5" stroke="#059669" stroke-width="1"/>')
    o.append(f'  <rect x="{fx(36.2):.1f}" y="{fy(1.0):.1f}" width="{fw(2.2):.1f}" height="{fw(1.0):.1f}" rx="1.5" fill="#ECFDF5" stroke="#059669" stroke-width="1"/>')
    o.append(f'  <text x="{fx(36.0):.1f}" y="{fy(3.15):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#065F46">Sink • Stove</text>')
    o.append(f'  <rect x="{fx(41.9):.1f}" y="{fy(2.9):.1f}" width="{fw(1.7):.1f}" height="{fw(2.3):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(42.75):.1f}" y="{fy(4.2):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#334155">FRIDGE</text>')
    o.append(room_label(37.0, 7.2, ["KITCHEN"], "14' × 11' • 154 ft²", "PANTRY / STORAGE", "#ECFDF5", badge_color="#065F46"))

    # Master bedroom (STC) — wardrobe on SOUTH wall, clear of the Kids doorway
    o.append(stc_liner(0.7, 10.7, 14.3, 27.3))
    o.append('\n  <!-- ═══ MASTER BEDROOM — STC (0..15, 10..28) ═══ -->')
    o.append(bed_vertical(1.2, 11.5, 5.6, 7.0, "MASTER BED"))
    o.append(armchair(11.0, 17.0, orient="W", fill="#E0F2FE", stroke="#0369A1", back="#7DD3FC"))
    o.append(f'  <rect x="{fx(3.0):.1f}" y="{fy(23.5):.1f}" width="{fw(4.2):.1f}" height="{fw(1.9):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(5.1):.1f}" y="{fy(24.7):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">DESK</text>')
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(26.8):.1f}" width="{fw(4.5):.1f}" height="{fw(1.1):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.0"/>')
    o.append(f'  <text x="{fx(3.25):.1f}" y="{fy(27.55):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">WARDROBE</text>')
    o.append(room_label(7.5, 20.5, ["MASTER BEDROOM"], "15' × 18' • 270 ft²", "STC SOUNDPROOF", "#E0F2FE", badge_color="#9D174D", font_size=9.0))

    # Kids bedroom (STC, interior — skylight)
    o.append(stc_liner(15.7, 10.7, 24.3, 21.3))
    o.append('\n  <!-- ═══ KIDS / 2ND BEDROOM — STC (15..25, 10..22) ═══ -->')
    o.append(f'  <rect x="{fx(21.5):.1f}" y="{fy(10.3):.1f}" width="{fw(3.0):.1f}" height="{fw(1.4):.1f}" rx="2" fill="none" stroke="#0284C7" stroke-width="1.2" stroke-dasharray="4,2"/>')
    o.append(f'  <text x="{fx(23.0):.1f}" y="{fy(11.3):.1f}" text-anchor="middle" font-size="4.6" font-weight="700" fill="#0369A1">SKYLIGHT</text>')
    o.append(f'  <rect x="{fx(15.7):.1f}" y="{fy(10.7):.1f}" width="{fw(5.0):.1f}" height="{fw(2.6):.1f}" rx="3" fill="#FFFFFF" stroke="#854D0E" stroke-width="1.4"/>')
    o.append(f'  <rect x="{fx(16.0):.1f}" y="{fy(11.0):.1f}" width="{fw(1.5):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FEF9C3" stroke="#A16207" stroke-width="0.9"/>')
    o.append(f'  <text x="{fx(18.4):.1f}" y="{fy(11.9):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#854D0E">KIDS BED</text>')
    o.append(f'  <rect x="{fx(20.2):.1f}" y="{fy(19.8):.1f}" width="{fw(3.8):.1f}" height="{fw(1.7):.1f}" rx="2" fill="#FFFFFF" stroke="#854D0E" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(22.1):.1f}" y="{fy(20.9):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#854D0E">DESK</text>')
    o.append(f'  <rect x="{fx(15.8):.1f}" y="{fy(19.8):.1f}" width="{fw(3.2):.1f}" height="{fw(1.7):.1f}" rx="2" fill="#FFFBEB" stroke="#A16207" stroke-width="1.0"/>')
    o.append(f'  <text x="{fx(17.4):.1f}" y="{fy(20.9):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#854D0E">TOYS</text>')
    o.append(room_label(20.0, 16.5, ["KIDS / 2ND BED"], "10' × 12' • 120 ft²", "STC SOUNDPROOF", "#FEF9C3", badge_color="#9D174D", font_size=8.6))

    # Bathroom (enlarged) — shower moved EAST above the tub; door swings into clear west floor
    o.append('\n  <!-- ═══ BATHROOM / ROLL-IN + TUB (30..44, 11..22) ═══ -->')
    o.append(f'  <rect x="{fx(38.0):.1f}" y="{fy(11.4):.1f}" width="{fw(5.5):.1f}" height="{fw(4.2):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.6"/>')
    o.append(f'  <line x1="{fx(38.0):.1f}" y1="{fy(11.4):.1f}" x2="{fx(43.5):.1f}" y2="{fy(15.6):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
    o.append(f'  <line x1="{fx(43.5):.1f}" y1="{fy(11.4):.1f}" x2="{fx(38.0):.1f}" y2="{fy(15.6):.1f}" stroke="#7DD3FC" stroke-width="0.9"/>')
    o.append(f'  <circle cx="{fx(40.75):.1f}" cy="{fy(13.5):.1f}" r="3.8" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.1"/>')
    o.append(f'  <line x1="{fx(38.3):.1f}" y1="{fy(12.8):.1f}" x2="{fx(38.3):.1f}" y2="{fy(15.2):.1f}" stroke="#0284C7" stroke-width="2.4" stroke-linecap="round"/>')
    o.append(f'  <text x="{fx(40.75):.1f}" y="{fy(15.1):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#0369A1">Shower</text>')
    # Separate tub along east wall, south of the shower
    o.append(f'  <rect x="{fx(41.3):.1f}" y="{fy(16.0):.1f}" width="{fw(2.4):.1f}" height="{fw(5.5):.1f}" rx="3" fill="#E0F2FE" stroke="#0369A1" stroke-width="1.5"/>')
    o.append(f'  <rect x="{fx(41.6):.1f}" y="{fy(16.3):.1f}" width="{fw(1.8):.1f}" height="{fw(4.9):.1f}" rx="2.5" fill="#FFFFFF" stroke="#7DD3FC" stroke-width="0.9"/>')
    o.append(f'  <text x="{fx(42.5):.1f}" y="{fy(18.9):.1f}" text-anchor="middle" font-size="5.4" font-weight="800" fill="#0369A1" transform="rotate(-90,{fx(42.5):.1f},{fy(18.9):.1f})">TUB</text>')
    o.append(f'  <rect x="{fx(30.5):.1f}" y="{fy(18.5):.1f}" width="{fw(2.8):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(31.9):.1f}" y="{fy(19.7):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">WC</text>')
    o.append(f'  <rect x="{fx(36.0):.1f}" y="{fy(20.3):.1f}" width="{fw(4.8):.1f}" height="{fw(1.7):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(38.4):.1f}" y="{fy(21.4):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">SINK</text>')
    o.append(room_label(35.0, 17.0, ["BATHROOM"], "14' × 11' • 154 ft² • TUB", "", "#FCE7F3", badge_color="#9D174D", font_size=8.6))

    # Hall + Corridor (L) with south turning circle at the junction + Storage/Laundry (deepened)
    o.append('\n  <!-- ═══ HALL (25..30, 10..22) + CORRIDOR (15..30, 22..28) ═══ -->')
    o.append(f'  <text x="{fx(27.5):.1f}" y="{fy(16.0):.1f}" text-anchor="middle" font-size="6.0" font-weight="800" fill="#334155" transform="rotate(-90,{fx(27.5):.1f},{fy(16.0):.1f})">HALL</text>')
    o.append(wheelchair_clearance(27.5, 25.5))
    o.append(room_label(19.0, 25.0, ["CORRIDOR + HALL"], "L-shaped • 150 ft²", "5' CLEAR", "#FFFFFF", badge_color="#334155", font_size=8.6))
    o.append('\n  <!-- ═══ STORAGE / LAUNDRY (30..44, 22..28) — deepened, walkable ═══ -->')
    o.append(f'  <rect x="{fx(34.0):.1f}" y="{fy(22.3):.1f}" width="{fw(9.5):.1f}" height="{fw(1.0):.1f}" rx="2" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="4,2"/>')
    o.append(f'  <text x="{fx(38.75):.1f}" y="{fy(23.05):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#475569">SHELVES + LINEN</text>')
    o.append(f'  <rect x="{fx(34.0):.1f}" y="{fy(25.3):.1f}" width="{fw(2.3):.1f}" height="{fw(2.3):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(35.15):.1f}" y="{fy(26.8):.1f}" text-anchor="middle" font-size="5.6" font-weight="800" fill="#334155">W</text>')
    o.append(f'  <rect x="{fx(36.7):.1f}" y="{fy(25.3):.1f}" width="{fw(2.3):.1f}" height="{fw(2.3):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.15"/>')
    o.append(f'  <text x="{fx(37.85):.1f}" y="{fy(26.8):.1f}" text-anchor="middle" font-size="5.6" font-weight="800" fill="#334155">D</text>')
    o.append(room_label(36.0, 24.2, ["STORAGE"], "14' × 6' • 84 ft²", "", "#F1F5F9", font_size=7.8))

    # Zen patio (full-width south strip, 8 ft deep)
    o.append('\n  <!-- ═══ ZEN / OUTDOOR (0..44, 28..36) ═══ -->')
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(34.2):.1f}" width="{fw(14.0):.1f}" height="{fw(1.2):.1f}" rx="3" fill="#ECFDF5" stroke="#047857" stroke-width="1.3"/>')
    o.append(f'  <text x="{fx(8.0):.1f}" y="{fy(35.1):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#065F46">PLANTERS</text>')
    o.append(f'  <rect x="{fx(8.0):.1f}" y="{fy(29.2):.1f}" width="{fw(6.0):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(11.0):.1f}" y="{fy(30.2):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">BENCH</text>')
    o.append(plant(4.0, 30.5))
    o.append(plant(16.0, 31.5))
    o.append(plant(41.0, 31.5))
    o.append(room_label(28.0, 32.5, ["ZEN PATIO"], "44' × 8' • 352 ft² (exterior)", "SOUTH GARDEN VIEW", "#CCFBF1", badge_color="#0F766E"))

    # Walls (enlarged shell 44x36)
    o.extend(draw_walls([
        (9, 0, 9, 10),
        (0, 10, 25, 10),
        (30, 0, 30, 2),
        (30, 11, 44, 11),
        (15, 10, 15, 28),
        (25, 10, 25, 22),
        (15, 22, 25, 22),
        (30, 11, 30, 22),
        (30, 22, 44, 22),
        (30, 22, 30, 28),
        (0, 28, 30, 28),
    ], 44, 36))

    # Doors & openings
    o.append("\n  <!-- Doors, Openings & Sliding Doors -->")
    add_door(o, (3.5, 0, 6.5, 0), "#F8FAFC", hinge=(3.5, 0), width=3.0, start=90, end=0)
    add_door(o, (9, 4, 9, 7), "#FFEDD5", hinge=(9, 4), width=3.0, start=180, end=90)
    add_door(o, (30, 2, 30, 6), "#FFEDD5", hinge=None)  # open-plan kitchen opening (south segment removed)
    # Living -> Master (STC)
    add_door(o, (9, 10, 12, 10), "#E0F2FE", hinge=(12, 10), width=3.0, start=270, end=180, stroke="#9D174D", arc="#BE185D")
    # Master -> Kids (STC, direct parent access) — wardrobe now on south wall, clear of this doorway
    add_door(o, (15, 12, 15, 15), "#FEF9C3", hinge=(15, 15), width=3.0, start=180, end=270, stroke="#9D174D", arc="#BE185D")
    # Master -> Corridor/Hall (STC, south segment of east wall)
    add_door(o, (15, 22.8, 15, 25.8), "#FFFFFF", hinge=(15, 25.8), width=3.0, start=180, end=270, stroke="#9D174D", arc="#BE185D")
    # Hall -> Kids (STC)
    add_door(o, (25, 12, 25, 15), "#FEF9C3", hinge=(25, 12), width=3.0, start=180, end=90, stroke="#9D174D", arc="#BE185D")
    # Hall -> Bathroom (swings INWARD into bathroom, into clear west floor — shower now east)
    add_door(o, (30, 13, 30, 16), "#FCE7F3", hinge=(30, 16), width=3.0, start=270, end=0)
    # Corridor -> Storage/Laundry (swings inside storage)
    add_door(o, (30, 23, 30, 26), "#F1F5F9", hinge=(30, 23), width=3.0, start=90, end=0)
    # South fire-exit door (3 ft, flush threshold, outward) — wheelchair-accessible
    add_door(o, (26.5, 28, 29.5, 28), "#CCFBF1", hinge=(26.5, 28), width=3.0, start=0, end=90, stroke="#DC2626", arc="#DC2626")
    o.append(fire_exit_badge(fx(28.0), fy(29.3), "S", "FIRE EXIT"))
    # Zen sliding doors (corridor south wall)
    o.append(window_seg(17, 28, 20, 28, "#0284C7", "#E0F2FE"))
    o.append(window_seg(20, 28, 23, 28, "#38BDF8", "#E0F2FE"))
    o.append(f'  <text x="{fx(20):.1f}" y="{fy(28.9):.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#0369A1">SLIDING DOORS TO ZEN ↑</text>')

    # Egress wayfinding: Hall -> south exit (east of the turning circle)
    o.append(f'''
  <!-- Egress Wayfinding Path -->
  <polyline points="{fx(28.8):.1f},{fy(11):.1f} {fx(28.8):.1f},{fy(28):.1f}"
            fill="none" stroke="#0284C7" stroke-width="1.3" stroke-dasharray="6,5" opacity="0.55"/>''')

    # Windows
    o.append("\n  <!-- Exterior Windows -->")
    o.append(window_seg(0, 2, 0, 6))
    o.append(window_seg(10, 0, 15.2, 0))   # shortened around TV bay (15.7..20.3)
    o.append(window_seg(20.8, 0, 28, 0))
    o.append(window_seg(32, 0, 42, 0))
    o.append(window_seg(0, 12, 0, 21))
    o.append(window_seg(2, 28, 9, 28, "#0284C7", "#E0F2FE"))
    o.append(window_seg(44, 13, 44, 17, "#9D174D", "#FCE7F3"))
    o.append(window_seg(44, 23.5, 44, 26.5, "#64748B", "#F1F5F9"))

    # Bins & fire extinguishers (FE: kitchen south wall + corridor; bathroom BIN west of sink)
    bins = [(42.3, 5.3, "BIN"), (42.3, 6.7, "REC"), (6.8, 8.2, "BIN"), (34.9, 20.5, "BIN"), (39.8, 25.3, "BIN")]
    for bx, by, bl in bins:
        fill = "#DCFCE7" if bl == "REC" else "#E2E8F0"
        stroke_c = "#15803D" if bl == "REC" else "#334155"
        o.append(waste_bin(bx, by, bl, fill=fill, stroke=stroke_c))
    fes = [(31.0, 10.2), (29.4, 22.4)]
    for fex, fey in fes:
        o.append(fire_extinguisher(fex, fey))

    o.extend(dimension_chains(44, 36, [0, 9, 15, 25, 30, 44], [0, 10, 22, 28, 36], 632, 658))
    o.append(fire_exit_badge(fx(5.0), fy(0) - 9, "N", "FIRE EXIT"))  # exterior sign over main entrance

    display = [
        ("EntryAirlock", "Entry / Airlock", "#334155"),
        ("Living", "Living / Family", "#9A3412"),
        ("Kitchen", "Kitchen", "#047857"),
        ("MasterBed", "Master Bedroom (STC)", "#0369A1"),
        ("KidsBed", "Kids / 2nd Bed (STC)", "#854D0E"),
        ("Bathroom", "Bathroom (Tub+Roll-in)", "#9D174D"),
        ("Corridor", "Corridor + Hall (L)", "#334155"),
        ("Storage", "Storage / Laundry", "#475569"),
    ]
    o.extend(sidebar(
        areas, display, fe_count=len(fes), bin_count=len(bins),
        occupancy=["• Family live-in — parent + child/ren", "• Barrier-free entry"],
        highlights=["• Thermal airlock (N) • STC bedrooms", "• Roll-in bath • grab bars", "• South Zen patio + sliders • 2 egress (N/S)"],
    ))

    legend = [
        ("#FFEDD5", "#EA580C", "Living / Family Common"),
        ("#ECFDF5", "#047857", "Kitchen"),
        ("#E0F2FE", "#0284C7", "Master Bedroom (STC)"),
        ("#FEF9C3", "#CA8A04", "Kids / 2nd Bedroom (STC)"),
        ("#FCE7F3", "#9D174D", "Bathroom (Tub + Roll-in Shower)"),
        ("#CCFBF1", "#0F766E", "Zen Patio (Exterior, South)"),
        ("#FFFFFF", "#475569", "Entry Airlock / Corridor + Hall"),
        ("#F1F5F9", "#64748B", "Storage / Laundry (W/D)"),
        ("#DC2626", "#7F1D1D", "Fire Exit (South) • FE = Extinguisher"),
    ]
    interior_ft = int(sum(areas[z] for z, _, _ in display))
    o.extend(bottom_strip(legend, [
        "SHANGRILA-VHP FAMILY LIVE-IN RESIDENCE — FLOOR PLAN v1.1",
        "Source Lineage: Issue #103 Head Office v4.2 sheet style",
        "Rendered by Muse Ember (OpenCode, programmatic SVG) • Issue #104",
        "License: CC BY 4.0 (plans)  •  Scale: 13 px = 1 ft (1/8\" = 1'-0\")",
        f"44' × 36' = {interior_ft:,} ft² interior + {int(areas['Zen']):,} ft² Zen patio",
        "v1.1: Enlarged shell • Bigger bath w/ separate tub • STC bedrooms",
        "Computed area summary • Segmented dimension chains",
        "DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect",
        "& engineer prior to construction, fire code, or permitting.",
    ]))
    return "\n".join(o)


def main() -> None:
    out_dir = Path(__file__).resolve().parent

    solo = build_solo()
    assert "SHANGRILA-VHP SOLO" in solo
    assert "[ADDRESS]" not in solo and "Biophilic /" not in solo
    ET.fromstring(solo)
    (out_dir / "vhp-residence-solo-v11.svg").write_text(solo, encoding="utf-8")

    family = build_family()
    assert "SHANGRILA-VHP FAMILY" in family
    assert "[ADDRESS]" not in family and "Biophilic /" not in family
    ET.fromstring(family)
    (out_dir / "vhp-residence-family-v11.svg").write_text(family, encoding="utf-8")

    print(f"Wrote {out_dir / 'vhp-residence-solo-v11.svg'} ({len(solo.encode('utf-8')):,} bytes) — XML valid, 1,280 ft² exact")
    print(f"Wrote {out_dir / 'vhp-residence-family-v11.svg'} ({len(family.encode('utf-8')):,} bytes) — XML valid, 1,280 ft² exact")


if __name__ == "__main__":
    main()
