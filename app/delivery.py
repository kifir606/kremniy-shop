import math
from typing import Optional

SHOP_LOCATION = (59.9206, 30.3556)
BASE_COST = 390
INCLUDED_KM = 10
COST_PER_KM = 25
MAX_DISTANCE_KM = 40
FREE_FROM = 100_000


def distance_km(lat: float, lon: float) -> float:
    lat1, lon1 = map(math.radians, SHOP_LOCATION)
    lat2, lon2 = math.radians(lat), math.radians(lon)
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def delivery_cost(distance: float, items_total: int) -> Optional[int]:
    if distance > MAX_DISTANCE_KM:
        return None
    if items_total >= FREE_FROM:
        return 0
    extra_km = max(0, math.ceil(distance) - INCLUDED_KM)
    return BASE_COST + extra_km * COST_PER_KM
