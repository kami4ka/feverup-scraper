#!/usr/bin/env python3
"""
FeverUp Scraper - CLI entry point.

Scrape event listings from FeverUp.com using ScrapingAnt API.
"""

import argparse
import sys
from pathlib import Path

from config import (
    CITIES,
    DEFAULT_CITIES,
    OUTPUT_DIR,
    DEFAULT_CSV_FILENAME,
    DEFAULT_JSON_FILENAME,
)
from scraper import FeverUpScraper


def list_cities():
    """Print available cities."""
    print("\nAvailable cities:")
    print("-" * 40)

    # Group by region
    us_cities = []
    intl_cities = []

    us_slugs = [
        "new-york", "los-angeles", "chicago", "miami", "san-francisco",
        "boston", "washington-dc", "las-vegas", "austin", "seattle",
        "denver", "atlanta", "houston", "dallas", "philadelphia"
    ]

    for slug, name in sorted(CITIES.items(), key=lambda x: x[1]):
        if slug in us_slugs:
            us_cities.append((slug, name))
        else:
            intl_cities.append((slug, name))

    print("\nUS Cities:")
    for slug, name in us_cities:
        print(f"  {slug:<20} {name}")

    print("\nInternational Cities:")
    for slug, name in intl_cities:
        print(f"  {slug:<20} {name}")

    print()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape event listings from FeverUp.com",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Scrape default cities (New York, Los Angeles)
  %(prog)s --city new-york           # Scrape specific city
  %(prog)s --cities new-york miami   # Scrape multiple cities
  %(prog)s --all-cities              # Scrape all available cities
  %(prog)s --scrolls 5               # More scrolls = more events per city
  %(prog)s --json                    # Also export to JSON
  %(prog)s --list-cities             # Show available cities
        """
    )

    parser.add_argument(
        "--city",
        type=str,
        help="Scrape a specific city only",
    )
    parser.add_argument(
        "--cities",
        type=str,
        nargs="+",
        help="Scrape multiple specific cities",
    )
    parser.add_argument(
        "--all-cities",
        action="store_true",
        help="Scrape all available cities",
    )
    parser.add_argument(
        "--scrolls",
        type=int,
        default=3,
        help="Number of scrolls for infinite scroll pagination (default: 3, ~60 events/city)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=str(Path(OUTPUT_DIR) / DEFAULT_CSV_FILENAME),
        help=f"Output CSV file path (default: {OUTPUT_DIR}/{DEFAULT_CSV_FILENAME})",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )
    parser.add_argument(
        "--list-cities",
        action="store_true",
        help="List available cities and exit",
    )

    args = parser.parse_args()

    # Handle --list-cities
    if args.list_cities:
        list_cities()
        return 0

    # Determine which cities to scrape
    if args.all_cities:
        cities = list(CITIES.keys())
    elif args.cities:
        cities = args.cities
    elif args.city:
        cities = [args.city]
    else:
        cities = DEFAULT_CITIES

    # Validate cities
    invalid_cities = [c for c in cities if c not in CITIES]
    if invalid_cities:
        print(f"Warning: Unknown cities: {', '.join(invalid_cities)}")
        print("Use --list-cities to see available options.")
        # Continue anyway, might still work

    print(f"FeverUp Scraper")
    print(f"===============")
    print(f"Cities to scrape: {', '.join(cities)}")
    print(f"Scrolls per city: {args.scrolls} (~{args.scrolls * 20} events/city)")
    print()

    try:
        scraper = FeverUpScraper(api_key=args.api_key, verbose=args.verbose)
    except ValueError as e:
        print(f"Error: {e}")
        return 1

    # Scrape cities
    total = scraper.scrape_cities(cities, scroll_count=args.scrolls)

    if total == 0:
        print("No events found.")
        return 1

    print(f"\nTotal events collected: {total}")

    # Export to CSV
    csv_path = scraper.export_csv(args.output)
    print(f"CSV exported to: {csv_path}")

    # Export to JSON if requested
    if args.json:
        json_path = args.output.rsplit(".", 1)[0] + ".json"
        json_path = scraper.export_json(json_path)
        print(f"JSON exported to: {json_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
