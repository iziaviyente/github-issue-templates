# Competitive Intelligence Summarizer

An automated tool that fetches competitive intelligence from various sources (RSS feeds, newsrooms, app stores) and generates AI-powered summaries using Anthropic's Claude API.

## Features

- **Multi-Source Data Collection**:
  - RSS/Atom feeds (parsed with BeautifulSoup and lxml)
  - Web scraping of newsroom pages
  - Apple App Store release notes via iTunes API

- **Intelligent Storage**:
  - SQLite database with automatic deduplication
  - Tracks competitor name, source type, content, and dates

- **AI-Powered Summarization**:
  - Uses Claude to generate concise, analyst-like summaries
  - Groups insights by competitor
  - Identifies patterns and strategic implications

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your API key in `config.py`:
```python
ANTHROPIC_API_KEY = "your-api-key-here"
```

Or set it as an environment variable:
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

3. Customize competitors and sources in `config.py` as needed.

## Usage

### Run Complete Pipeline (Fetch + Summarize)
```bash
python main.py
```

### Fetch Data Only
```bash
python main.py fetch
```

### Generate Summary from Existing Data
```bash
python main.py summarize
```

### View Database Statistics
```bash
python main.py stats
```

## Configuration

Edit `config.py` to:
- Add/remove competitors
- Configure RSS feeds and newsroom URLs
- Set App Store IDs
- Adjust summarization parameters (days to analyze, etc.)

## Output

- Summaries are printed to the console
- Markdown files are saved to the `digests/` directory with date-stamped filenames
- Format: `digest_YYYY-MM-DD.md`

## Project Structure

```
competitive-intel-summarizer/
├── config.py           # Configuration file
├── database.py         # SQLite database operations
├── fetchers.py         # Data fetchers (RSS, web, App Store)
├── summarizer.py       # AI summarization using Claude
├── main.py            # Main orchestrator script
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Example Output

```markdown
# Competitive Intelligence Digest
Generated: 2026-01-13 10:30:00
Period: Last 7 days

---

## Booking.com
- Launched new AI-powered trip planning feature allowing users to create custom itineraries
- Announced partnership with major airlines for integrated flight+hotel booking
- Expanded sustainable travel program to 50 new cities

## Hopper
- Released price freeze feature allowing customers to lock in prices for 14 days
- Updated app with improved cancellation flexibility options

---

## Patterns and Implications
Both competitors are heavily investing in AI-powered personalization features to enhance user experience. Booking.com's airline partnerships suggest a push toward becoming a more comprehensive travel platform. Hopper continues to differentiate on price protection and flexibility, likely targeting price-conscious travelers.
```

## Requirements

- Python 3.7+
- Anthropic API key
- Internet connection for fetching data

## License

MIT
