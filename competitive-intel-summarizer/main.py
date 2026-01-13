#!/usr/bin/env python3
"""
Competitive Intelligence Summarizer - Main Script

Fetches competitive intelligence from various sources, stores in database,
and generates AI-powered summaries.
"""

import os
import sys
from datetime import datetime
from collections import defaultdict

import config
from database import CompetitiveIntelDB
from fetchers import RSSFeedFetcher, WebScraperFetcher, AppStoreFetcher
from summarizer import CompetitiveIntelSummarizer


def fetch_all_sources(db: CompetitiveIntelDB):
    """
    Fetch data from all configured sources and store in database
    """
    print("=" * 60)
    print("FETCHING COMPETITIVE INTELLIGENCE")
    print("=" * 60)

    total_new_items = 0

    for competitor_name, competitor_info in config.COMPETITORS.items():
        print(f"\nProcessing {competitor_name}...")

        # Try RSS feed first
        rss_feed_url = competitor_info.get('rss_feed')
        if not rss_feed_url:
            # Try to detect RSS feed
            newsroom_url = competitor_info.get('newsroom_url')
            if newsroom_url:
                print(f"  Detecting RSS feed from {newsroom_url}...")
                rss_feed_url = RSSFeedFetcher.detect_rss_feed(newsroom_url)

        if rss_feed_url:
            print(f"  Fetching RSS feed: {rss_feed_url}")
            items = RSSFeedFetcher.fetch(rss_feed_url, competitor_name)
            print(f"  Found {len(items)} items from RSS")

            for item in items:
                added = db.add_item(**item)
                if added:
                    total_new_items += 1
        else:
            # Fall back to web scraping
            print(f"  No RSS feed found, attempting web scraping...")
            if competitor_name == "Booking.com":
                items = WebScraperFetcher.fetch_booking_news(competitor_name)
            elif competitor_name == "Hopper":
                items = WebScraperFetcher.fetch_hopper_news(competitor_name)
            else:
                items = []

            print(f"  Found {len(items)} items from web scraping")

            for item in items:
                added = db.add_item(**item)
                if added:
                    total_new_items += 1

        # Fetch App Store release notes
        app_store_id = competitor_info.get('app_store_id')
        if app_store_id:
            print(f"  Fetching App Store data for {app_store_id}...")
            items = AppStoreFetcher.fetch(app_store_id, competitor_name)
            print(f"  Found {len(items)} items from App Store")

            for item in items:
                added = db.add_item(**item)
                if added:
                    total_new_items += 1

    print(f"\n{total_new_items} new items added to database")
    print("=" * 60)
    print()


def generate_summary(db: CompetitiveIntelDB):
    """
    Generate and output competitive intelligence summary
    """
    print("=" * 60)
    print("GENERATING SUMMARY")
    print("=" * 60)
    print()

    # Get recent items grouped by competitor
    recent_items = db.get_recent_items(days=config.DAYS_TO_SUMMARIZE)

    # Group items by competitor
    items_by_competitor = defaultdict(list)
    for item in recent_items:
        items_by_competitor[item['competitor_name']].append(item)

    print(f"Found {len(recent_items)} total items from past {config.DAYS_TO_SUMMARIZE} days")
    print(f"Competitors: {', '.join(items_by_competitor.keys())}\n")

    # Generate digest
    summarizer = CompetitiveIntelSummarizer()
    digest = summarizer.generate_digest(items_by_competitor)

    # Print to console
    print("\n" + "=" * 60)
    print(digest)
    print("=" * 60)

    # Save to file
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    filename = f"digest_{datetime.now().strftime('%Y-%m-%d')}.md"
    filepath = os.path.join(config.OUTPUT_DIR, filename)

    with open(filepath, 'w') as f:
        f.write(digest)

    print(f"\nDigest saved to: {filepath}")


def show_stats(db: CompetitiveIntelDB):
    """Display database statistics"""
    stats = db.get_stats()
    print("\nDatabase Statistics:")
    print(f"  Total items: {stats['total_items']}")
    print("  Items by competitor:")
    for competitor, count in stats['items_by_competitor'].items():
        print(f"    {competitor}: {count}")


def main():
    """Main entry point"""
    print("\n" + "=" * 60)
    print("COMPETITIVE INTELLIGENCE SUMMARIZER")
    print("=" * 60)
    print()

    # Parse command line arguments first
    command = sys.argv[1].lower() if len(sys.argv) > 1 else "default"

    # Show help without requiring API key
    if command == "help":
        print("Usage: python main.py [command]")
        print("\nCommands:")
        print("  fetch      - Fetch new data from all sources")
        print("  summarize  - Generate summary from stored data")
        print("  stats      - Show database statistics")
        print("  help       - Show this help message")
        print("\nDefault (no command): Fetch data and generate summary")
        print()
        return

    # Check for API key (required for fetch and summarize)
    if command in ["fetch", "summarize", "default"]:
        if config.ANTHROPIC_API_KEY == "your-api-key-here":
            print("ERROR: Please set your ANTHROPIC_API_KEY in config.py or as an environment variable")
            print("Hint: export ANTHROPIC_API_KEY='your-key' or edit config.py")
            sys.exit(1)

    # Initialize database
    db = CompetitiveIntelDB()

    if command == "fetch":
        fetch_all_sources(db)
        show_stats(db)

    elif command == "summarize":
        generate_summary(db)

    elif command == "stats":
        show_stats(db)

    elif command == "default":
        # Default: fetch and summarize
        fetch_all_sources(db)
        generate_summary(db)
        show_stats(db)

    else:
        print(f"Unknown command: {command}")
        print("Run 'python main.py help' for usage information")

    print()


if __name__ == "__main__":
    main()
