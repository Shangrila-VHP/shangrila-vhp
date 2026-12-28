# Forward Engineering Task Tracker (Shangrila-VHP Residences — #104)

> [!NOTE]
> **Best Viewed in a Browser (GitHub):** This Forward Tasks document uses GitHub-flavored Markdown callouts, Mermaid dependency diagrams, and emoji tables that render best in a web browser (e.g., on GitHub.com) rather than an IDE preview.

> [!TIP]
> ### ❤️ THE WHY: Purpose, Humanity & Impact
> Healing-first, dignified residences for veterans, single parents, and injured front-line workers — calm, barrier-free homes where the nervous system can finally exhale.

---

## 🎯 Current Operational Focus

```text
╔════════════════════════════════════════════════════════════════════════════╗
║  ┌──────────────────────────────────────────────────────────────────────┐  ║
║  │ 🔴 FOCAL TARGET 1: design(floor-plan): Shangrila-VHP actual           │  ║
║  │ residences floor plans & open-source SVG blueprints                  │  ║
║  └──────────────────────────────────────────────────────────────────────┘  ║
╚════════════════════════════════════════════════════════════════════════════╝
```

#### 🔴 FOCAL TARGET 1: design(floor-plan): Shangrila-VHP actual residences floor plans & open-source SVG blueprints
- **Lineage**: [#104](https://github.com/Shangrila-VHP/shangrila-vhp/issues/104) (Companion blueprint: [#103](https://github.com/Shangrila-VHP/shangrila-vhp/issues/103), CLOSED)
- **In-Issue Search String ➡️** : 'v1.1 Round 11 — Shower East, Wardrobe South'
- **Assignee**: `@genidma` (Lead) / Muse Ember (OpenCode)

- **Next on Deck**: #100 budget verification (slated v1.3.0) — see Task Matrix.
- **Queued Initiatives (slated for v1.3.0)**: #100 budget verification · #108 typologies scoping (child: #109 website publish) · structural beams scoping — detail in Task Matrix; draft notes in `docs/release_notes/v1.3.0-draft.md`. #105 website publish ✅ DEPLOYED.

---

### 📋 High-Level Action Checklist

| Priority | Task ID | Description | Status | Target |
| :---: | :--- | :--- | :---: | :--- |
| 🥇 | **RES-11-REVIEW** | Review v1.1 Solo + Family renders against #103 look-and-feel | ✅ `COMPLETED` | [#104](https://github.com/Shangrila-VHP/shangrila-vhp/issues/104) |
| 🥈 | **RES-DOCS** | Document v1.1 in floor-plans README + link from plans/docs index | ✅ `COMPLETED` | `design-CAD-scripting/floor-plans/README.md` |
| 🥉 | **RES-WEB** | Publish residence floor plans on website plans page | ✅ `DEPLOYED` | [#105](https://github.com/Shangrila-VHP/shangrila-vhp/issues/105) |

---

### 🏆 Recently Completed Milestones

- [x] **Branches synced**: `main` == `main-dev` at `e1a8bf1` (fast-forward merge + push, Dec 27, 2026) ✅
- [x] **v1 first renders**: Solo + Family SVGs generated, area-sum verified (1,280 ft² each), embedded in #104 for review ✅
- [x] **v1.1 re-sheet**: Clean semantic zones, #103 sheet anatomy (walls/windows/doors, segmented dims, sidebar, legend/title block), STC bedrooms — generator + 2 SVGs regenerated and visually verified ✅

---

## 📋 Task Matrix

### 🟢 Active & Forward Pipeline

| ID | Task Description | Scope / Context | Parent / Origin | Status |
|:---|:---|:---|:---|:---|
| 📍 **RES-11-AUDIT** | **[Review & Merge Hold-Off Gate]** | No merge promotion from `main-dev` to `main` without `@genidma` review of v1.1 renders in #104. | • Tracked in: [#104](https://github.com/Shangrila-VHP/shangrila-vhp/issues/104)<br>• Companion: [#103](https://github.com/Shangrila-VHP/shangrila-vhp/issues/103) | 🟡 `AUDITED` (Gate Active) |
| 🔄 **RES-11-REBUILD** | **[v1.1 Generator & Renders]** | `generate_vhp_residence_v11.py` + `vhp-residence-solo-v11.svg` / `vhp-residence-family-v11.svg` (1,280 ft² exact; Zen patio exterior). | • Subtask of #104<br>• Companion: [#103](https://github.com/Shangrila-VHP/shangrila-vhp/issues/103) | 🟢 `ACTIVE` (awaiting review) |
| ✅ **RES-DOCS** | **[Documentation & Embeds]** | Space Program tables; links from `plans/plans.md` & `docs/README.md`; embed in main `README.md`. | • Child of: #104 | ✅ `COMPLETED` (v1.2.0) |
| ✅ **RES-WEB** | **[Website Placement — DEPLOYED]** | Residence floor plans (Solo + Family v1.1) published on `svhp.surge.sh` plans page. Built + deployed via `npm run build` + `npm run deploy`. | • Transferred from: #104<br>• Tracked in: [#105](https://github.com/Shangrila-VHP/shangrila-vhp/issues/105) | ✅ `DEPLOYED` (v1.3.0) |
| ⏸️ **RES-BUDGET** | **[Budget Verification]** | Verify + reconcile README 1-year Opex total against Google Sheet. | • Tracked in: [#100](https://github.com/Shangrila-VHP/shangrila-vhp/issues/100) | ⏸️ `QUEUED` (slated v1.3.0) |
| 🔄 **RES-TYPO** | **[Additional Typologies — Scoping]** | Scope future residence typologies beyond Solo/Family (child: #108). | • Origin: #104 (future iterations)<br>• Child: [#108](https://github.com/Shangrila-VHP/shangrila-vhp/issues/108) | ⏸️ `QUEUED` (slated v1.3.0) |
| ⏸️ **RES-STRUCT** | **[Structural Beams — Scoping]** | Roof beam/structural layer with licensed engineer (deferred from #104 v1.1). | • Origin: #104 (deferred)<br>• Child: [#110](https://github.com/Shangrila-VHP/shangrila-vhp/issues/110) docs(structural): scope structural beams layer for residence floor plans | ⏸️ `QUEUED` (slated v1.3.0, after #100) |
| 🔄 **RES-WEB** | **[Website Placement — PENDING]** | Publish new typology residence floor plans on `svhp.surge.sh` plans page (child: #109). | • Transferred from: #108<br>• Child: [#109](https://github.com/Shangrila-VHP/shangrila-vhp/issues/109)<br>• Parent: #106 (future) | ⏸️ `QUEUED` (slated v1.3.0, after #100) |

---

## 🔍 Verification & Testing Quick Reference

```bash
# Regenerate v1.1 renders + validate XML / exact area (run from repo root)
python3 design-CAD-scripting/floor-plans/generate_vhp_residence_v11.py
python3 -c "import xml.etree.ElementTree as ET; [ET.parse(f) for f in ['design-CAD-scripting/floor-plans/vhp-residence-solo-v11.svg','design-CAD-scripting/floor-plans/vhp-residence-family-v11.svg']]; print('XML OK')"
# Guardrail: no placeholder corruption may leak into renders
! grep -q "ADDRESS" design-CAD-scripting/floor-plans/vhp-residence-solo-v11.svg design-CAD-scripting/floor-plans/vhp-residence-family-v11.svg && echo "NO PLACEHOLDER LEAK"
```

---

## 📋 Task Hierarchy & Lineage

### 📊 Visual Dependency Flow (Mermaid.js)

```mermaid
graph TD
    P103["#103 Head Office Blueprint [CLOSED] — sheet style source"] --> C104["#104 Residences SVG Blueprints [OPEN]"]
    C104 --> T11["🔄 RES-11-REBUILD v1.1 Renders [ACTIVE]"]
    C104 --> G11["📍 RES-11-AUDIT Review Gate [GATE ACTIVE]"]
    T11 --> G11
    G11 --> TD["⏸️ RES-DOCS Documentation & Embeds"]
    TD --> TW["✅ RES-WEB Website Placement #105 — DEPLOYED"]
    TW --> TB["⏸️ RES-BUDGET #100 Budget Verify"]
    TW --> TT["🔄 RES-TYPO Additional Typologies Scoping #108"]
    TW --> TS["⏸️ RES-STRUCT Structural Beams Scoping"]
    TT --> TW109["🔄 RES-WEB Website Placement #109 — PENDING"]

    classDef active fill:#2ea44f,stroke:#22863a,stroke-width:2px,color:#fff;
    classDef gate fill:#d73a49,stroke:#cb2431,stroke-width:2px,color:#fff;
    classDef hold fill:#6a737d,stroke:#586069,stroke-width:1px,color:#fff;
    classDef done fill:#0969da,stroke:#0550ae,stroke-width:2px,color:#fff;

    class T11 active;
    class G11 gate;
    class TD,TW done;
    class TB,TT,TS hold;
    class TW109 hold;
    class P103 done;
```

**Hierarchy tree**

```text
#104 design(floor-plan): Shangrila-VHP actual residences floor plans & open-source SVG blueprints
├── RES-11-REBUILD   v1.1 generator + Solo/Family renders   [ACTIVE — awaiting review]
├── RES-11-AUDIT     @genidma review & merge hold-off gate  [GATE ACTIVE]
├── RES-DOCS         README / plans / docs links + embed    [COMPLETED]
├── RES-WEB          svhp.surge.sh placement + publish      [✅ DEPLOYED v1.3.0 #105]
├── RES-BUDGET       #100 Opex verify vs Google Sheet        [QUEUED v1.3.0]
├── RES-TYPO         Additional typologies scoping          [QUEUED v1.3.0]
│   └── child: #108  docs(typology): scope additional residence typologies beyond Solo/Family
├── RES-STRUCT       Structural beams scoping               [QUEUED v1.3.0]
│   └── child: #110  docs(structural): scope structural beams layer for residence floor plans
└── RES-WEB (typologies)   website placement #109          [QUEUED v1.3.0, child of #108]
```

---

## ⏱️ Shift Handover & Operational Logs

| Date & Window | Lead / Pair | Completed Work & Context | Active Handoff / Next Up |
| :--- | :--- | :--- | :--- |
| **2026-12-27**<br>2026-12-27 02:41 AM EST / 2026-12-27 07:41 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Pulled `genidma/dotfiles` (up to date); verified `shangrila-vhp` is PUBLIC<br>• Compared #103 Head Office v4.2 sheet anatomy vs residence v1 (gaps logged in #104)<br>• Rebuilt residences as v1.1 on the #103 sheet skeleton (semantic zones, STC bedrooms, computed area summary); rendered + visually verified both SVGs (1,280 ft² exact)<br>• Created this tracker (`docs/forward_tasks.md`, single canonical copy) | **RES-11-AUDIT**: `@genidma` reviews v1.1 renders in #104 — search ➡️ 'Residence v1.1 Re-sheet — #103 Look-and-Feel' |
| **2026-12-27**<br>2026-12-27 03:03 AM EST / 2026-12-27 08:03 UTC | `@genidma`<br>Muse Ember (OpenCode) | • v1.1 review feedback incorporated: sofas rotated to face TVs (coffee tables in front), entry labelled MAIN ENTRANCE / EGRESS, bench shortened, Solo bath sink to SE wall with BIN west of it + open-plan Living-Corridor wall removal, Family N-S Hall inserted (Living → Hall → Kids/Bath/Zen, no Master Bedroom pass-through), Family sink rotated 90° on west wall, Storage/Laundry widened (130 ft², W/D + linen), Symbols glyph/label skew fixed<br>• Roof beams deferred to structural/spec phase (out of v1.1 floor-plan scope, cf. #103) | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Feedback Round 2 — Sofas, Hall, Symbols' |
| **2026-12-27**<br>2026-12-27 03:22 AM EST / 2026-12-27 08:22 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-3 feedback: Solo sofa shifted east (entry path clear), storage doors swing into corridor (W/D + linen visible), FE rationalised (Solo: kitchen only; Family: kitchen + corridor), open-plan Living-Corridor retained<br>• Family: sofa to south wall facing north-wall TV (window shortened around TV bay), dining to NE, Living→Hall leaf removed (open cased), bathroom door swings inward, sink to south wall (BIN west of it), W/D to storage south wall, new Master→Kids STC door for direct parent access | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Feedback Round 3 — Sofa, Doors & FE' |
| **2026-12-27**<br>2026-12-27 03:33 AM EST / 2026-12-27 08:33 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-4: 5' wheelchair turning clearance restored in Entry/Airlock (both residences) — clear of bench (shortened to 3.4 ft), cubbies, and BIN; sidebar symbol now maps to a drawn clearance | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 4 — Entry Wheelchair Clearance' |
| **2026-12-27**<br>2026-12-27 03:36 AM EST / 2026-12-27 08:36 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-5: south Zen-patio fire-exit door widened 2.5 ft → 3.0 ft leaf (clear opening ≥32″) with flush threshold in BOTH residences — wheelchair-accessible egress at both exits | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 5 — Accessible South Fire Exit' |
| **2026-12-27**<br>2026-12-27 03:46 AM EST / 2026-12-27 08:46 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-6: wheelchair turning circles rectified — Entry/Airlock circle nudged north (bottom clears bench), drawn last with stronger dash, entrance text moved into label badge (MAIN EGRESS); matching 5' circle added at south Zen-patio fire exit (both residences), corridor labels shifted west, egress paths rerouted clear of circle text | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 6 — Wheelchair Circles North + South' |
| **2026-12-27**<br>2026-12-27 03:58 AM EST / 2026-12-27 08:58 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-7: red exterior FIRE EXIT sign added over the front (north) main entrance in BOTH residences (matching the south patio sign); redundant inside label badge removed | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 7 — Front Fire Exit Sign' |
| **2026-12-27**<br>2026-12-27 04:12 AM EST / 2026-12-27 09:12 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-8: kitchen south wall segment removed (both; FE relocated to intersecting south wall), Solo TV nudged west, Solo linen to Storage + W/D pair added (W/D in every unit), Family dining shrunk/shifted NE clear of TV, shoe cubbies relabelled, Hall entrance stubs removed (full-width open entry), Storage door swings inside, south BIN to Storage/Laundry, redundant hall badge text removed, new Master->Corridor STC door (Master now: Living + Kids + Corridor) | **RES-11-AUDIT**: `@genidma` FINAL review of v1.1 renders in #104 — search ➡️ 'v1.1 Round 8 — Walls, Doors & Laundry' |
| **2026-12-27**<br>2026-12-27 04:30 AM EST / 2026-12-27 09:30 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-9 (screenshot): Solo storage door now swings INTO Storage (was into corridor by the plant) — corridor clear, W/D labels readable; Family door already inward | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 9 — Solo Storage Door Inward' |
| **2026-12-27**<br>2026-12-27 04:47 AM EST / 2026-12-27 09:47 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-10: Solo BIN moved into Storage + leftover wall-cap dot trimmed at kitchen opening jamb<br>• Family ENLARGED 40x32 → 44x34 (1,144 ft² interior + 352 ft² patio): Bathroom 154 ft² with separate tub + roll-in shower, Living 210 ft², 5-ft Hall with undistorted south turning circle, Master→Corridor door retained | **RES-11-AUDIT**: `@genidma` FINAL review of v1.1 renders in #104 — search ➡️ 'v1.1 Round 10 — Enlarged Family + Bath Tub' |
| **2026-12-27**<br>2026-12-27 04:59 AM EST / 2026-12-27 09:59 UTC | `@genidma`<br>Muse Ember (OpenCode) | • Round-11: Family shower moved east above tub (bathroom door now swings into clear west floor); shell extended 44x34 → 44x36 deepening Storage to 6 ft with real walking room (full-size W/D kept); Master wardrobe moved to south wall, clear of Master->Kids doorway | **RES-11-AUDIT**: `@genidma` re-reviews v1.1 renders in #104 — search ➡️ 'v1.1 Round 11 — Shower East, Wardrobe South' |
| **2026-12-27**<br>2026-12-27 05:32 AM EST / 2026-12-27 10:32 UTC | `@genidma`<br>Muse Ember (OpenCode) | • @genidma final review approved v1.1 renders<br>• Release docs finalised (PNG snapshots embedded), main README Floor Plans table added, v1.2.0 draft cut/published + branch sync | **v1.2.0 RELEASED** — website follow-up #105 queued |
| **2026-12-27**<br>2026-12-27 05:39 AM EST / 2026-12-27 10:39 UTC | `@genidma`<br>Muse Ember (OpenCode) | • v1.2.0 Next Up items documented as slated for v1.3.0 (release notes + GH tracked-changes link)<br>• v1.3.0 draft created from dotfiles release-notes template (docs + GitHub draft) | **v1.3.0 QUEUED** — next focal candidate: RES-WEB (#105) |
| **2026-12-28**<br>2026-12-28 (today) | `@genidma`<br>Muse Ember (OpenCode) | • #105 website publish deployed to `svhp.surge.sh` (residence floor plans Solo + Family v1.1 on plans page)<br>• v1.2.0 Good News entry added to website home page<br>• `main` and `main-dev` synced at `f67144a` per dotfiles `git-branching-workflow` step 10 | **#105 COMPLETE** — next focal candidate: #100 budget verification |

---

## 📌 Initiative Metadata & Lineage

> **Status:** Completed — #104 closed with v1.2.0; #105 website publish DEPLOYED to svhp.surge.sh (v1.3.0 item complete)
> **Environment:** OpenCode (Muse Ember)
> **Parent Initiatives:** [#103](https://github.com/Shangrila-VHP/shangrila-vhp/issues/103) (CLOSED — companion Head Office blueprint)
> **Active Child Packages:** [#104](https://github.com/Shangrila-VHP/shangrila-vhp/issues/104)
> **Previous Release:** [`v1.2.0`](release_notes/v1.2.0.md)
> **Target Release:** [`v1.3.0` draft](release_notes/v1.3.0-draft.md)

> 🤖 **Signed:** Muse Ember (OpenCode)
> 📅 **Date/Time:** December 27, 2026 — 2026-12-27 02:41 AM EST / 2026-12-27 07:41 UTC
