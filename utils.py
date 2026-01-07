"""Utility functions for FeverUp scraper."""

import re
from typing import Optional
from bs4 import Tag

from config import FEVERUP_BASE_URL


def extract_plan_id(url: str) -> Optional[str]:
    """Extract plan ID from FeverUp URL."""
    if not url:
        return None

    # Match /m/{plan_id} pattern
    match = re.search(r'/m/(\d+)', url)
    if match:
        return match.group(1)
    return None


def build_event_url(plan_id: str) -> str:
    """Build full event URL from plan ID."""
    return f"{FEVERUP_BASE_URL}/m/{plan_id}"


def parse_price(text: str) -> tuple[Optional[str], Optional[str]]:
    """
    Parse price text and return (current_price, original_price).
    Handles formats like "$33.08" or "$17.79 $13.78" (original, discounted).
    """
    if not text:
        return None, None

    # Find all price patterns
    prices = re.findall(r'\$[\d,]+\.?\d*', text)

    if len(prices) == 0:
        return None, None
    elif len(prices) == 1:
        return prices[0], None
    else:
        # Multiple prices: first is original (crossed out), second is current
        return prices[1], prices[0]


def parse_rating(text: str) -> Optional[str]:
    """Extract rating from text like '4.7' or '"4.7"'."""
    if not text:
        return None

    # Remove quotes and whitespace
    clean_text = text.strip().strip('"').strip("'")

    # Validate it looks like a rating (number between 0-5)
    try:
        rating = float(clean_text)
        if 0 <= rating <= 5:
            return clean_text
    except ValueError:
        pass

    return None


def parse_review_count(text: str) -> Optional[int]:
    """Extract review count from text like '(336)' or '(4492)'."""
    if not text:
        return None

    # Match number in parentheses
    match = re.search(r'\((\d+)\)', text)
    if match:
        return int(match.group(1))

    # Try plain number
    match = re.search(r'(\d+)', text)
    if match:
        return int(match.group(1))

    return None


def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    # Remove extra whitespace and normalize
    return " ".join(text.split()).strip()


def extract_image_url(figure: Tag) -> Optional[str]:
    """Extract image URL from figure element."""
    if not figure:
        return None

    img = figure.find("img")
    if img:
        # Try srcset first for higher quality
        srcset = img.get("srcset", "")
        if srcset:
            # Get the largest image from srcset
            parts = srcset.split(",")
            if parts:
                # Take the last (usually largest) image
                last_part = parts[-1].strip().split()[0]
                if last_part.startswith("http"):
                    return last_part

        # Fall back to src
        src = img.get("src", "")
        if src and src.startswith("http"):
            return src

    return None


def extract_venue(details_container: Tag) -> Optional[str]:
    """Extract venue name from event details container."""
    if not details_container:
        return None

    # Look for venue in the generic container before the title
    generics = details_container.find_all("div", recursive=True)
    for generic in generics[:5]:  # Check first few divs
        text = clean_text(generic.get_text())
        # Skip if it looks like a rating, price, or review count
        if text and not re.match(r'^[\d.]+$', text) and not text.startswith('$') and not re.match(r'^\(\d+\)$', text):
            # This is likely the venue
            return text

    return None
