// Town Origin component — serif history hook rendered above the stats block on
// each community town page. Content by Arthur Pembroke (verbatim, historically
// verified, delivered 2026-07-03); visual treatment per Iris Vale's spec.
//
// WHY: every competitor town page is the same stats grid (school ratings,
// median price, Boston commute). A human-voice history hook differentiates
// instantly and is hard for an SEO competitor to replicate quickly.

// Verbatim copy — do not paraphrase. Each entry is one serif block quote.
const TOWN_ORIGINS = {
  'mont-vernon':
    'Mont Vernon. Its founders, settled on one of the highest ridgelines in ' +
    'southern New Hampshire, named their new village after George Washington’s ' +
    'distant Virginia plantation — a modest act of tribute from men who had never ' +
    'met him, but had decided his name was worth living under.',
  amherst:
    'Amherst. The man who wrote “Go West, young man” — the phrase that sent a ' +
    'generation of Americans toward the frontier — was born here in 1811, in a town ' +
    'so rooted in New England tradition that its most famous son spent his whole ' +
    'career telling everyone else to leave.',
  milford:
    'Milford. For more than a century, its quarrymen pulled the distinctive pink ' +
    'granite from the earth beneath the town and shipped it to construction sites ' +
    'across New England — leaving Milford both literally and figuratively one of the ' +
    'most solid places in New Hampshire.',
  hollis:
    'Hollis. Settled before the Revolution and still governed by town meeting, ' +
    'Hollis has never incorporated as a city — a deliberate choice, renewed in every ' +
    'generation, to stay small enough that the people who live there can still run ' +
    'it themselves.',
};

// Escape HTML to prevent injection if copy ever comes from a dynamic source.
const escapeHtml = (str) =>
  str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

// Returns the HTML string for a town's origin block, or '' if none exists
// (fail soft — a missing hook should never break the page).
const renderTownOrigin = (townSlug) => {
  const copy = TOWN_ORIGINS[townSlug];
  if (!copy) return '';
  return (
    '<section class="town-origin" aria-label="Town history">' +
    `<blockquote class="town-origin__quote">${escapeHtml(copy)}</blockquote>` +
    '</section>'
  );
};

const hasTownOrigin = (townSlug) =>
  Object.prototype.hasOwnProperty.call(TOWN_ORIGINS, townSlug);

module.exports = { TOWN_ORIGINS, renderTownOrigin, hasTownOrigin };
