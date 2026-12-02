const GEOCODER_URL = "https://nominatim.openstreetmap.org/search";
const SHOP_LOCATION = { lat: 59.9206, lon: 30.3556 };
const DELIVERY_RULES = { base: 390, includedKm: 10, perKm: 25, maxKm: 40, freeFrom: 100000 };
const GEOCODER_TIMEOUT_MS = 8000;

function distanceKm(from, to) {
  const toRad = (degrees) => (degrees * Math.PI) / 180;
  const earthRadius = 6371;
  const dLat = toRad(to.lat - from.lat);
  const dLon = toRad(to.lon - from.lon);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(from.lat)) * Math.cos(toRad(to.lat)) * Math.sin(dLon / 2) ** 2;
  return 2 * earthRadius * Math.asin(Math.sqrt(a));
}

function deliveryCost(distance, itemsTotal) {
  if (distance > DELIVERY_RULES.maxKm) return null;
  if (itemsTotal >= DELIVERY_RULES.freeFrom) return 0;
  const extraKm = Math.max(0, Math.ceil(distance) - DELIVERY_RULES.includedKm);
  return DELIVERY_RULES.base + extraKm * DELIVERY_RULES.perKm;
}

async function findAddress(query) {
  const params = new URLSearchParams({
    q: query,
    format: "jsonv2",
    limit: "1",
    countrycodes: "ru",
    "accept-language": "ru",
    viewbox: "29.4,60.3,31.0,59.6",
  });
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), GEOCODER_TIMEOUT_MS);
  let response;
  try {
    response = await fetch(`${GEOCODER_URL}?${params}`, { signal: controller.signal });
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("Сервис адресов не ответил за 8 секунд. Попробуйте ещё раз или выберите самовывоз.");
    }
    throw new Error("Не удалось связаться с сервисом адресов. Проверьте подключение к интернету или выберите самовывоз.");
  } finally {
    clearTimeout(timer);
  }
  if (!response.ok) {
    throw new Error(`Сервис адресов временно недоступен (ошибка ${response.status}). Попробуйте позже или выберите самовывоз.`);
  }
  const results = await response.json();
  if (!Array.isArray(results) || results.length === 0) return null;
  const place = results[0];
  const location = { lat: Number(place.lat), lon: Number(place.lon) };
  return {
    ...location,
    label: place.display_name,
    distance: Math.round(distanceKm(SHOP_LOCATION, location) * 10) / 10,
  };
}

function mapLink(place) {
  return `https://www.openstreetmap.org/?mlat=${place.lat}&mlon=${place.lon}#map=16/${place.lat}/${place.lon}`;
}
