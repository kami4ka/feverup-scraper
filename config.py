"""Configuration settings for FeverUp scraper."""

# ScrapingAnt API configuration
SCRAPINGANT_BASE_URL = "https://api.scrapingant.com/v2/general"

# FeverUp URL patterns
FEVERUP_BASE_URL = "https://feverup.com"
FEVERUP_SEARCH_URL = "{base}/en/{city}/search"
FEVERUP_EVENT_URL = "{base}/m/{plan_id}"

# Available cities for scraping
CITIES = {
    # US Cities
    "new-york": "New York",
    "los-angeles": "Los Angeles",
    "chicago": "Chicago",
    "miami": "Miami",
    "san-francisco": "San Francisco",
    "boston": "Boston",
    "washington-dc": "Washington DC",
    "las-vegas": "Las Vegas",
    "austin": "Austin",
    "seattle": "Seattle",
    "denver": "Denver",
    "atlanta": "Atlanta",
    "houston": "Houston",
    "dallas": "Dallas",
    "philadelphia": "Philadelphia",
    # International Cities
    "london": "London",
    "paris": "Paris",
    "barcelona": "Barcelona",
    "madrid": "Madrid",
    "berlin": "Berlin",
    "amsterdam": "Amsterdam",
    "lisbon": "Lisbon",
    "rome": "Rome",
    "milan": "Milan",
    "dublin": "Dublin",
    "sydney": "Sydney",
    "melbourne": "Melbourne",
    "toronto": "Toronto",
    "mexico-city": "Mexico City",
}

# Default cities to scrape if none specified
DEFAULT_CITIES = ["new-york", "los-angeles"]

# CSS Selectors for event extraction
SELECTORS = {
    # Event list container
    "event_list": "ul",
    # Individual event items (listitem containing figure)
    "event_item": "li",
    # Event link with plan ID
    "event_link": 'a[href*="/m/"]',
    # Event figure containing image
    "event_figure": "figure",
    # Event title
    "event_title": "h3",
    # Event details container (second link in item)
    "event_details": 'a[href*="/m/"]:not(figure a)',
}

# JavaScript snippet to scroll and load more events
# Uses synchronous scrolling with setTimeout chain
# Note: Double curly braces are escaped for Python .format()
JS_SCROLL_SNIPPET = """
var scrollCount = {scroll_count};
var scrollDelay = 2000;
var currentScroll = 0;

function doScroll() {{
    if (currentScroll < scrollCount) {{
        window.scrollTo(0, document.documentElement.scrollHeight);
        currentScroll++;
        setTimeout(doScroll, scrollDelay);
    }}
}}
doScroll();
"""

# Request configuration
REQUEST_CONFIG = {
    "browser": True,  # Enable browser rendering for JS content
    "wait_for_selector": "figure",  # Wait for event cards to load
    "timeout": 60000,  # 60 second timeout
}

# Output configuration
OUTPUT_DIR = "output"
DEFAULT_CSV_FILENAME = "feverup_events.csv"
DEFAULT_JSON_FILENAME = "feverup_events.json"

# CSV field order
CSV_FIELDS = [
    "plan_id",
    "title",
    "venue",
    "rating",
    "review_count",
    "price",
    "original_price",
    "event_url",
    "image_url",
    "city",
    "scraped_at",
]
