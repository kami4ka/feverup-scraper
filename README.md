# FeverUp Scraper

A Python scraper for extracting event listings from [FeverUp.com](https://feverup.com/) using the [ScrapingAnt](https://scrapingant.com/) web scraping API.

## Features

- Scrapes event listings from FeverUp.com across multiple cities
- Extracts comprehensive event details:
  - Plan ID and title
  - Venue name
  - Rating and review count
  - Price (current and original if discounted)
  - Event URL
  - Image URL
- Supports 30+ cities worldwide (US and International)
- Handles infinite scroll pagination via JavaScript execution
- Exports data to CSV and JSON formats
- Deduplicates events automatically
- Uses CSS selectors for reliable extraction

## Prerequisites

- Python 3.8+
- ScrapingAnt API key ([Get free API key](https://scrapingant.com/))

> **Note:** The ScrapingAnt free plan has a concurrency limit of 1 thread. For higher throughput, consider upgrading to a paid plan.

## Installation

1. Clone this repository:
```bash
git clone https://github.com/kami4ka/feverup-scraper.git
cd feverup-scraper
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set your ScrapingAnt API key:
```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

## Usage

### Basic Usage

Scrape events from New York and Los Angeles (default):
```bash
python main.py
```

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --city TEXT              Scrape a specific city only
  --cities TEXT...         Scrape multiple specific cities
  --all-cities             Scrape all available cities
  -o, --output PATH        Output CSV file path (default: output/feverup_events.csv)
  --json                   Also export to JSON format
  -v, --verbose            Enable verbose output
  --api-key TEXT           ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)
  --list-cities            List available cities and exit
```

### Examples

Scrape with verbose output:
```bash
python main.py --verbose
```

Scrape a specific city:
```bash
python main.py --city new-york --verbose
```

Scrape multiple cities:
```bash
python main.py --cities new-york miami london --verbose
```

Scrape all available cities:
```bash
python main.py --all-cities --verbose
```

Export to both CSV and JSON:
```bash
python main.py --json -o output/events.csv
```

List available cities:
```bash
python main.py --list-cities
```

## Available Cities

### US Cities
- `new-york` - New York
- `los-angeles` - Los Angeles
- `chicago` - Chicago
- `miami` - Miami
- `san-francisco` - San Francisco
- `boston` - Boston
- `washington-dc` - Washington DC
- `las-vegas` - Las Vegas
- `austin` - Austin
- `seattle` - Seattle
- `denver` - Denver
- `atlanta` - Atlanta
- `houston` - Houston
- `dallas` - Dallas
- `philadelphia` - Philadelphia

### International Cities
- `london` - London
- `paris` - Paris
- `barcelona` - Barcelona
- `madrid` - Madrid
- `berlin` - Berlin
- `amsterdam` - Amsterdam
- `lisbon` - Lisbon
- `rome` - Rome
- `milan` - Milan
- `dublin` - Dublin
- `sydney` - Sydney
- `melbourne` - Melbourne
- `toronto` - Toronto
- `mexico-city` - Mexico City

## Output Format

### CSV Fields

| Field | Description | Example |
|-------|-------------|---------|
| plan_id | Unique event identifier | 385958 |
| title | Event name/title | ARTE MUSEUM: An Immersive Media Art Exhibition |
| venue | Venue name | Arte Museum New York |
| rating | Average rating (1-5) | 4.7 |
| review_count | Number of reviews | 4492 |
| price | Current ticket price | $35.00 |
| original_price | Original price if discounted | $45.00 |
| event_url | Direct link to event | https://feverup.com/m/385958 |
| image_url | Event image URL | https://applications-media.feverup.com/... |
| city | City name | New York |
| scraped_at | Timestamp of scraping | 2026-01-07T10:30:00Z |

### Sample Output

```csv
plan_id,title,venue,rating,review_count,price,original_price,event_url,image_url,city,scraped_at
385958,ARTE MUSEUM: An Immersive Media Art Exhibition,Arte Museum New York,4.7,4492,$35.00,,https://feverup.com/m/385958,https://...,New York,2026-01-07T10:30:00Z
```

## Project Structure

```
FeverUpScraper/
├── config.py          # Configuration settings and CSS selectors
├── models.py          # Event and EventCollection data classes
├── utils.py           # Utility functions for parsing
├── scraper.py         # Main scraper class
├── main.py            # CLI entry point
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore patterns
├── output/            # Output directory for scraped data
│   └── .gitkeep
└── README.md          # This file
```

## How It Works

The scraper fetches city search pages from FeverUp.com using ScrapingAnt's browser rendering capability.

Each event card contains:
- Event image and title
- Venue name
- Rating and review count
- Ticket price
- Direct event URL

The scraper:
1. Navigates to the city's search page
2. Parses the HTML to extract event data using CSS selectors
3. Deduplicates events by plan ID across multiple cities
4. Exports to CSV/JSON format

Each city page loads approximately 20 events on initial load. To scrape more events, use the `--cities` option to scrape multiple cities.

## License

MIT License

## Disclaimer

This scraper is for educational purposes only. Please respect FeverUp.com's terms of service and rate limits when using this tool. Always ensure your scraping activities comply with applicable laws and website policies.
