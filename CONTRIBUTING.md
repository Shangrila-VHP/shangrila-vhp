# Contributing to Shangrila-VHP

Thank you for helping advance safe, affordable, healing-focused housing! Whether you contribute code, CAD models, shelter plans, research, or documentation, your work is welcome here.

---

## Ways to Contribute

- **Website & Tooling:** Improve accessibility, performance, or build automation for the static site (`index.html`, `plans.html`, `index.css`, `main.js`, `scripts/`).
- **CAD, Blender & 3D-Printing:** Refine parametric scripts, prototypes, and rendering guides under `design-CAD-scripting/`.
- **Shelter Plans & Research:** Propose improvements to `plans/plans.md`, material specs, or open issues.
- **Documentation & Release Notes:** Help keep `README.md` and `docs/` clear, accurate, and up to date.
- **Community Discussions:** Share ideas and feedback in [GitHub Discussions](https://github.com/orgs/Shangrila-VHP/discussions).

---

## Branch Workflow

1. **`main-dev`** is the active integration and testing branch.
2. **`main`** tracks verified, release-ready state.
3. For external contributions or multi-commit changes:
   - Fork or create a topic branch off `main-dev` (e.g., `feat/issue-42-short-name` or `fix/issue-42-short-name`).
   - Open a Pull Request targeting **`main-dev`** and link the related GitHub issue (`Refs #<number>` or `Fixes #<number>`).
   - Ensure the **CI** check (`Build (Node 22)`) passes on your PR.

---

## Local Website Setup

Requires **Node.js 20.19+ or 22+**.

```bash
# Install exact dependencies
npm ci

# Start local dev server
npm run dev

# Build production site into dist/ (gitignored)
npm run build
```

> **Note:** `dist/` is generated locally and ignored by Git — do not commit build artifacts. Original high-resolution assets live in `img/`, and optimized web images live in `img/web/`.

---

## Licensing

By submitting a contribution to this repository, you agree that your work will be licensed under the repository's dual-license terms:
- **Code & scripts:** [MIT License](LICENSE)
- **Plans, CAD models, renders & docs:** [CC BY 4.0](LICENSE-CONTENT.md)
