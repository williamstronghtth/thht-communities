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

---

# Market Pulse Component

Dated local market-data section rendered **below** the stats block on each community town page — the active/timely counterpoint to Town Origin's evergreen serif history.

- **Content:** William Strong (weekly market notes — first drop targeted for 2026-07-14)
- **Design:** Brand-forward — Cobalt `#2563A9` header rule, Inter, metric cards with up/down/flat trend arrows, Sunflower `#F7C948` accent on the analyst note
- **Requested by:** William Strong (2026-07-08, follow-ups 07-09 / 07-10)

## Files
- `market-pulse.js` — `renderMarketPulse(townSlug, townName)` returns the HTML block, or `''` if the town isn't in the program (fail-soft). Renders a graceful **placeholder** until a town's data is added, then real metric cards once data lands.
- `market-pulse.css` — scoped `.market-pulse` styles. No global var changes.

## Towns covered
`amherst`, `milford`, `mont-vernon`, `nashua`, `salem` (William's list). Slugs are normalized, so both `amherst` and `amherst-nh` resolve. Returns `''` for towns outside the program (e.g. `hollis`).

## Adding weekly data (William's workflow)
Edit the `MARKET_PULSE_DATA` object in `market-pulse.js`, keyed by normalized slug:
```js
amherst: {
  updated: 'July 2026',
  metrics: [
    { label: 'Median Sale Price', value: '$612,000', trend: 'up' },
    { label: 'Days on Market',    value: '18',       trend: 'down' },
    { label: 'Homes Sold',        value: '14',       trend: 'flat' },
  ],
  note: 'Inventory remains tight; well-priced homes still move fast.',
}
```
`trend` is optional (`up` | `down` | `flat`). No data ⇒ placeholder stays live — no invented numbers.

## How to wire in
1. **Static/Express render:** import `renderMarketPulse(slug, name)` and inject its output immediately **below** the stats section in each town page template. Include `market-pulse.css`.
2. **WordPress/Elementor (current live deploy):** insert the rendered `<section class="market-pulse">…</section>` HTML as a new element below the stats widget, and paste `market-pulse.css` into the page/theme custom CSS. `scripts/deploy-elementor.py` is the closest reference for programmatic injection.

## Status
✅ Built, unit-sanity-checked (placeholder renders, data path renders metric grid, HTML escaped, fails soft on unknown town, slug normalization verified).
⏳ **Placeholder ready to go live for Monday 2026-07-14.** Production deploy touches Chris's site — confirm before pushing.
