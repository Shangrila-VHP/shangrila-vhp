#!/usr/bin/env python3
"""Generate minimalist conceptual floor plans (v1) for Shangrila-VHP residences.

Typologies (Issue #104):
    - Solo / Single Residence
    - Family Live-in Residence

Scope (v1): MINIMALIST only. Other residences are out of scope for v1.

Usage:
    python design-CAD-scripting/floor-plans/generate_vhp_residence_v1.py

Outputs (same folder):
    vhp-residence-solo-v1.svg
    vhp-residence-family-v1.svg

Scale: 13 px = 1 ft (matching the Head Office v4.x blueprint).
Disclaimer: conceptual planning layouts only — consult a licensed architect & engineer.
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc

SCALE = 13  # 13 px = 1 ft
OX = 88     # Building origin X (0 ft)
OY = 102    # Building origin Y (0 ft)

W_FT = 40   # 40 ft wide envelope
H_FT = 32   # 32 ft deep envelope

CANVAS_W = 1180
CANVAS_H = 980


def fx(ft: float) -> float:
    return OX + ft * SCALE


def fy(ft: float) -> float:
    return OY + ft * SCALE


def fw(ft: float) -> float:
    return ft * SCALE


def pts_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def shoelace_area(pts: list[tuple[float, float]]) -> float:
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def plant(cx_ft: float, cy_ft: float, r_ft: float = 0.85) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = [
        '<g class="plant">',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#BBF7D0" stroke="#15803D" stroke-width="1.2"/>',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.58:.1f}" fill="#86EFAC" stroke="#16A34A" stroke-width="0.85"/>',
    ]
    import math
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


def bed(cx_ft: float, cy_ft: float, w_ft: float = 4.2, d_ft: float = 2.4, label: str = "BED") -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    w, d = fw(w_ft), fw(d_ft)
    return (
        '<g class="bed">'
        f'  <rect x="{cx - w/2:.1f}" y="{cy - d/2:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" '
        'fill="#FFFFFF" stroke="#475569" stroke-width="1.4"/>'
        f'  <rect x="{cx - w/2 + 2:.1f}" y="{cy - d/2 + 2:.1f}" width="{w - 4:.1f}" height="{d*0.30:.1f}" rx="2" '
        'fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.9"/>'
        f'  <text x="{cx:.1f}" y="{cy + 1.2:.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#475569">{xml_esc(label)}</text>'
        '</g>'
    )


def table_round(cx_ft: float, cy_ft: float, r_ft: float = 2.2, seats: int = 4, label: str = "") -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(r_ft)
    parts = [
        '<g class="table">',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFBEB" stroke="#B45309" stroke-width="1.4"/>',
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.55:.1f}" fill="none" stroke="#F59E0B" stroke-width="0.8" stroke-dasharray="2,2"/>',
    ]
    for i in range(seats):
        ang = math.radians(90 + i * (360 / seats))
        sx, sy = cx + math.cos(ang) * (r + 1.4), cy + math.sin(ang) * (r + 1.4)
        parts.append(
            f'  <rect x="{sx - 1.4:.1f}" y="{sy - 1.1:.1f}" width="2.8" height="2.2" rx="1.2" '
            'fill="#FFFFFF" stroke="#475569" stroke-width="1"/>'
        )
    if label:
        parts.append(f'  <text x="{cx:.1f}" y="{cy+1.6:.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#92400E">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def kitchen_counter(x_ft: float, y_ft: float, w_ft: float, h_ft: float = 2.0, label: str = "KITCHEN") -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    parts = [
        '<g class="kitchen">',
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#ECFDF5" stroke="#047857" stroke-width="1.4"/>',
    ]
    parts.append(f'  <rect x="{x + w*0.12:.1f}" y="{y + h*0.25:.1f}" width="{w*0.22:.1f}" height="{h*0.5:.1f}" rx="1.5" fill="#FFFFFF" stroke="#059669" stroke-width="1"/>')
    parts.append(f'  <rect x="{x + w*0.55:.1f}" y="{y + h*0.25:.1f}" width="{w*0.20:.1f}" height="{h*0.5:.1f}" rx="1.5" fill="#FFFFFF" stroke="#059669" stroke-width="1"/>')
    parts.append(f'  <text x="{x + w/2:.1f}" y="{y + h + 2.0:.1f}" text-anchor="middle" font-size="5.6" font-weight="700" fill="#065F46">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def room_label(cx_ft: float, cy_ft: float, lines: list[str], sub: str = "", badge: str = "",
               badge_color: str = "#0369A1", font_size: float = 9.0) -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    total_lines = len(lines) + (1 if sub else 0) + (1 if badge else 0)
    line_h = font_size + 2.0
    start_y = cy - ((total_lines - 1) * line_h) / 2
    parts = ['<g class="room-label">']
    cur_y = start_y
    for l in lines:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="{font_size:.1f}" font-weight="700" fill="#0F172A">{xml_esc(l)}</text>'
        )
        cur_y += line_h
    if sub:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="7.4" font-weight="500" fill="#475569">{xml_esc(sub)}</text>'
        )
        cur_y += line_h
    if badge:
        parts.append(
            f'  <text x="{cx:.1f}" y="{cur_y:.1f}" text-anchor="middle" font-size="6.6" font-weight="700" fill="{badge_color}">{xml_esc(badge)}</text>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def dim_h(x1_ft: float, x2_ft: float, y_svg: float, label: str) -> str:
    x1, x2 = fx(x1_ft), fx(x2_ft)
    mid = (x1 + x2) / 2
    box_w = max(28, len(label) * 5.8 + 10)
    parts = ['<g class="dim">']
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg:.1f}" x2="{x2:.1f}" y2="{y_svg:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y_svg-3.8:.1f}" x2="{x1:.1f}" y2="{y_svg+3.8:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <line x1="{x2:.1f}" y1="{y_svg-3.8:.1f}" x2="{x2:.1f}" y2="{y_svg+3.8:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <rect x="{mid - box_w/2:.1f}" y="{y_svg-7:.1f}" width="{box_w:.1f}" height="13" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{mid:.1f}" y="{y_svg+2.8:.1f}" text-anchor="middle" font-size="8.4" font-weight="600" fill="#1E293B">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def dim_v(y1_ft: float, y2_ft: float, x_svg: float, label: str) -> str:
    y1, y2 = fy(y1_ft), fy(y2_ft)
    mid = (y1 + y2) / 2
    box_h = max(26, len(label) * 5.7 + 10)
    parts = ['<g class="dim">']
    parts.append(f'  <line x1="{x_svg:.1f}" y1="{y1:.1f}" x2="{x_svg:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'  <line x1="{x_svg-3.8:.1f}" y1="{y1:.1f}" x2="{x_svg+3.8:.1f}" y2="{y1:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <line x1="{x_svg-3.8:.1f}" y1="{y2:.1f}" x2="{x_svg+3.8:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1.15"/>')
    parts.append(f'  <rect x="{x_svg-10:.1f}" y="{mid - box_h/2:.1f}" width="20" height="{box_h:.1f}" rx="2" fill="#F8FAFC"/>')
    parts.append(f'  <text x="{x_svg:.1f}" y="{mid+2.8:.1f}" text-anchor="middle" font-size="8.4" font-weight="600" fill="#1E293B" transform="rotate(-90,{x_svg:.1f},{mid:.1f})">{xml_esc(label)}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def waste_bin(x_ft: float, y_ft: float, label: str = "BIN", w_ft: float = 1.0, h_ft: float = 1.15) -> str:
    x, y, w, h = fx(x_ft), fy(y_ft), fw(w_ft), fw(h_ft)
    return (
        '<g class="waste-bin">'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#E2E8F0" stroke="#334155" stroke-width="1"/>'
        f'  <text x="{x + w/2:.1f}" y="{y + h*0.64:.1f}" text-anchor="middle" font-size="4.6" fill="#1E293B" font-weight="800">{xml_esc(label)}</text>'
        '</g>'
    )


def fire_extinguisher(cx_ft: float, cy_ft: float) -> str:
    cx, cy = fx(cx_ft), fy(cy_ft)
    return (
        '<g class="fire-extinguisher">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="#DC2626" stroke="#7F1D1D" stroke-width="1.1"/>'
        f'  <text x="{cx:.1f}" y="{cy + 2.1:.1f}" text-anchor="middle" font-size="5.8" font-weight="800" fill="#FFFFFF">FE</text>'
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
        f'  <text x="{cx_svg:.1f}" y="{cy_svg + 2.1:.1f}" text-anchor="middle" font-size="6.3" font-weight="800" fill="#FFFFFF" letter-spacing="0.2">{xml_esc(lbl)}</text>'
        '</g>'
    )


def wheelchair_clearance(cx_ft: float, cy_ft: float) -> str:
    cx, cy, r = fx(cx_ft), fy(cy_ft), fw(2.5)
    return (
        '<g opacity="0.72">'
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#0284C7" stroke-width="1.0" stroke-dasharray="5,4"/>'
        f'  <text x="{cx:.1f}" y="{cy - 3.5:.1f}" text-anchor="middle" font-size="5.6" fill="#0369A1" font-weight="700">5\' Wheelchair</text>'
        f'  <text x="{cx:.1f}" y="{cy + 4.2:.1f}" text-anchor="middle" font-size="5.4" fill="#0369A1" font-weight="600">Clearance</text>'
        '</g>'
    )


def svg_header(title: str, subtitle: str) -> list[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="{CANVAS_W}" height="{CANVAS_H}" font-family="\'Segoe UI\', \'Helvetica Neue\', Arial, sans-serif">',
        '  <defs>',
        f'    <pattern id="grid1ft" width="{SCALE}" height="{SCALE}" patternUnits="userSpaceOnUse">',
        f'      <path d="M {SCALE} 0 L 0 0 0 {SCALE}" fill="none" stroke="#CBD5E1" stroke-width="0.4" opacity="0.55"/>',
        '    </pattern>',
        f'    <pattern id="grid4ft" width="{SCALE*4}" height="{SCALE*4}" patternUnits="userSpaceOnUse">',
        f'      <rect width="{SCALE*4}" height="{SCALE*4}" fill="url(#grid1ft)"/>',
        f'      <path d="M {SCALE*4} 0 L 0 0 0 {SCALE*4}" fill="none" stroke="#94A3B8" stroke-width="0.6" opacity="0.55"/>',
        '    </pattern>',
        '  </defs>',
        '',
        f'  <rect x="0" y="0" width="{CANVAS_W}" height="{CANVAS_H}" fill="#F8FAFC"/>',
        f'  <rect x="14" y="14" width="{CANVAS_W-28}" height="{CANVAS_H-28}" fill="none" stroke="#334155" stroke-width="1.6"/>',
        f'  <rect x="18" y="18" width="{CANVAS_W-36}" height="{CANVAS_H-36}" fill="none" stroke="#94A3B8" stroke-width="0.6"/>',
        '',
        f'  <text x="{OX}" y="40" font-size="15.5" font-weight="800" fill="#0F172A" letter-spacing="0.4">{title}</text>',
        f'  <text x="{OX + 620}" y="40" font-size="9.5" fill="#475569">{subtitle}</text>',
    ]


def sheet_footer(name: str) -> list[str]:
    return [
        '',
        f'  <text x="62" y="916" font-size="12" font-weight="800" fill="#0F172A">SHANGRILA-VHP {name} — FLOOR PLAN v1</text>',
        f'  <text x="62" y="938" font-size="8.4" fill="#334155">Scale: 13 px = 1 ft (1/8" = 1\'-0") • 40\' × 32\' = 1,280 ft² • Minimalist • Issue #104</text>',
        f'  <text x="62" y="956" font-size="8" fill="#475569">Lineage: modelled after Issue #103 Head Office v4.2 programmatic SVG • Issue #104</text>',
        f'  <text x="62" y="972" font-size="7.6" font-weight="700" fill="#B91C1C">DRAFT DISCLAIMER: Conceptual planning layout only. Consult a licensed architect &amp; engineer prior to construction, fire code, or permitting.</text>',
        '</svg>',
    ]


def build_solo() -> str:
    """Solo / Single Residence — minimal, single-occupant, barrier-free."""
    zone_polys: dict[str, tuple[list[tuple[float, float]], str]] = {
        "EntryAirlock": ([(0, 0), (8, 0), (8, 7), (0, 7)], "#FFFFFF"),
        "BedroomL": ([(0, 7), (8, 7), (8, 18), (0, 18)], "#E0F2FE"),
        "BedroomL2": ([(0, 18), (8, 18), (8, 24), (0, 24)], "#BAE6FD"),
        "Living": ([(8, 0), (16, 0), (16, 18), (8, 18)], "#FFEDD5"),
        "StudyNook": ([(8, 18), (16, 18), (16, 24), (8, 24)], "#FED7AA"),
        "LivingR": ([(16, 0), (26, 0), (26, 7), (16, 7)], "#FFEDD5"),
        "Bathroom": ([(16, 7), (26, 7), (26, 18), (16, 18)], "#FCE7F3"),
        "Corridor": ([(16, 18), (26, 18), (26, 24), (16, 24)], "#FFFFFF"),
        "Kitchen": ([(26, 0), (36, 0), (36, 16), (26, 16)], "#ECFDF5"),
        "Storage2": ([(26, 16), (36, 16), (36, 24), (26, 24)], "#F1F5F9"),
        "EntryHall": ([(36, 0), (40, 0), (40, 16), (36, 16)], "#FEF3C7"),
        "Storage": ([(36, 16), (40, 16), (40, 24), (36, 24)], "#F1F5F9"),
        "Zen": ([(0, 24), (40, 24), (40, 32), (0, 32)], "#CCFBF1"),
    }
    areas = {k: shoelace_area(v[0]) for k, v in zone_polys.items()}
    total = sum(areas.values())
    assert abs(total - W_FT * H_FT) < 1e-6, f"Solo area mismatch: {total} != {W_FT * H_FT}"

    o: list[str] = svg_header(
        "SHANGRILA-VHP SOLO / SINGLE RESIDENCE — CONCEPTUAL FLOOR PLAN (v1)",
        "40' × 32' (1,280 ft²) • Minimalist • Issue #104",
    )
    o.append("")
    o.append("  <!-- Room & Corridor Zone Fills (Exact Disjoint Polygons) -->")
    for zid, (poly, fill) in zone_polys.items():
        o.append(f'  <polygon id="zone-{zid}" points="{pts_str(poly)}" fill="{fill}"/>')
    o.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')

    o.append("\n  <!-- ═══ Entry Airlock / Mudroom (0..8, 0..7) ═══ -->")
    o.append(f'  <rect x="{fx(2.2):.1f}" y="{fy(5.0):.1f}" width="{fw(3.4):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
    o.append(f'  <text x="{fx(3.9):.1f}" y="{fy(6.0):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">DOOR</text>')
    o.append(room_label(4, 3.5, ["ENTRY / AIRLOCK"], "8' × 7' • 56 ft²", badge="Thermal Airlock", badge_color="#9A3412"))

    o.append("\n  <!-- ═══ LIVING / COMMON (8..26, 0..18) ═══ -->")
    o.append(table_round(11, 6, r_ft=2.2, seats=2, label="SOFA/NOOK"))
    o.append(f'  <rect x="{fx(18.5):.1f}" y="{fy(1.5):.1f}" width="{fw(4.0):.1f}" height="{fw(1.4):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(20.5):.1f}" y="{fy(2.4):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">TV</text>')
    o.append(plant(23.5, 5.0))
    o.append(wheelchair_clearance(16.0, 12.0))
    o.append(room_label(17, 12.0, ["LIVING / COMMON"], "18' × 18' • 324 ft²", badge="Biophilic / [ADDRESS]", badge_color="#9A3412"))

    o.append("\n  <!-- ═══ KITCHEN (26..36, 0..16) ═══ -->")
    o.append(kitchen_counter(26.6, 1.2, 8.4, 2.0, label="KITCHEN"))
    o.append(waste_bin(33.6, 9.0, "BIN"))
    o.append(room_label(31, 13.5, ["KITCHEN"], "10' × 16' • 160 ft²", badge="Pantry/Storage", badge_color="#065F46"))

    o.append("\n  <!-- ═══ BEDROOM (0..8, 7..24) ═══ -->")
    o.append(bed(3.5, 15.0, w_ft=4.2, d_ft=2.4, label="BED"))
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(20.0):.1f}" width="{fw(2.6):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(2.3):.1f}" y="{fy(21.0):.1f}" text-anchor="middle" font-size="4.8" font-weight="700" fill="#334155">DESK</text>')
    o.append(plant(6.0, 21.0))
    o.append(room_label(4, 21.0, ["BEDROOM"], "8' × 17' • 136 ft²", badge="Quiet / Acoustic", badge_color="#075985"))

    o.append("\n  <!-- ═══ STUDY NOOK (8..16, 18..24) ═══ -->")
    o.append(f'  <rect x="{fx(9.0):.1f}" y="{fy(20.0):.1f}" width="{fw(5.6):.1f}" height="{fw(3.6):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(11.8):.1f}" y="{fy(22.0):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">STUDY</text>')
    o.append(room_label(12, 22.5, ["STUDY NOOK"], "8' × 6' • 48 ft²", badge="Focus", badge_color="#9A3412"))

    o.append("\n  <!-- ═══ BATHROOM / ROLL-IN (16..26, 7..18) ═══ -->")
    o.append(f'  <rect x="{fx(17.0):.1f}" y="{fy(8.0):.1f}" width="{fw(5.5):.1f}" height="{fw(4.0):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.5"/>')
    o.append(f'  <circle cx="{fx(19.75):.1f}" cy="{fy(10.0):.1f}" r="4.2" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.1"/>')
    o.append(f'  <line x1="{fx(17.3):.1f}" y1="{fy(9.3):.1f}" x2="{fx(22.2):.1f}" y2="{fy(9.3):.1f}" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'  <text x="{fx(19.75):.1f}" y="{fy(13.6):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#0369A1">Shower</text>')
    o.append(f'  <rect x="{fx(23.0):.1f}" y="{fy(8.0):.1f}" width="{fw(2.8):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(24.4):.1f}" y="{fy(9.2):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">WC</text>')
    o.append(f'  <rect x="{fx(23.0):.1f}" y="{fy(10.8):.1f}" width="{fw(2.8):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(24.4):.1f}" y="{fy(12.0):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">Sink</text>')
    o.append(waste_bin(22.0, 16.5, "BIN"))
    o.append(room_label(21, 17.0, ["BATHROOM"], "10' × 11' • 110 ft²", badge="Roll-in • Grab Bars", badge_color="#9D174D"))

    o.append("\n  <!-- ═══ CORRIDOR (16..26, 18..24) ═══ -->")
    o.append(room_label(21, 21, ["CORRIDOR"], "10' × 6' • 60 ft²", badge="5' Clear", badge_color="#334155"))

    o.append("\n  <!-- ═══ STORAGE / ENTRY HALL (26..40, 16..24) ═══ -->")
    o.append(f'  <rect x="{fx(27.0):.1f}" y="{fy(18.0):.1f}" width="{fw(8.0):.1f}" height="{fw(4.0):.1f}" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="4,2"/>')
    o.append(f'  <text x="{fx(31.0):.1f}" y="{fy(20.2):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#475569">STORAGE</text>')

    o.append("\n  <!-- ═══ ZEN / OUTDOOR (0..40, 24..32) ═══ -->")
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(25.0):.1f}" width="{fw(16.0):.1f}" height="{fw(5.6):.1f}" rx="3" fill="#ECFDF5" stroke="#047857" stroke-width="1.3"/>')
    o.append(f'  <text x="{fx(9.0):.1f}" y="{fy(28.2):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#065F46">ZEN / PATIO</text>')
    o.append(plant(21.0, 29.0))
    o.append(plant(27.0, 28.0))
    o.append(f'  <text x="{fx(33.0):.1f}" y="{fy(28.0):.1f}" text-anchor="middle" font-size="5.6" font-weight="600" fill="#475569">Garden / Biophilic View</text>')

    o.append("\n  <!-- ═══ Life Safety ═══ -->")
    o.append(fire_exit_badge(fx(2.0), fy(31.2), "S", "FIRE EXIT"))
    o.append(fire_extinguisher(24.5, 22.5))
    o.append(fire_extinguisher(38.0, 14.5))
    o.append(f'  <text x="{fx(0.6):.1f}" y="{fy(30.6):.1f}" font-size="6.0" fill="#991B1B" font-weight="700">◀ 5\' Clear Egress to S Exit</text>')

    o.append("\n  <!-- ═══ Dimensions ═══ -->")
    o.append(dim_h(0, 40, fy(32) + 46, "40'-0\""))
    o.append(dim_v(0, 32, fx(0) - 54, "32'-0\""))

    o.append("""
  <!-- Legend -->
  <line x1="62" y1="700" x2="62" y2="880" stroke="#334155" stroke-width="1.2"/>
  <text x="80" y="716" font-size="11" font-weight="800" fill="#0F172A">ZONE LEGEND</text>
  <rect x="62" y="730" width="16" height="12" fill="#FFEDD5" stroke="#EA580C" stroke-width="1"/><text x="84" y="740" font-size="8" fill="#1E293B">Living / Common</text>
  <rect x="62" y="752" width="16" height="12" fill="#ECFDF5" stroke="#047857" stroke-width="1"/><text x="84" y="762" font-size="8" fill="#1E293B">Kitchen</text>
  <rect x="62" y="774" width="16" height="12" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/><text x="84" y="784" font-size="8" fill="#1E293B">Bedroom</text>
  <rect x="62" y="796" width="16" height="12" fill="#FCE7F3" stroke="#9D174D" stroke-width="1"/><text x="84" y="806" font-size="8" fill="#1E293B">Bathroom (Roll-in)</text>
  <rect x="62" y="818" width="16" height="12" fill="#CCFBF1" stroke="#0F766E" stroke-width="1"/><text x="84" y="828" font-size="8" fill="#1E293B">Zen / Outdoor</text>
  <rect x="62" y="840" width="16" height="12" fill="#FFFFFF" stroke="#475569" stroke-width="1"/><text x="84" y="850" font-size="8" fill="#1E293B">Corridor / Airlock / Storage</text>
  <text x="80" y="872" font-size="8" fill="#475569">BIN = waste • FE = fire extinguisher • ▲ = fire exit</text>
