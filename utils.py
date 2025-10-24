"""
Utility functions for the GPT AI Chat Sidebar add-on.
"""

import re
from html.parser import HTMLParser


class HTMLTextExtractor(HTMLParser):
    """Extract plain text from HTML content."""

    def __init__(self):
        super().__init__()
        self.text_parts = []

    def handle_data(self, data):
        self.text_parts.append(data)

    def get_text(self):
        return ' '.join(self.text_parts).strip()


def strip_html(html_content: str) -> str:
    """
    Remove HTML tags and return plain text.

    Args:
        html_content: HTML string to process

    Returns:
        Plain text with HTML tags removed
    """
    if not html_content:
        return ""

    parser = HTMLTextExtractor()
    try:
        parser.feed(html_content)
        return parser.get_text()
    except Exception:
        # Fallback to regex if parser fails
        return re.sub(r'<[^>]+>', '', html_content)


def truncate_text(text: str, max_length: int = 2000) -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length in characters

    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def sanitize_for_display(text: str) -> str:
    """
    Sanitize text for safe HTML display in QTextBrowser.

    Args:
        text: Text to sanitize

    Returns:
        HTML-escaped text
    """
    return (text
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#x27;')
            .replace('\n', '<br>'))
