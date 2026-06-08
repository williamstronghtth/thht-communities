const express = require('express');
const path = require('path');
const { TOWNS, PLACE_CATEGORIES, REGIONS } = require('./config/towns');
const { getPlaces, getPhotoUrl, clearCache, getCacheStats } = require('./services/places');

const app = express();
const PORT = process.env.PORT || 3000;
const API_KEY = process.env.GOOGLE_PLACES_API_KEY;

// --- Middleware ---
app.use(express.static(path.join(__dirname, 'public')));
app.use(express.json());

// --- View helpers ---
function renderPage(title, body, { activeTown = null } = {}) {
  const navLinks = TOWNS.map(t =>
    `<a href="/community/${t.slug}" class="nav-town ${activeTown === t.slug ? 'nav-town--active' : ''}">${t.name}, ${t.state}</a>`
  ).join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title} | The Hoover Home Team Communities</title>
  <meta name="description" content="${title} - Explore local dining, coffee, shopping, parks, schools, and wellness. The Hoover Home Team community guides.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
  <header class="header">
    <div class="container">
      <a href="/" class="header__logo">
        <span class="header__icon">🏠</span>
        <span class="header__title">The Hoover Home Team</span>
        <span class="header__subtitle">Community Guides</span>
      </a>
      <nav class="header__nav" id="mainNav">
        <button class="header__menu-btn" id="menuBtn" aria-label="Toggle menu">☰</button>
        <div class="header__links" id="navLinks">
          <a href="/" class="nav-home">All Communities</a>
          ${navLinks}
        </div>
      </nav>
    </div>
  </header>
  <main class="main">
    ${body}
  </main>
  <footer class="footer">
    <div class="container">
      <p>&copy; ${new Date().getFullYear()} The Hoover Home Team. All rights reserved.</p>
      <p>Looking to buy or sell? <a href="https://thehooverhometeam.com" target="_blank" rel="noopener">Contact us</a></p>
    </div>
  </footer>
  <script src="/js/app.js"></script>
