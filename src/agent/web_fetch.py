import httpx
import re
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    """Extracts visible text and metadata from HTML."""

    _skip = {"script", "style", "noscript"}
    _meta_names = {"description", "og:description", "og:title", "twitter:description", "twitter:title"}

    def __init__(self):
        super().__init__()
        self._pieces: list[str] = []
        self._meta: dict[str, str] = {}
        self._title = ""
        self._in_skip = 0
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in self._skip:
            self._in_skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            attr_dict = dict(attrs)
            name = (attr_dict.get("name") or attr_dict.get("property") or "").lower()
            content = attr_dict.get("content", "")
            if name in self._meta_names and content:
                self._meta[name] = content

    def handle_endtag(self, tag):
        if tag in self._skip:
            self._in_skip = max(0, self._in_skip - 1)
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self._title = data.strip()
        elif self._in_skip == 0:
            text = data.strip()
            if text:
                self._pieces.append(text)

    def get_text(self) -> str:
        parts = []
        if self._title:
            parts.append(f"Title: {self._title}")
        for key in ["description", "og:description", "og:title", "twitter:title", "twitter:description"]:
            if key in self._meta:
                parts.append(f"{key}: {self._meta[key]}")
        body = "\n".join(self._pieces)
        if body:
            parts.append(body)
        return "\n".join(parts)


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    return parser.get_text()


def fetch_webpage(url: str, max_chars: int = 8000) -> str:
    """Fetch a URL and return its visible text content."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    headers = {"User-Agent": "Mozilla/5.0 (compatible; AzureAIAgent/1.0)"}

    try:
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
    except httpx.HTTPError as e:
        return f"Error fetching {url}: {e}"

    content_type = resp.headers.get("content-type", "")
    if "html" in content_type:
        text = html_to_text(resp.text)
    else:
        text = resp.text

    # If direct fetch yielded little content (SPA), try Jina Reader for JS rendering
    if len(text.strip()) < 100:
        try:
            with httpx.Client(timeout=15, follow_redirects=True) as client:
                jina_resp = client.get(
                    f"https://r.jina.ai/{url}",
                    headers={"Accept": "text/plain"},
                )
                if jina_resp.status_code == 200 and len(jina_resp.text.strip()) > len(text.strip()):
                    text = jina_resp.text
        except httpx.HTTPError:
            pass  # fall back to whatever we already have

    if not text.strip():
        return f"The page at {url} returned HTML but no extractable text content (likely a JavaScript-rendered SPA)."

    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[...truncated]"
    return text
