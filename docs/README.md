# Documentation Hub — `shangrila-vhp`

Central index for project documentation, release notes, operating procedures, and technical specifications — aligned with the cross-repository `docs/` structure used across sibling repos (`asi.surge.sh`, `kc-spineguard`, `personal-growth`).

---

## Current Contents

### `release_notes/`
Draft and published release notes tracking milestones, engineering updates, and dependency/security maintenance.
- **In progress (Draft):** [`v1.3.0-draft.md`](release_notes/v1.3.0-draft.md) — slated queued enhancements (website publish #105, budget #100, typology/structural scoping).
- **Latest published:** [`v1.2.0.md`](release_notes/v1.2.0.md) — published December 27, 2026: Head Office floor plan (`v4.2`, #103) & residences floor plans (`v1.1`, #104).
- **Previous:** [`v1.1.0.md`](release_notes/v1.1.0.md) — published December 22, 2026 (succeeds [`v1.0.0`](https://github.com/Shangrila-VHP/shangrila-vhp/releases/tag/v1.0.0)).
- **Naming convention:** `vX.Y.Z-draft.md` while in progress on `main-dev`, renamed to `vX.Y.Z.md` upon release.

### `forward_tasks.md`
Single canonical Forward Tasks tracker (per the `git-forward-tasks-tracker` convention) — routing/ledger only; granular deliverables live in the linked GitHub issues.
- **Focal target completed:** [`#104`](https://github.com/Shangrila-VHP/shangrila-vhp/issues/104) — residences floor plans closed with [`v1.2.0`](release_notes/v1.2.0.md); website follow-up [`#105`](https://github.com/Shangrila-VHP/shangrila-vhp/issues/105).

---

## Recommended Future Structure

As the project grows, the following folders and files fit cleanly alongside `release_notes/`:

- **`docs/SOPs/`** — Standard Operating Procedures, such as:
  - Deploying the static site to `svhp.surge.sh`
  - Syncing the Google Sheets budget to `README.md`
  - Running CAD, Blender rendering, and 3D-printing workflows
- **`docs/specifications/`** — Shelter architecture specs, modular hinge/door dimensions, earthen construction & material specs, and pilot site requirements.
- **`docs/tech_guide/`** — Technical guides and evaluation frameworks (e.g., tooling setup, web build and deployment notes).

---

## Existing Documentation (Kept in Place)

These documents remain at their original paths to preserve existing links:

- [README.md](../README.md) — Mission, vision, roadmap, progress gallery, and single-site budget overview.
- [LICENSE](../LICENSE) — MIT License for software, website code, and scripts.
- [LICENSE-CONTENT.md](../LICENSE-CONTENT.md) — CC BY 4.0 license for shelter plans, CAD designs, renders, and documentation.
- [CONTRIBUTING.md](../CONTRIBUTING.md) — Contributor guide, branch workflow, and local setup instructions.
- [PHILOSOPHY.md](../PHILOSOPHY.md) — Core project philosophy ("internal reform first").
- [plans/plans.md](../plans/plans.md) — DIY shelter plans documentation.
- [design-CAD-scripting/CAD-software-comparison.md](../design-CAD-scripting/CAD-software-comparison.md) — CAD software comparison table.
- [design-CAD-scripting/floor-plans/README.md](../design-CAD-scripting/floor-plans/README.md) — Shangrila-VHP Head Office conceptual floor plan (`v4.2` open-source SVG: Spiritual Room, Soundproof Therapy/Chaplaincy, Soundproof Staff Bunk Rest, 17 bins & 6 fire extinguishers).
- [design-CAD-scripting/blender/HOW-TO-RUN-BLENDER-SCRIPTS.md](../design-CAD-scripting/blender/HOW-TO-RUN-BLENDER-SCRIPTS.md) — Guide for running Blender Python scripts.
- [days-of-devops-86dvhrjzj/](../days-of-devops-86dvhrjzj/) — Historical DevOps logs and procedural notes.