</body>
</html>`;
}

// --- Routes ---

// Homepage — town grid
app.get('/', (req, res) => {
  const regionSections = REGIONS.map(region => {
    const regionTowns = TOWNS.filter(t => t.region === region);
    const cards = regionTowns.map(t => `
      <a href="/community/${t.slug}" class="town-card">
        <div class="town-card__header">
          <h3 class="town-card__name">${t.name}</h3>
          <span class="town-card__state">${t.state}</span>
        </div>
        <p class="town-card__hero">${t.hero}</p>
        <ul class="town-card__highlights">
          ${t.highlights.map(h => `<li>${h}</li>`).join('')}
        </ul>
        <span class="town-card__cta">Explore Community →</span>
      </a>
    `).join('');

    return `
      <section class="region">
        <h2 class="region__title">${region}</h2>
        <div class="town-grid">${cards}</div>
      </section>
    `;
  }).join('');

  const body = `
    <section class="hero">
      <div class="container">
        <h1 class="hero__title">Discover Your Next Community</h1>
        <p class="hero__subtitle">Explore the neighborhoods we serve across New Hampshire and Florida. Find local dining, coffee shops, parks, schools, and more.</p>
      </div>
    </section>
    <div class="container">
      ${regionSections}
    </div>
  `;

  res.send(renderPage('Community Guides', body));
});

// Town detail page
app.get('/community/:slug', (req, res) => {
  const town = TOWNS.find(t => t.slug === req.params.slug);
  if (!town) {
    return res.status(404).send(renderPage('Not Found', '<div class="container"><h1>Community not found</h1><p><a href="/">← Back to all communities</a></p></div>'));
  }

  const tabs = PLACE_CATEGORIES.map((cat, i) => `
    <button class="tab ${i === 0 ? 'tab--active' : ''}" data-category="${cat.id}" data-types="${cat.types.join(',')}">${cat.icon} ${cat.label}</button>
  `).join('');

  const body = `
    <section class="community-hero">
      <div class="container">
        <nav class="breadcrumb">
          <a href="/">Communities</a> → <span>${town.name}, ${town.state}</span>
        </nav>
        <h1 class="community-hero__title">${town.name}, ${town.state}</h1>
        <p class="community-hero__tagline">${town.hero}</p>
      </div>
    </section>

    <section class="community-about">
      <div class="container">
        <h2>About ${town.name}</h2>
        <p>${town.about}</p>
        <div class="highlights-grid">
          ${town.highlights.map(h => `<div class="highlight-badge">${h}</div>`).join('')}
        </div>
      </div>
    </section>

    <section class="community-geo">
      <div class="container">
        <h2>Living in ${town.name}</h2>
        <div class="geo-grid">
          <div class="geo-card">
            <h3>🏡 Real Estate</h3>
            <p>Interested in homes in ${town.name}? The Hoover Home Team specializes in ${town.region} real estate. Whether you're buying your first home or selling, we know this market inside and out.</p>
            <a href="https://thehooverhometeam.com" class="geo-link" target="_blank" rel="noopener">Browse ${town.name} Listings →</a>
          </div>
          <div class="geo-card">
            <h3>📍 Location</h3>
            <p>${town.name} is located in ${town.region}, offering ${town.state === 'NH' ? 'no sales tax, no income tax, and easy access to Boston' : 'year-round sunshine, no state income tax, and easy beach access'}.</p>
          </div>
          <div class="geo-card">
            <h3>🏫 Community</h3>
            <p>${town.about.split('.').slice(0, 2).join('.')}.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="community-places">
      <div class="container">
        <h2>Local Places in ${town.name}</h2>
        <div class="tabs" id="placeTabs">
          ${tabs}
        </div>
        <div class="places-grid" id="placesGrid" data-town="${town.slug}" data-lat="${town.lat}" data-lng="${town.lng}">
          <div class="places-loading">Loading local places...</div>
        </div>
      </div>
    </section>

    <section class="community-cta">
      <div class="container">
        <h2>Ready to Call ${town.name} Home?</h2>
        <p>The Hoover Home Team is here to help you find the perfect property in ${town.name}, ${town.state}.</p>
        <a href="https://thehooverhometeam.com" class="btn btn--primary" target="_blank" rel="noopener">Get in Touch</a>
      </div>
    </section>
  `;

  res.send(renderPage(`${town.name}, ${town.state} — Community Guide`, body, { activeTown: town.slug }));
});

// --- API Routes ---

// Get places for a town + category
app.get('/api/places/:slug/:category', async (req, res) => {
  if (!API_KEY) {
    return res.status(500).json({ success: false, error: 'Google Places API key not configured' });
  }

  const town = TOWNS.find(t => t.slug === req.params.slug);
  if (!town) {
    return res.status(404).json({ success: false, error: 'Town not found' });
  }

  const category = PLACE_CATEGORIES.find(c => c.id === req.params.category);
  if (!category) {
    return res.status(400).json({ success: false, error: 'Invalid category' });
  }

  try {
    const { places, fromCache } = await getPlaces(town, category, API_KEY);
    res.json({ success: true, data: { places, fromCache, town: town.slug, category: category.id } });
  } catch (err) {
    console.error(`Places API error for ${town.slug}/${category.id}:`, err.message); // keep
    res.status(502).json({ success: false, error: 'Failed to fetch places from Google' });
  }
});

// Photo proxy (avoids exposing API key to client)
app.get('/api/photo/*photoRef', (req, res) => {
  if (!API_KEY) {
    return res.status(500).json({ success: false, error: 'API key not configured' });
  }

  const maxWidth = parseInt(req.query.w, 10) || 400;
  const url = getPhotoUrl(req.params.photoRef, API_KEY, maxWidth);
  if (!url) {
    return res.status(400).json({ success: false, error: 'Invalid photo reference' });
  }

  res.redirect(url);
});

// Cache stats (for admin/debug)
app.get('/api/cache/stats', (req, res) => {
  res.json({ success: true, data: getCacheStats() });
});

// Health check
app.get('/api/health', (req, res) => {
  res.json({
    success: true,
    data: {
      status: 'ok',
      hasApiKey: !!API_KEY,
      towns: TOWNS.length,
      uptime: process.uptime()
    }
  });
});

// --- Start ---
app.listen(PORT, () => {
  console.log(`thht-communities running on port ${PORT}`); // keep
  console.log(`API key configured: ${!!API_KEY}`); // keep
  console.log(`Serving ${TOWNS.length} communities`); // keep
});
