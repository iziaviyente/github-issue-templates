"""
Fetchers for various competitive intelligence sources
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional
import re
from email.utils import parsedate_to_datetime


class RSSFeedFetcher:
    """Fetches items from RSS feeds"""

    @staticmethod
    def fetch(feed_url: str, competitor_name: str) -> List[Dict]:
        """
        Fetch items from an RSS feed using BeautifulSoup
        Returns list of items with: title, content, url, published_date
        """
        items = []
        try:
            response = requests.get(feed_url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            soup = BeautifulSoup(response.content, 'xml')

            # Handle both RSS and Atom feeds
            entries = soup.find_all('item') or soup.find_all('entry')

            for entry in entries:
                # Extract title
                title_elem = entry.find('title')
                title = title_elem.get_text().strip() if title_elem else "Untitled"

                # Extract link
                link_elem = entry.find('link')
                if link_elem:
                    # Handle both RSS (text content) and Atom (href attribute)
                    link = link_elem.get('href') or link_elem.get_text().strip()
                else:
                    link = ""

                # Extract content/description
                content = ""
                content_elem = (entry.find('content') or entry.find('description') or
                               entry.find('summary') or entry.find('content:encoded'))
                if content_elem:
                    # Clean HTML from content
                    content_soup = BeautifulSoup(content_elem.get_text(), 'html.parser')
                    content = content_soup.get_text().strip()

                # Extract published date
                published_date = None
                date_elem = (entry.find('pubDate') or entry.find('published') or
                            entry.find('updated') or entry.find('dc:date'))
                if date_elem:
                    date_text = date_elem.get_text().strip()
                    try:
                        # Try parsing RFC 822 date format (RSS)
                        dt = parsedate_to_datetime(date_text)
                        published_date = dt.isoformat()
                    except:
                        try:
                            # Try ISO 8601 format (Atom)
                            published_date = datetime.fromisoformat(date_text.replace('Z', '+00:00')).isoformat()
                        except:
                            published_date = date_text

                items.append({
                    "competitor_name": competitor_name,
                    "source_type": "rss",
                    "title": title,
                    "content": content,
                    "url": link,
                    "published_date": published_date
                })

        except Exception as e:
            print(f"Error fetching RSS feed for {competitor_name}: {e}")

        return items

    @staticmethod
    def detect_rss_feed(page_url: str) -> Optional[str]:
        """
        Try to detect RSS feed URL from a webpage
        """
        try:
            response = requests.get(page_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for RSS/Atom feed links in the HTML
            rss_links = soup.find_all('link', type=['application/rss+xml', 'application/atom+xml'])
            if rss_links:
                return rss_links[0].get('href')

        except Exception as e:
            print(f"Error detecting RSS feed: {e}")

        return None


class WebScraperFetcher:
    """Scrapes newsroom pages for press releases and articles"""

    @staticmethod
    def fetch_booking_news(competitor_name: str) -> List[Dict]:
        """
        Scrape Booking.com newsroom
        """
        items = []
        url = "https://news.booking.com/en-us/"

        try:
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for article/news elements
            # Note: This is a generic scraper and may need adjustment based on actual site structure
            articles = soup.find_all(['article', 'div'], class_=re.compile('(news|article|post|press)', re.I))

            if not articles:
                # Try finding links that look like news articles
                articles = soup.find_all('a', href=re.compile(r'/(news|press|article)', re.I))

            for article in articles[:20]:  # Limit to 20 items
                try:
                    title_elem = article.find(['h1', 'h2', 'h3', 'h4'])
                    link_elem = article.find('a') if article.name != 'a' else article

                    if not title_elem and article.name == 'a':
                        title_elem = article

                    if title_elem and link_elem:
                        title = title_elem.get_text().strip()
                        link = link_elem.get('href', '')

                        # Make URL absolute
                        if link and not link.startswith('http'):
                            link = f"https://news.booking.com{link}" if link.startswith('/') else f"https://news.booking.com/{link}"

                        # Extract any date info
                        date_elem = article.find(['time', 'span'], class_=re.compile('date', re.I))
                        published_date = None
                        if date_elem:
                            date_text = date_elem.get('datetime') or date_elem.get_text()
                            try:
                                published_date = datetime.fromisoformat(date_text.strip()).isoformat()
                            except:
                                pass

                        # Extract content snippet
                        content = ""
                        content_elem = article.find(['p', 'div'], class_=re.compile('(summary|excerpt|description)', re.I))
                        if content_elem:
                            content = content_elem.get_text().strip()

                        if title and link:
                            items.append({
                                "competitor_name": competitor_name,
                                "source_type": "web_scrape",
                                "title": title,
                                "content": content,
                                "url": link,
                                "published_date": published_date
                            })

                except Exception as e:
                    continue

        except Exception as e:
            print(f"Error scraping Booking.com news: {e}")

        return items

    @staticmethod
    def fetch_hopper_news(competitor_name: str) -> List[Dict]:
        """
        Scrape Hopper newsroom
        """
        items = []
        url = "https://media.hopper.com/news"

        try:
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for article/news elements
            articles = soup.find_all(['article', 'div'], class_=re.compile('(news|article|post|press)', re.I))

            if not articles:
                articles = soup.find_all('a', href=re.compile(r'/(news|press|article)', re.I))

            for article in articles[:20]:  # Limit to 20 items
                try:
                    title_elem = article.find(['h1', 'h2', 'h3', 'h4'])
                    link_elem = article.find('a') if article.name != 'a' else article

                    if not title_elem and article.name == 'a':
                        title_elem = article

                    if title_elem and link_elem:
                        title = title_elem.get_text().strip()
                        link = link_elem.get('href', '')

                        # Make URL absolute
                        if link and not link.startswith('http'):
                            link = f"https://media.hopper.com{link}" if link.startswith('/') else f"https://media.hopper.com/{link}"

                        # Extract date
                        date_elem = article.find(['time', 'span'], class_=re.compile('date', re.I))
                        published_date = None
                        if date_elem:
                            date_text = date_elem.get('datetime') or date_elem.get_text()
                            try:
                                published_date = datetime.fromisoformat(date_text.strip()).isoformat()
                            except:
                                pass

                        # Extract content
                        content = ""
                        content_elem = article.find(['p', 'div'], class_=re.compile('(summary|excerpt|description)', re.I))
                        if content_elem:
                            content = content_elem.get_text().strip()

                        if title and link:
                            items.append({
                                "competitor_name": competitor_name,
                                "source_type": "web_scrape",
                                "title": title,
                                "content": content,
                                "url": link,
                                "published_date": published_date
                            })

                except Exception as e:
                    continue

        except Exception as e:
            print(f"Error scraping Hopper news: {e}")

        return items


class AppStoreFetcher:
    """Fetches app release notes from Apple App Store"""

    @staticmethod
    def fetch(app_id: str, competitor_name: str) -> List[Dict]:
        """
        Fetch release notes from Apple App Store
        Uses the iTunes Search API
        """
        items = []

        try:
            # Remove 'id' prefix if present
            numeric_id = app_id.replace('id', '')

            # Use iTunes Lookup API
            url = f"https://itunes.apple.com/lookup?id={numeric_id}&entity=software"
            response = requests.get(url, timeout=10)
            data = response.json()

            if data.get('resultCount', 0) > 0:
                result = data['results'][0]

                version = result.get('version', 'Unknown')
                release_notes = result.get('releaseNotes', '')
                release_date = result.get('currentVersionReleaseDate', '')

                # Parse release date
                published_date = None
                if release_date:
                    try:
                        published_date = datetime.fromisoformat(release_date.replace('Z', '+00:00')).isoformat()
                    except:
                        published_date = release_date

                app_name = result.get('trackName', 'App')
                app_url = result.get('trackViewUrl', f"https://apps.apple.com/app/{app_id}")

                if release_notes:
                    items.append({
                        "competitor_name": competitor_name,
                        "source_type": "app_store",
                        "title": f"{app_name} - Version {version}",
                        "content": release_notes,
                        "url": app_url,
                        "published_date": published_date
                    })

        except Exception as e:
            print(f"Error fetching App Store data for {competitor_name} ({app_id}): {e}")

        return items