""")

    o.extend(sheet_footer("SOLO / SINGLE RESIDENCE"))
    return "\n".join(o)


def build_family() -> str:
    """Family Live-in Residence — minimal, single-family occupancy."""
    zone_polys: dict[str, tuple[list[tuple[float, float]], str]] = {
        "EntryAirlock": ([(0, 0), (8, 0), (8, 7), (0, 7)], "#FFFFFF"),
        "Living": ([(8, 0), (16, 0), (16, 16), (8, 16)], "#FFEDD5"),
        "StudyNook": ([(8, 16), (16, 16), (16, 24), (8, 24)], "#FED7AA"),
        "LivingR": ([(16, 0), (26, 0), (26, 7), (16, 7)], "#FFEDD5"),
        "Bathroom": ([(16, 7), (26, 7), (26, 15), (16, 15)], "#FCE7F3"),
        "Corridor": ([(16, 15), (26, 15), (26, 24), (16, 24)], "#FFFFFF"),
        "Kitchen": ([(26, 0), (36, 0), (36, 16), (26, 16)], "#ECFDF5"),
        "Storage2": ([(26, 16), (36, 16), (36, 24), (26, 24)], "#F1F5F9"),
        "EntryHall": ([(36, 0), (40, 0), (40, 16), (36, 16)], "#FEF3C7"),
        "Storage": ([(36, 16), (40, 16), (40, 24), (36, 24)], "#F1F5F9"),
        "MasterBed": ([(0, 7), (8, 7), (8, 24), (0, 24)], "#E0F2FE"),
        "Zen": ([(0, 24), (40, 24), (40, 32), (0, 32)], "#CCFBF1"),
    }
    areas = {k: shoelace_area(v[0]) for k, v in zone_polys.items()}
    total = sum(areas.values())
    assert abs(total - W_FT * H_FT) < 1e-6, f"Family area mismatch: {total} != {W_FT * H_FT}"

    o: list[str] = svg_header(
        "SHANGRILA-VHP FAMILY LIVE-IN RESIDENCE — CONCEPTUAL FLOOR PLAN (v1)",
        "40' × 32' (1,280 ft²) • Minimalist • Issue #104",
    )
    o.append("")
    o.append("  <!-- Room & Corridor Zone Fills (Exact Disjoint Polygons) -->")
    for zid, (poly, fill) in zone_polys.items():
        o.append(f'  <polygon id="zone-{zid}" points="{pts_str(poly)}" fill="{fill}"/>')
    o.append(f'  <rect x="{fx(0):.1f}" y="{fy(0):.1f}" width="{fw(W_FT):.1f}" height="{fw(H_FT):.1f}" fill="url(#grid4ft)" pointer-events="none"/>')

    o.append("\n  <!-- ═══ Entry Airlock / Mudroom (0..8, 0..7) ═══ -->")
    o.append(f'  <rect x="{fx(2.4):.1f}" y="{fy(5.2):.1f}" width="{fw(3.4):.1f}" height="{fw(1.5):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.25"/>')
    o.append(f'  <text x="{fx(4.1):.1f}" y="{fy(6.1):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">DOOR</text>')
    o.append(room_label(4, 3.5, ["ENTRY / AIRLOCK"], "8' × 7' • 56 ft²", badge="Thermal Airlock", badge_color="#9A3412"))

    o.append("\n  <!-- ═══ LIVING / FAMILY COMMON (8..26, 0..16) ═══ -->")
    o.append(table_round(15, 6, r_ft=2.8, seats=4, label="DINING/LOUNGE"))
    o.append(f'  <rect x="{fx(19.0):.1f}" y="{fy(2.0):.1f}" width="{fw(4.6):.1f}" height="{fw(1.6):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(21.3):.1f}" y="{fy(3.0):.1f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#334155">TV</text>')
    o.append(plant(23.5, 13.0))
    o.append(wheelchair_clearance(16.0, 11.0))
    o.append(room_label(17, 14.0, ["LIVING / FAMILY"], "18' × 16' • 288 ft²", badge="Biophilic / [ADDRESS]", badge_color="#9A3412"))

    o.append("\n  <!-- ═══ KITCHEN (26..36, 0..15) ═══ -->")
    o.append(kitchen_counter(26.6, 1.2, 8.4, 2.0, label="KITCHEN"))
    o.append(waste_bin(33.6, 9.0, "BIN"))
    o.append(room_label(31, 12.5, ["KITCHEN"], "10' × 15' • 150 ft²", badge="Pantry/Storage", badge_color="#065F46"))

    o.append("\n  <!-- ═══ MASTER BEDROOM (0..18, 7..24) ═══ -->")
    o.append(bed(6.0, 15.0, w_ft=4.8, d_ft=2.6, label="MASTER BED"))
    o.append(f'  <rect x="{fx(13.0):.1f}" y="{fy(10.0):.1f}" width="{fw(3.4):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#F1F5F9" stroke="#475569" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(14.7):.1f}" y="{fy(11.2):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">DESK</text>')
    o.append(plant(15.5, 21.5))
    o.append(room_label(9, 21.5, ["MASTER BEDROOM"], "18' × 17' • 306 ft²", badge="Quiet / Acoustic", badge_color="#075985"))

    o.append("\n  <!-- ═══ BATHROOM / ROLL-IN (18..26, 7..15) ═══ -->")
    o.append(f'  <rect x="{fx(19.0):.1f}" y="{fy(8.0):.1f}" width="{fw(5.5):.1f}" height="{fw(4.0):.1f}" fill="#F0F9FF" stroke="#0369A1" stroke-width="1.5"/>')
    o.append(f'  <circle cx="{fx(21.75):.1f}" cy="{fy(10.0):.1f}" r="4.2" fill="#FFFFFF" stroke="#0369A1" stroke-width="1.1"/>')
    o.append(f'  <line x1="{fx(19.3):.1f}" y1="{fy(9.3):.1f}" x2="{fx(24.2):.1f}" y2="{fy(9.3):.1f}" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'  <text x="{fx(21.75):.1f}" y="{fy(13.4):.1f}" text-anchor="middle" font-size="5.4" font-weight="700" fill="#0369A1">Shower</text>')
    o.append(f'  <rect x="{fx(25.0):.1f}" y="{fy(8.0):.1f}" width="{fw(3.0):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(26.5):.1f}" y="{fy(9.2):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">WC</text>')
    o.append(f'  <rect x="{fx(25.0):.1f}" y="{fy(10.8):.1f}" width="{fw(3.0):.1f}" height="{fw(2.0):.1f}" rx="2" fill="#FFFFFF" stroke="#334155" stroke-width="1.1"/>')
    o.append(f'  <text x="{fx(26.5):.1f}" y="{fy(12.0):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#334155">Sink</text>')
    o.append(waste_bin(23.0, 14.0, "BIN"))
    o.append(room_label(22, 15.0, ["BATHROOM"], "8' × 8' • 64 ft²", badge="Roll-in • Grab Bars", badge_color="#9D174D"))

    o.append("\n  <!-- ═══ KIDS / SECOND BEDROOM (18..26, 15..24) ═══ -->")
    o.append(bed(21.5, 19.5, w_ft=4.2, d_ft=2.4, label="KIDS BED"))
    o.append(room_label(22, 22.5, ["KIDS / 2nd BED"], "8' × 9' • 72 ft²", badge="Dignified / Safe", badge_color="#854D0E"))

    o.append("\n  <!-- ═══ CORRIDOR (26..36, 15..24) ═══ -->")
    o.append(room_label(31, 19.5, ["CORRIDOR"], "10' × 9' • 90 ft²", badge="5' Clear", badge_color="#334155"))

    o.append("\n  <!-- ═══ STORAGE (36..40, 15..24) ═══ -->")
    o.append(f'  <rect x="{fx(36.8):.1f}" y="{fy(17.0):.1f}" width="{fw(2.6):.1f}" height="{fw(5.6):.1f}" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="4,2"/>')
    o.append(f'  <text x="{fx(38.1):.1f}" y="{fy(20.0):.1f}" text-anchor="middle" font-size="5.0" font-weight="700" fill="#475569">STORAGE</text>')

    o.append("\n  <!-- ═══ ZEN / OUTDOOR (0..40, 24..32) ═══ -->")
    o.append(f'  <rect x="{fx(1.0):.1f}" y="{fy(25.0):.1f}" width="{fw(16.0):.1f}" height="{fw(5.6):.1f}" rx="3" fill="#ECFDF5" stroke="#047857" stroke-width="1.3"/>')
    o.append(f'  <text x="{fx(9.0):.1f}" y="{fy(28.2):.1f}" text-anchor="middle" font-size="6.0" font-weight="700" fill="#065F46">ZEN / BACKYARD</text>')
    o.append(plant(21.0, 29.0))
    o.append(plant(27.0, 28.0))
    o.append(f'  <text x="{fx(33.0):.1f}" y="{fy(28.0):.1f}" text-anchor="middle" font-size="5.6" font-weight="600" fill="#475569">Garden / Biophilic View</text>')

    o.append("\n  <!-- ═══ Life Safety ═══ -->")
    o.append(fire_exit_badge(fx(2.0), fy(31.2), "S", "FIRE EXIT"))
    o.append(fire_extinguisher(24.5, 22.5))
    o.append(fire_extinguisher(38.0, 14.5))
    o.append(f'  <text x="{fx(0.6):.1f}" y="{fy(30.6):.1f}" font-size="6.0" fill="#991B1B" font-weight="700">◀ 5\' Clear Egress to S Exit</text>')

    o.append("\n  <!-- ═══ Dimensions ═══ -->")
    o.append(dim_h(0, 40, fy(32) + 46, "40'-0\""))
    o.append(dim_v(0, 32, fx(0) - 54, "32'-0\""))

    o.append("""
  <!-- Legend -->
  <line x1="62" y1="700" x2="62" y2="880" stroke="#334155" stroke-width="1.2"/>
  <text x="80" y="716" font-size="11" font-weight="800" fill="#0F172A">ZONE LEGEND</text>
  <rect x="62" y="730" width="16" height="12" fill="#FFEDD5" stroke="#EA580C" stroke-width="1"/><text x="84" y="740" font-size="8" fill="#1E293B">Living / Family Common</text>
  <rect x="62" y="752" width="16" height="12" fill="#ECFDF5" stroke="#047857" stroke-width="1"/><text x="84" y="762" font-size="8" fill="#1E293B">Kitchen</text>
  <rect x="62" y="774" width="16" height="12" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/><text x="84" y="784" font-size="8" fill="#1E293B">Master Bedroom</text>
  <rect x="62" y="796" width="16" height="12" fill="#FCE7F3" stroke="#9D174D" stroke-width="1"/><text x="84" y="806" font-size="8" fill="#1E293B">Bathroom (Roll-in)</text>
  <rect x="62" y="818" width="16" height="12" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1"/><text x="84" y="828" font-size="8" fill="#1E293B">Kids / 2nd Bedroom</text>
  <rect x="62" y="840" width="16" height="12" fill="#CCFBF1" stroke="#0F766E" stroke-width="1"/><text x="84" y="850" font-size="8" fill="#1E293B">Zen / Outdoor</text>
  <text x="80" y="872" font-size="8" fill="#475569">BIN = waste • FE = fire extinguisher • ▲ = fire exit</text>
""")

    o.extend(sheet_footer("FAMILY LIVE-IN RESIDENCE"))
    return "\n".join(o)


def main() -> None:
    out_dir = Path(__file__).resolve().parent

    solo = build_solo()
    assert "SHANGRILA-VHP SOLO" in solo
    assert "1,280" in solo
    ET.fromstring(solo)
    (out_dir / "vhp-residence-solo-v1.svg").write_text(solo, encoding="utf-8")

    family = build_family()
    assert "SHANGRILA-VHP FAMILY" in family
    assert "1,280" in family
    ET.fromstring(family)
    (out_dir / "vhp-residence-family-v1.svg").write_text(family, encoding="utf-8")

    print(f"Wrote {out_dir / 'vhp-residence-solo-v1.svg'} ({len(solo.encode('utf-8')):,} bytes) — XML valid, 1,280 ft² exact")
    print(f"Wrote {out_dir / 'vhp-residence-family-v1.svg'} ({len(family.encode('utf-8')):,} bytes) — XML valid, 1,280 ft² exact")


if __name__ == "__main__":
    main()