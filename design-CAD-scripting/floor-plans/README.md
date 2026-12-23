# Shangrila-VHP Head Office — Floor Plan Blueprint (`v1.0`)

To-scale (`16 px = 1 ft`, `1/8" = 1'-0"`), open-source, Git-friendly architectural floor plan for the **Shangrila-VHP Head Office**, uniting the dignity-first layout ideas from the November 2024 SmartDraw walkthrough and the December 2024 LibreOffice Draw Conference Room session.

> **Disclaimer:** This is a **conceptual planning layout** for visioning, collaboration, and grant discussion. Always consult a **licensed architect and engineer** before leasing, permitting, constructing, or modifying any physical structure.

![Shangrila-VHP Head Office Floor Plan v1](./vhp-head-office-v1.svg)

---

## Space Program (`68' × 52'` Envelope)

- **Gross Interior Area:** `3,536 sq ft` (`68 ft × 52 ft`)
- **Exterior Balcony:** `+72 sq ft` (`4 ft × 18 ft`)
- **Scale:** `16 px = 1 ft` (major drafting grid square = `4' × 4'`)

| Room / Space | Zone | Dimensions | Area (sq ft) | Key Dignity, Safety & Layout Features |
| :--- | :--- | :---: | :---: | :--- |
| **Gender-Neutral Washroom & Shower Suite** | Dignity & Family | `24' × 22'` | `528` | 3 enclosed private stalls (**no urinals**), grab bars, 3 vanity sinks flanked by 2 waste bins (wet-hand drip prevention & cleaner access), 2 spaced stand-up showers (`1.5'` privacy gap + non-slip entry zones), gym-style L-shaped privacy entry baffle, wall-mounted accessible bench + flanking plants, diaper changing station, `5'` AODA turning circle |
| **Nursing / Breastfeeding & Family Room** | Dignity & Family | `14' × 12'` | `168` | Enclosed private room with exterior natural-light window, 2 comfortable armchairs facing away from the door (parent + companion), small round side table, baby changing table, indoor plant |
| **Private Clinical / Admin Office** | Operations & Care | `18' × 18'` | `324` | Sound-insulated room for counseling, care coordination, or administration; L-desk, 2 guest chairs, bookshelf, exterior south window |
| **Storage, Filing & Mechanical** | Operations & Care | `8' × 12'` | `96` | Filing cabinet bank, print/IT station, supply and mechanical shelving |
| **Kitchenette & Dining Lounge** | Community & Collab | `18' × 18'` | `324` | West counter wall (fridge, double sink, soup/coffee station), two 4-seat round dining tables, north daylight window, corridor-junction **large biophilic plant** |
| **Make Space Collaboration Hub** | Community & Collab | `26' × 18'` | `468` | Replaces back-to-back cubicles with two inward-facing 4-seat team pods, mobile whiteboard divider, and soft-seating lounge nook (inspired by *Make Space* and Toronto's CSI / Project Spaces) |
| **Resource Library & Training Nook** | Community & Collab | `20' × 12'` | `240` | East/west shelving keeping the south daylight window unobstructed, two 4-seat study/upskilling tables |
| **Conference & Presentation Room** | Meeting & Welcome | `22' × 26'` | `572` | Honors Dec 1 LibreOffice Draw layout: north projector screen, presenter zone, 8-seat conference table, **3-station laptop bar** facing the presenter, sliding glass doors to east balcony |
| **Private Intake / Huddle Room** | Meeting & Welcome | `14' × 9'` | `126` | Confidential check-in/counseling room right off the lobby vestibule with round table, 3 chairs, and east window |
| **Reception & Welcome Lobby** *(incl. vestibule)* | Meeting & Welcome | `22' × 17'` + `8' × 9'` | `446` | `6'-0"` main accessible double-door entrance, curved reception desk, visitor seating, community info board, flanking entrance plants, `5'` AODA turning circle |
| **Accessible Circulation Corridors** | Circulation | `4'–6'` clear width | `244` | N-S spine (`4' × 22'`), E-W spine (`18' × 4'`), west hall (`6' × 12'`), lower connector (`2' × 6'`) with `5'` turning circle in west hall |
| **Gross Interior Total** | — | **`68' × 52'`** | **`3,536`** | Exact disjoint sum of all interior rooms and corridors |
| **Exterior Balcony** | Meeting & Welcome | `4' × 18'` | `+72` | Direct sliding-glass-door access from the Conference Room |

---

## Design Lineage

- **Tracking Issue:** [Issue #103 — Shangrila-VHP Head Office room layout & open-source SVG blueprint (v1)](https://github.com/Shangrila-VHP/shangrila-vhp/issues/103)
- **SmartDraw Exploration (Nov 19, 2024):** [Issue #9](https://github.com/Shangrila-VHP/shangrila-vhp/issues/9) • [Walkthrough video (`11-19-2024: Tinkering with Smart Draw`)](https://youtu.be/UUIoPUEPJNw)
- **LibreOffice Draw Conference Room (Dec 1, 2024):** [Walkthrough video](https://youtu.be/9CUg9Fc_SwA) • [Editable `.odg` source](../libreoffice-draw/12-01-2024%20-%20LibreOffice-Draw%20-%20Source%20file%20-%20Conference%20Room%20-%20Practice%20session%2001.odg) • [Exported `.jpg` render](../../img/_Archives/hacking-12-02-2024-and-onwards/12-01-2024%20-%20LibreOffice-Draw%20-jpg%20render-%20Conference%20Room%20-%20Practice%20session%2001.jpg)
- **Related Initiative Context:** [Issue #11](https://github.com/Shangrila-VHP/shangrila-vhp/issues/11) (Galaxy Soups & Dignity Center) • [Issue #66](https://github.com/Shangrila-VHP/shangrila-vhp/issues/66) (VHP roles & staffing) • [Issue #89](https://github.com/Shangrila-VHP/shangrila-vhp/issues/89) (pilot site grant pitch deck)

---

## How to Edit or Extend This Floor Plan

1. **Programmatic edits (recommended for clean Git diffs):**
   Modify `generate_vhp_head_office_v1.py` and regenerate the SVG (built-in XML validation included):
   ```bash
   python design-CAD-scripting/floor-plans/generate_vhp_head_office_v1.py
   ```
2. **Visual drag-and-drop editing:**
   Open `vhp-head-office-v1.svg` directly in **Inkscape** or **LibreOffice Draw** (free, open-source).
3. **3D walkthrough option:**
   Use **Sweet Home 3D** (free, open-source) with this blueprint as a background image scaled to `68' × 52'` to place walls and walk through rooms in 3D.

---

## License

Licensed under [CC BY 4.0](../../LICENSE-CONTENT.md) (plans, designs, and documentation), with the Python generator script under the [MIT License](../../LICENSE).
