"""Live disaster events from GDACS (United Nations and European Commission) and the US Geological Survey. No key needed."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from math import asin, cos, radians, sin, sqrt

import requests

GDACS = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP"
USGS = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"
PLACES = "https://geocoding-api.open-meteo.com/v1/search"

KINDS = {"EQ": "Earthquake", "TC": "Cyclone", "FL": "Flood", "VO": "Volcano", "DR": "Drought", "WF": "Wildfire", "TS": "Tsunami"}
LEVELS = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
ADVICE = {
    "Critical": "Follow official orders now. Be ready to leave at once.",
    "High": "Prepare to leave and watch official alerts closely.",
    "Medium": "Stay informed and check your emergency plan.",
    "Low": "No special action. Watch for updates.",
}


@dataclass(frozen=True)
class Event:
    kind: str
    title: str
    level: str
    lat: float
    lng: float
    time: datetime
    source: str
    url: str
    magnitude: float | None = None

    @property
    def advice(self) -> str:
        return ADVICE[self.level]


def _quake_level(alert: str | None, magnitude: float) -> str:
    """The official impact alert decides. Without one, only a very strong quake is raised."""
    if alert in ("red", "orange", "yellow"):
        return {"red": "Critical", "orange": "High", "yellow": "Medium"}[alert]
    if alert is None and magnitude >= 7:
        return "High"
    return "Medium" if magnitude >= 6 else "Low"


def parse_usgs(data: dict) -> list[Event]:
    events = []
    for f in data["features"]:
        p, (lng, lat, *_) = f["properties"], f["geometry"]["coordinates"]
        if p.get("type") != "earthquake" or p.get("mag") is None:
            continue
        events.append(Event(
            "Earthquake", f"M {p['mag']:.1f} {p['place']}", _quake_level(p.get("alert"), p["mag"]), lat, lng,
            datetime.fromtimestamp(p["time"] / 1000, UTC), "USGS", p["url"], p["mag"],
        ))
    return events


def parse_gdacs(data: dict) -> list[Event]:
    events = []
    for f in data["features"]:
        p, (lng, lat, *_) = f["properties"], f["geometry"]["coordinates"]
        kind = KINDS.get(p["eventtype"])
        if kind is None:
            continue
        alert = p.get("alertlevel", "Green").lower()
        magnitude = (p.get("severitydata") or {}).get("severity") if kind == "Earthquake" else None
        level = {"red": "Critical", "orange": "High"}.get(alert) or (_quake_level("green", magnitude or 0) if magnitude else "Low")
        title = p["name"] if magnitude is None else f"M {magnitude:.1f} {p['name']}"
        # Long events such as droughts and floods are dated by their latest update
        when = datetime.fromisoformat(p["todate"]).replace(tzinfo=UTC)
        events.append(Event(kind, title, level, lat, lng, when, "GDACS", p["url"]["report"], magnitude))
    return events


def distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    a, b, c, d = map(radians, (lat1, lng1, lat2, lng2))
    return 12742 * asin(sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2))


def remove_duplicates(events: list[Event]) -> list[Event]:
    """Both sources report the same large earthquakes. Of two reports, the more serious one is kept."""
    kept: list[Event] = []
    for e in sorted(events, key=lambda e: -LEVELS[e.level]):
        same = any(
            k.kind == e.kind == "Earthquake" and k.source != e.source
            and abs((k.time - e.time).total_seconds()) < 120 and distance_km(k.lat, k.lng, e.lat, e.lng) < 100
            for k in kept
        )
        if not same:
            kept.append(e)
    return kept


def current_events(get=requests.get) -> tuple[list[Event], list[str]]:
    """Events, most serious and newest first, and the names of the sources that did not answer."""
    events, failed = [], []
    for name, url, parse in (("GDACS", GDACS, parse_gdacs), ("USGS", USGS, parse_usgs)):
        try:
            response = get(url, timeout=20)
            response.raise_for_status()
            events += parse(response.json())
        except (requests.RequestException, KeyError, TypeError, ValueError):
            failed.append(name)
    return sorted(remove_duplicates(events), key=lambda e: (-LEVELS[e.level], -e.time.timestamp())), failed


def find_place(name: str, get=requests.get) -> tuple[str, float, float] | None:
    response = get(PLACES, params={"name": name, "count": 1}, timeout=15)
    response.raise_for_status()
    found = response.json().get("results")
    if not found:
        return None
    place = found[0]
    return ", ".join(filter(None, (place["name"], place.get("admin1"), place.get("country")))), place["latitude"], place["longitude"]


def near(events: list[Event], lat: float, lng: float, km: float = 500) -> list[tuple[float, Event]]:
    """Events within km, nearest first."""
    found = [(distance_km(lat, lng, e.lat, e.lng), e) for e in events]
    return sorted((pair for pair in found if pair[0] <= km), key=lambda pair: pair[0])


def ago(time: datetime, now: datetime | None = None) -> str:
    hours = ((now or datetime.now(UTC)) - time).total_seconds() / 3600
    if hours < 1:
        return "less than an hour ago"
    count, unit = (int(hours), "hour") if hours < 48 else (int(hours // 24), "day")
    return f"{count} {unit}{'s' if count > 1 else ''} ago"
