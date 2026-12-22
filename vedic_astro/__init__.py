"""
Vedic Astrology (Jyotish) Python Library built from scratch (v1.8.0).
"""
from .engine import VedicHoroscope
from .cities import (
    WORLD_CITIES, DEFAULT_CHART, CITY_PRESETS,
    find_city, search_cities, resolve_tz_offset,
)
from .constants import SIGNS, PLANETS_9, PLANETS_7
from .guidance import GLOSSARY, TAB_GUIDES, HOUSE_QUICK_GUIDE, TOOLTIPS, build_personalized_walkthrough
from .compatibility import compute_ashtakoota_match, compute_avakhada_and_tara
from .candid_analysis import build_candid_astrologer_report

__version__ = "1.8.0"
__all__ = [
    "VedicHoroscope", "WORLD_CITIES", "DEFAULT_CHART", "CITY_PRESETS",
    "find_city", "search_cities", "resolve_tz_offset",
    "SIGNS", "PLANETS_9", "PLANETS_7",
    "GLOSSARY", "TAB_GUIDES", "HOUSE_QUICK_GUIDE", "TOOLTIPS", "build_personalized_walkthrough",
    "compute_ashtakoota_match", "compute_avakhada_and_tara",
]
