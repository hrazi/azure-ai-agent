import httpx
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    """Extracts visible text from HTML, skipping scripts/styles."""

    _skip = {"script", "style", "noscript", "head"}

    def __init__(self):
        super().__init__()
        self._pieces: list[str] = []
        self._in_skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self._skip:
            self._in_skip += 1

    def handle_endtag(self, tag):
        if tag in self._skip:
            self._in_skip = max(0, self._in_skip - 1)

    def handle_data(self, data):
        if self._in_skip == 0:
            text = data.strip()
            if text:
                self._pieces.append(text)

    def get_text(self) -> str:
        return "\n".join(self._pieces)


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    return parser.get_text()


def fetch_webpage(url: str, max_chars: int = 8000) -> str:
    """Fetch a URL and return its visible text content."""
    try:
        with httpx.Client(timeout=10, follow_redirects=True) as client:
            resp = client.get(url, headers={"User-Agent": "AzureAIAgent/1.0"})
            resp.raise_for_status()
    except httpx.HTTPError as e:
        return f"Error fetching {url}: {e}"

    content_type = resp.headers.get("content-type", "")
    if "html" in content_type:
        text = html_to_text(resp.text)
    else:
        text = resp.text

    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[...truncated]"
    return text
