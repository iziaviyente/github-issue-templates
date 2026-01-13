"""
Summarizer module using Anthropic API
"""

from anthropic import Anthropic
from typing import List, Dict
from datetime import datetime
import config


class CompetitiveIntelSummarizer:
    """Generates summaries of competitive intelligence using Anthropic API"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.ANTHROPIC_API_KEY
        self.client = Anthropic(api_key=self.api_key)

    def summarize_competitor(self, competitor_name: str, items: List[Dict]) -> str:
        """
        Summarize items for a single competitor
        Returns 2-3 bullet points or empty string if nothing notable
        """
        if not items:
            return ""

        # Build context from items
        context = f"Competitor: {competitor_name}\n\n"
        context += "Recent updates:\n\n"

        for item in items:
            context += f"Title: {item['title']}\n"
            if item.get('content'):
                context += f"Content: {item['content']}\n"
            if item.get('published_date'):
                context += f"Published: {item['published_date']}\n"
            context += f"Source: {item['source_type']}\n"
            context += f"URL: {item['url']}\n\n"

        # Generate summary using Anthropic API
        prompt = f"""You are a competitive intelligence analyst. Review the following updates from {competitor_name} and provide a concise summary.

{context}

Instructions:
- Provide 2-3 bullet points highlighting the most notable developments
- Focus on product changes, feature launches, market positioning, partnerships, or strategic moves
- Skip mundane updates like minor bug fixes unless they reveal something significant
- If there's truly nothing notable, respond with just "No significant updates"
- Keep each bullet point to 1-2 sentences maximum
- Use an analyst-like, professional tone

Format your response as bullet points starting with "- "
"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            summary = message.content[0].text.strip()

            # If nothing notable, return empty string
            if "no significant updates" in summary.lower():
                return ""

            return summary

        except Exception as e:
            print(f"Error generating summary for {competitor_name}: {e}")
            return ""

    def generate_patterns_analysis(self, all_summaries: Dict[str, str]) -> str:
        """
        Generate a patterns and implications section based on all competitor summaries
        """
        if not all_summaries:
            return "No patterns identified this period."

        # Build context
        context = "Competitive Intelligence Summaries:\n\n"
        for competitor, summary in all_summaries.items():
            if summary:
                context += f"{competitor}:\n{summary}\n\n"

        prompt = f"""You are a competitive intelligence analyst. Review these summaries of competitor activities and identify key patterns, trends, and strategic implications.

{context}

Instructions:
- Identify 2-4 key patterns or trends across competitors
- Highlight any strategic implications for our business
- Note any competitive threats or opportunities
- Keep it concise and actionable
- Use an analyst-like, professional tone

Format your response as a brief paragraph or bullet points.
"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=600,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return message.content[0].text.strip()

        except Exception as e:
            print(f"Error generating patterns analysis: {e}")
            return "Error generating patterns analysis."

    def generate_digest(self, items_by_competitor: Dict[str, List[Dict]]) -> str:
        """
        Generate a complete competitive intelligence digest
        """
        digest = f"# Competitive Intelligence Digest\n"
        digest += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        digest += f"Period: Last {config.DAYS_TO_SUMMARIZE} days\n\n"
        digest += "---\n\n"

        # Generate summaries for each competitor
        summaries = {}
        for competitor, items in items_by_competitor.items():
            print(f"Summarizing {competitor}... ({len(items)} items)")
            summary = self.summarize_competitor(competitor, items)
            if summary:
                summaries[competitor] = summary

        # Add competitor summaries to digest
        if summaries:
            for competitor, summary in summaries.items():
                digest += f"## {competitor}\n\n"
                digest += f"{summary}\n\n"
        else:
            digest += "## No Notable Updates\n\n"
            digest += "No significant competitive activity detected in the past 7 days.\n\n"

        # Generate patterns and implications
        digest += "---\n\n"
        digest += "## Patterns and Implications\n\n"

        patterns = self.generate_patterns_analysis(summaries)
        digest += f"{patterns}\n\n"

        return digest
