// Market Pulse component — monthly/weekly market-data section rendered below the
// stats block on each community town page. Data is supplied by William Strong
// (weekly market notes, starting 2026-07-14); until a town's data arrives the
// section renders a graceful "coming soon" placeholder so it can go live now.
//
// WHY: town pages currently show static, evergreen stats. A dated, regularly
// refreshed "Market Pulse" signals to buyers/sellers (and to Google) that the
// page is actively maintained with real local market intelligence — the kind of
// timely data a homeowner actually returns to check.

// Towns covered (William's round-1 list). Keys are normalized slugs (see
// normalizeSlug) so both `amherst` and `amherst-nh` resolve to the same entry.
const MARKET_PULSE_TOWNS = ['amherst', 'milford', 'mont-vernon', 'nashua', 'salem'];

// Live data goes here as William delivers it, keyed by normalized slug, e.g.
//   amherst: {
//     updated: 'July 2026',
//     metrics: [
//       { label: 'Median Sale Price', value: '$612,000', trend: 'up' },
//       { label: 'Days on Market', value: '18', trend: 'down' },
//       { label: 'Homes Sold', value: '14', trend: 'flat' },
//     ],
//     note: 'Inventory remains tight; well-priced homes are still moving fast.',
//   }
// Trend is one of 'up' | 'down' | 'flat' (optional). Placeholder shows until set.
const MARKET_PULSE_DATA = {};

// Strip a trailing US state suffix (e.g. `-nh`) so page slugs and data keys line
// up regardless of which form the caller passes.
const normalizeSlug = (slug) =>
  String(slug || '').toLowerCase().replace(/-(nh|ma)$/, '');

// Escape HTML — data originates from human-entered notes, so never trust it raw.
const escapeHtml = (str) =>
  String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

// Map a trend keyword to an accessible arrow glyph + modifier class.
const TREND_GLYPHS = { up: '▲', down: '▼', flat: '—' };

const renderMetric = ({ label, value, trend }) => {
  const trendKey = TREND_GLYPHS[trend] ? trend : 'flat';
  const glyph = TREND_GLYPHS[trendKey];
  return (
    '<div class="market-pulse__metric">' +
    `<span class="market-pulse__value">${escapeHtml(value)}` +
    `<span class="market-pulse__trend market-pulse__trend--${trendKey}" aria-hidden="true"> ${glyph}</span>` +
    '</span>' +
    `<span class="market-pulse__label">${escapeHtml(label)}</span>` +
    '</div>'
  );
};

// Placeholder shown before a town's first data drop — keeps the section on-page
// and on-brand without inventing numbers.
const renderPlaceholder = (townName) =>
  '<div class="market-pulse__placeholder">' +
  `<p class="market-pulse__placeholder-text">Fresh ${escapeHtml(townName)} market data — median prices, days on market, and inventory — is updated here regularly. Check back soon or <a class="market-pulse__link" href="/contact">ask us for the latest numbers</a>.</p>` +
  '</div>';

const renderBody = (data, townName) => {
  if (!data || !Array.isArray(data.metrics) || data.metrics.length === 0) {
    return renderPlaceholder(townName);
  }
  const metrics = data.metrics.map(renderMetric).join('');
  const note = data.note
    ? `<p class="market-pulse__note">${escapeHtml(data.note)}</p>`
    : '';
  return `<div class="market-pulse__grid">${metrics}</div>${note}`;
};

// Returns the HTML string for a town's Market Pulse block, or '' if the town is
// not part of the program (fail soft — a missing section must never break a page).
const renderMarketPulse = (townSlug, townName = 'local') => {
  const slug = normalizeSlug(townSlug);
  if (!MARKET_PULSE_TOWNS.includes(slug)) return '';
  const data = MARKET_PULSE_DATA[slug];
  const updated = data && data.updated ? escapeHtml(data.updated) : 'Updated weekly';
  return (
    '<section class="market-pulse" aria-label="Local market pulse">' +
    '<div class="market-pulse__header">' +
    '<h2 class="market-pulse__title">Market Pulse</h2>' +
    `<span class="market-pulse__updated">${updated}</span>` +
    '</div>' +
    renderBody(data, townName) +
    '</section>'
  );
};

// Support both CommonJS (server-side Express render) and browser globals.
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { renderMarketPulse, MARKET_PULSE_TOWNS, normalizeSlug };
} else if (typeof window !== 'undefined') {
  window.renderMarketPulse = renderMarketPulse;
}
