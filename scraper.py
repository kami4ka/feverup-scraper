"""FeverUp scraper using ScrapingAnt API."""

import base64
import os
import re
from typing import Optional
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

from config import (
    SCRAPINGANT_BASE_URL,
    FEVERUP_BASE_URL,
    FEVERUP_SEARCH_URL,
    JS_SCROLL_SNIPPET,
    REQUEST_CONFIG,
    CITIES,
)
from models import Event, EventCollection
from utils import (
    extract_plan_id,
    build_event_url,
    parse_price,
    parse_rating,
    parse_review_count,
    clean_text,
    extract_image_url,
)


class FeverUpScraper:
    """Scraper for FeverUp events using ScrapingAnt API."""

    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """
        Initialize the scraper.

        Args:
            api_key: ScrapingAnt API key. If not provided, uses SCRAPINGANT_API_KEY env var.
            verbose: Enable verbose output.
        """
        self.api_key = api_key or os.environ.get("SCRAPINGANT_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key is required. "
                "Set SCRAPINGANT_API_KEY environment variable or pass api_key parameter."
            )
        self.verbose = verbose
        self.collection = EventCollection()

    def _log(self, message: str):
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _build_url(self, target_url: str, scroll_count: int = 0) -> str:
        """Build ScrapingAnt API URL with parameters."""
        params = {
            "url": target_url,
            "x-api-key": self.api_key,
            "browser": "true",
            "wait_for_selector": REQUEST_CONFIG["wait_for_selector"],
        }

        # Add JS snippet for scrolling if needed (must be base64 encoded)
        if scroll_count > 0:
            js_snippet = JS_SCROLL_SNIPPET.format(scroll_count=scroll_count)
            js_snippet_b64 = base64.b64encode(js_snippet.encode()).decode()
            params["js_snippet"] = js_snippet_b64

        return f"{SCRAPINGANT_BASE_URL}?{urlencode(params)}"

    def _fetch_page(self, city: str, scroll_count: int = 0) -> Optional[str]:
        """
        Fetch a page from FeverUp.

        Args:
            city: City slug (e.g., 'new-york')
            scroll_count: Number of times to scroll for infinite scroll pagination

        Returns:
            HTML content or None if request failed.
        """
        target_url = FEVERUP_SEARCH_URL.format(base=FEVERUP_BASE_URL, city=city)
        api_url = self._build_url(target_url, scroll_count)

        self._log(f"Fetching: {target_url} (scrolls: {scroll_count})")

        try:
            response = requests.get(api_url, timeout=REQUEST_CONFIG["timeout"] / 1000)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self._log(f"Error fetching {target_url}: {e}")
            return None

    def _parse_event(self, item: BeautifulSoup, city: str) -> Optional[Event]:
        """
        Parse a single event item from the page.

        Args:
            item: BeautifulSoup element containing event data
            city: City slug for the event

        Returns:
            Event object or None if parsing failed.
        """
        try:
            # Find the event link with plan ID
            event_links = item.find_all("a", href=re.compile(r'/m/\d+'))
            if not event_links:
                return None

            # Get plan ID from first link
            first_link = event_links[0]
            href = first_link.get("href", "")
            plan_id = extract_plan_id(href)
            if not plan_id:
                return None

            # Find figure for image
            figure = item.find("figure")
            image_url = extract_image_url(figure) if figure else None

            # Find title (h3 element)
            title_elem = item.find("h3")
            title = clean_text(title_elem.get_text()) if title_elem else ""

            if not title:
                # Try to get title from link aria-label or img alt
                for link in event_links:
                    img = link.find("img")
                    if img and img.get("alt"):
                        title = clean_text(img.get("alt"))
                        break

            # Find the details link (second link, not in figure)
            details_link = None
            for link in event_links:
                if link.find_parent("figure") is None:
                    details_link = link
                    break

            venue = None
            rating = None
            review_count = None
            price = None
            original_price = None

            if details_link:
                # Get full text content for parsing
                full_text = details_link.get_text(separator=" ")

                # Extract venue - find the div containing venue name (before title)
                # The venue is typically in a sibling div before the h3
                title_h3 = details_link.find("h3")
                if title_h3:
                    # Look for venue in previous siblings or parent's children
                    parent = title_h3.find_parent()
                    if parent:
                        for sibling in parent.children:
                            if sibling == title_h3:
                                break
                            if hasattr(sibling, 'get_text'):
                                # Find nested divs that might contain venue
                                nested_divs = sibling.find_all("div") if hasattr(sibling, 'find_all') else []
                                for div in nested_divs:
                                    div_text = clean_text(div.get_text())
                                    # Venue is usually longer text, not a rating or price
                                    if div_text and len(div_text) > 3:
                                        if not re.match(r'^[\d."]+$', div_text) and \
                                           not div_text.startswith('$') and \
                                           not re.match(r'^\(\d+\)$', div_text):
                                            venue = div_text
                                            break
                                if venue:
                                    break

                # Parse rating - look for pattern like "4.7" (with or without quotes)
                # Rating appears before the review count in parentheses
                rating_match = re.search(r'[""]?([\d]\.\d)[""]?\s*\(\d+\)', full_text)
                if not rating_match:
                    # Try simpler pattern
                    rating_match = re.search(r'[""]?([\d]\.\d)[""]?', full_text)
                if rating_match:
                    try:
                        val = float(rating_match.group(1))
                        if 1.0 <= val <= 5.0:
                            rating = rating_match.group(1)
                    except ValueError:
                        pass

                # Parse review count - look for (number)
                review_match = re.search(r'\((\d+)\)', full_text)
                if review_match:
                    review_count = int(review_match.group(1))

                # Parse prices
                price, original_price = parse_price(full_text)

            return Event(
                plan_id=plan_id,
                title=title,
                venue=venue,
                rating=rating,
                review_count=review_count,
                price=price,
                original_price=original_price,
                event_url=build_event_url(plan_id),
                image_url=image_url,
                city=CITIES.get(city, city),
            )

        except Exception as e:
            self._log(f"Error parsing event: {e}")
            return None

    def _parse_events(self, html: str, city: str) -> list[Event]:
        """
        Parse all events from HTML content.

        Args:
            html: HTML content of the page
            city: City slug

        Returns:
            List of Event objects.
        """
        events = []
        soup = BeautifulSoup(html, "lxml")

        # Find all list items that contain event cards
        # Events are in li elements containing figures with event links
        list_items = soup.find_all("li")

        for item in list_items:
            # Check if this item contains an event (has figure with /m/ link)
            figure = item.find("figure")
            if not figure:
                continue

            event_link = item.find("a", href=re.compile(r'/m/\d+'))
            if not event_link:
                continue

            event = self._parse_event(item, city)
            if event:
                events.append(event)

        return events

    def scrape_city(self, city: str, scroll_count: int = 3) -> int:
        """
        Scrape events from a specific city.

        Args:
            city: City slug (e.g., 'new-york')
            scroll_count: Number of scrolls for infinite scroll (each ~20 events)

        Returns:
            Number of new events added.
        """
        if city not in CITIES:
            self._log(f"Warning: '{city}' is not in known cities list, attempting anyway...")

        html = self._fetch_page(city, scroll_count)
        if not html:
            return 0

        events = self._parse_events(html, city)
        self._log(f"Parsed {len(events)} events from {city}")

        added = self.collection.add_many(events)
        self._log(f"Added {added} new events (total: {len(self.collection)})")

        return added

    def scrape_cities(self, cities: list[str], scroll_count: int = 3) -> int:
        """
        Scrape events from multiple cities.

        Args:
            cities: List of city slugs
            scroll_count: Number of scrolls per city

        Returns:
            Total number of events in collection.
        """
        for city in cities:
            self.scrape_city(city, scroll_count)
            self._log("")  # Blank line between cities

        return len(self.collection)

    def get_events(self) -> list[Event]:
        """Get all scraped events."""
        return self.collection.events

    def export_csv(self, filepath: str) -> str:
        """Export events to CSV file."""
        return self.collection.to_csv(filepath)

    def export_json(self, filepath: str) -> str:
        """Export events to JSON file."""
        return self.collection.to_json(filepath)
