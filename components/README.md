# Town Origin Component

Serif history hook that renders above the stats block on each community town page.

- **Content:** Arthur Pembroke (verbatim, historically verified — delivered 2026-07-03)
- **Design:** Iris Vale's spec — serif, cream/off-white background, thin top/bottom rules
- **Requested by:** William Strong (2026-06-30)

## Files
- `town-origin.js` — `renderTownOrigin(townSlug)` returns the HTML block (or `''` if no hook exists). Fail-soft.
- `town-origin.css` — scoped `.town-origin` styles. Loads its own Playfair Display fallback stack; no global var changes.

## Towns covered (round 1)
`mont-vernon`, `amherst`, `milford`, `hollis`. Nashua is round 2 (returns `''` until copy is delivered).

## How to wire in
1. **Static/Express render:** import `renderTownOrigin(slug)` and inject its output immediately above the stats section in each town page template. Include `town-origin.css`.
2. **WordPress/Elementor (current live deploy):** insert the rendered `<section class="town-origin">…</section>` HTML as a new element directly above the existing stats widget, and paste `town-origin.css` into the page/theme custom CSS. The existing `scripts/deploy-elementor.py` is the closest reference for programmatic injection.

## Status
✅ Built, unit-sanity-checked (renders correct HTML, escapes content, fails soft on unknown town).
⏳ **NOT yet deployed to the live WordPress site** — production deploy touches Chris's site and should be confirmed before pushing. Ready to copy-paste on green light.
