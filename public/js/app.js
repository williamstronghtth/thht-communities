// thht-communities — client-side JS
// Handles: tab switching, lazy-loading Places data, mobile nav

(function () {
  'use strict';

  // --- Mobile nav toggle ---
  const menuBtn = document.getElementById('menuBtn');
  const navLinks = document.getElementById('navLinks');

  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', () => {
      navLinks.classList.toggle('header__links--open');
    });

    // Close menu when clicking outside
    document.addEventListener('click', (e) => {
      if (!menuBtn.contains(e.target) && !navLinks.contains(e.target)) {
        navLinks.classList.remove('header__links--open');
      }
    });
  }

  // --- Places tab system ---
  const placesGrid = document.getElementById('placesGrid');
  const placeTabs = document.getElementById('placeTabs');

  if (!placesGrid || !placeTabs) return;

  const townSlug = placesGrid.dataset.town;
  const placesCache = {};

  // Load initial tab
  const firstTab = placeTabs.querySelector('.tab--active');
  if (firstTab) {
    loadPlaces(firstTab.dataset.category);
  }

  // Tab click handler
  placeTabs.addEventListener('click', (e) => {
    const tab = e.target.closest('.tab');
    if (!tab) return;

    // Update active state
    placeTabs.querySelectorAll('.tab').forEach(t => t.classList.remove('tab--active'));
    tab.classList.add('tab--active');

    loadPlaces(tab.dataset.category);
  });

  // Prefetch adjacent tabs after initial load
  function prefetchAdjacentTabs(currentCategory) {
    const tabs = Array.from(placeTabs.querySelectorAll('.tab'));
    const currentIndex = tabs.findIndex(t => t.dataset.category === currentCategory);

    const adjacentIndices = [currentIndex - 1, currentIndex + 1].filter(
      i => i >= 0 && i < tabs.length
    );

    // Prefetch after a short delay to not block the UI
    setTimeout(() => {
      adjacentIndices.forEach(i => {
        const cat = tabs[i].dataset.category;
        if (!placesCache[cat]) {
          fetchPlacesData(cat).then(data => {
            placesCache[cat] = data;
          }).catch(() => {
            // Prefetch failure is fine — will retry on tab click
          });
        }
      });
    }, 1000);
  }

  async function fetchPlacesData(category) {
    const response = await fetch(`/api/places/${townSlug}/${category}`);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const json = await response.json();
    if (!json.success) {
      throw new Error(json.error || 'Unknown error');
    }
    return json.data.places;
  }

  async function loadPlaces(category) {
    // Check cache first
    if (placesCache[category]) {
      renderPlaces(placesCache[category]);
      return;
    }

    // Show loading
    placesGrid.innerHTML = '<div class="places-loading">Loading local places...</div>';

    try {
      const places = await fetchPlacesData(category);
      placesCache[category] = places;
      renderPlaces(places);
      prefetchAdjacentTabs(category);
    } catch (err) {
      placesGrid.innerHTML = `<div class="places-empty">
        <p>Unable to load places right now.</p>
        <p style="font-size: 0.85rem; margin-top: 0.5rem;">Please try again in a moment.</p>
      </div>`;
      showToast('Failed to load places — please try again', true);
    }
  }

  function renderPlaces(places) {
    if (!places || places.length === 0) {
      placesGrid.innerHTML = '<div class="places-empty"><p>No places found in this category yet.</p></div>';
      return;
    }

    const cards = places.map(place => {
      const photoHtml = place.photoRef
        ? `<img class="place-card__photo" src="/api/photo/${place.photoRef}?w=400" alt="${escapeHtml(place.name)}" loading="lazy">`
        : '';

      const starsHtml = place.rating
        ? `<div class="place-card__rating">
            <span class="place-card__stars">${renderStars(place.rating)}</span>
            <span>${place.rating}</span>
            <span class="place-card__reviews">(${place.reviewCount})</span>
          </div>`
        : '';

      const statusHtml = place.isOpen !== null
        ? `<span class="place-card__status ${place.isOpen ? 'place-card__status--open' : 'place-card__status--closed'}">
            ${place.isOpen ? '● Open' : '● Closed'}
          </span>`
        : '';

      const mapsLink = place.mapsUrl
        ? `<a href="${place.mapsUrl}" class="place-card__link" target="_blank" rel="noopener">View on Google Maps →</a>`
        : '';

      return `
        <div class="place-card">
          ${photoHtml}
          <div class="place-card__name">${escapeHtml(place.name)}</div>
          <div class="place-card__address">${escapeHtml(place.address)}</div>
          <div class="place-card__meta">
            ${starsHtml}
            ${statusHtml}
          </div>
          ${mapsLink}
        </div>
      `;
    }).join('');

    placesGrid.innerHTML = cards;
  }

  function renderStars(rating) {
    const full = Math.floor(rating);
    const hasHalf = rating - full >= 0.25;
    let stars = '★'.repeat(full);
    if (hasHalf) stars += '½';
    return stars;
  }

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  // --- Toast notification ---
  let toastTimer = null;

  function showToast(message, isError = false) {
    // Remove existing toast
    const existing = document.querySelector('.toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = `toast ${isError ? 'toast--error' : ''}`;
    toast.textContent = message;
    document.body.appendChild(toast);

    // Trigger animation
    requestAnimationFrame(() => {
      toast.classList.add('toast--visible');
    });

    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toast.classList.remove('toast--visible');
      setTimeout(() => toast.remove(), 300);
    }, 4000);
  }
})();
