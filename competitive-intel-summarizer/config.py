"""
Configuration file for Competitive Intelligence Summarizer
"""

import os

# Anthropic API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your-api-key-here")

# Competitor Sources
COMPETITORS = {
    "Booking.com": {
        "newsroom_url": "https://news.booking.com/en-us/",
        "rss_feed": None,  # Will try to detect RSS or scrape
        "app_store_id": "id367003839"
    },
    "Hopper": {
        "newsroom_url": "https://media.hopper.com/news",
        "rss_feed": None,  # Will try to detect RSS or scrape
        "app_store_id": "id904052407"
    }
}

# Database Configuration
DATABASE_PATH = "competitive_intel.db"

# Summarization Configuration
DAYS_TO_SUMMARIZE = 7
MAX_ITEMS_PER_COMPETITOR = 50

# Output Configuration
OUTPUT_DIR = "digests"
