"""Refactored scrapers package using the new architecture."""

from .vikings_tv_scraper import VikingsTVScraper
from .norsemen_scraper import NorsemenScraper  
from .vikings_nfl_scraper import VikingsNFLScraper

__all__ = ['VikingsTVScraper', 'NorsemenScraper', 'VikingsNFLScraper']