// Google Places API service with in-memory caching
// Uses Places API (New) — Nearby Search

const CACHE_TTL_MS = 60 * 60 * 1000; // 1 hour
const cache = new Map();

/**
 * Build cache key from town slug + category ID
 */
const cacheKey = (townSlug, categoryId) => `${townSlug}:${categoryId}`;

/**
 * Check if cached entry is still fresh
 */
const isFresh = (entry) => entry && (Date.now() - entry.timestamp < CACHE_TTL_MS);

/**
 * Fetch nearby places from Google Places API (New)
 * Uses the Nearby Search endpoint
 */
async function fetchNearbyPlaces(lat, lng, radius, types, apiKey) {
  const url = 'https://places.googleapis.com/v1/places:searchNearby';

  const body = {
    includedTypes: types,
    maxResultCount: 20,
    locationRestriction: {
      circle: {
        center: { latitude: lat, longitude: lng },
        radius: radius
      }
    }
  };

  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Goog-Api-Key': apiKey,
      'X-Goog-FieldMask': 'places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.types,places.googleMapsUri,places.regularOpeningHours,places.photos,places.primaryType'
    },
    body: JSON.stringify(body)
  });

  if (!response.ok) {
    const errorBody = await response.text();
    throw new Error(`Places API error ${response.status}: ${errorBody}`);
  }

  const data = await response.json();
  return formatPlaces(data.places || []);
}

/**
 * Format raw Places API response into clean objects
 */
function formatPlaces(places) {
  return places.map(place => ({
    name: place.displayName?.text || 'Unknown',
    address: place.formattedAddress || '',
    rating: place.rating || null,
    reviewCount: place.userRatingCount || 0,
    type: place.primaryType || '',
    mapsUrl: place.googleMapsUri || '',
    isOpen: place.regularOpeningHours?.openNow ?? null,
    photoRef: place.photos?.[0]?.name || null
  }));
}

/**
 * Get places for a town + category, with caching
 */
async function getPlaces(town, category, apiKey) {
  const key = cacheKey(town.slug, category.id);
  const cached = cache.get(key);

  if (isFresh(cached)) {
    return { places: cached.data, fromCache: true };
  }

  const places = await fetchNearbyPlaces(
    town.lat,
    town.lng,
    town.radius,
    category.types,
    apiKey
  );

  cache.set(key, { data: places, timestamp: Date.now() });
  return { places, fromCache: false };
}

/**
 * Get photo URL for a place photo reference
 */
function getPhotoUrl(photoRef, apiKey, maxWidth = 400) {
  if (!photoRef) return null;
  return `https://places.googleapis.com/v1/${photoRef}/media?maxWidthPx=${maxWidth}&key=${apiKey}`;
}

/**
 * Calculate distance between two points using Haversine formula
 */
function haversineDistance(lat1, lng1, lat2, lng2) {
  const R = 3959; // Earth's radius in miles
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2 +
            Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) *
            Math.sin(dLng / 2) ** 2;
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}

function toRad(deg) {
  return deg * (Math.PI / 180);
}

/**
 * Clear cache (useful for admin/debug)
 */
function clearCache() {
  cache.clear();
}

function getCacheStats() {
  let fresh = 0;
  let stale = 0;
  for (const entry of cache.values()) {
    if (isFresh(entry)) fresh++;
    else stale++;
  }
  return { total: cache.size, fresh, stale };
}

module.exports = {
  getPlaces,
  getPhotoUrl,
  haversineDistance,
  clearCache,
  getCacheStats
};
