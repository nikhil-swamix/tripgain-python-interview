"""CLI utility for summarizing technology news via Gemini 2.5 Flash.

Fetches, cleans, and analyzes a supported news URL, then formats the
summary and insight per the Applied Intelligence Task specification.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import sys
import textwrap
import ssl
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import google.generativeai as genai
import certifi
from dotenv import load_dotenv

SUPPORTED_URLS = {
    "wikipedia": "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "bbc": "https://www.bbc.com/news/technology",
    "cnn": "https://edition.cnn.com/business",
}
DEFAULT_URL_KEY = "bbc"
MAX_CONTENT_CHARS = 16000
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/119.0.0.0 Safari/537.36"
)
OUTPUT_FILE = "summary_output.txt"
MODEL_NAME = "gemini-2.5-flash"
SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())


class StructuredTextCleaner(HTMLParser):
    """Lightweight HTML cleaner that removes scripts, nav, and boilerplate."""

    _SKIP_TAGS = {"script", "style", "nav", "footer", "header", "noscript", "form"}
    _BLOCK_TAGS = {"p", "div", "article", "section", "br", "li", "h1", "h2", "h3", "h4"}

    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: Iterable[tuple[str, str]]) -> None:
        if tag in self._SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth == 0 and tag in self._BLOCK_TAGS:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
            return
        if self._skip_depth == 0 and tag in self._BLOCK_TAGS:
            self._chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if data.strip():
            self._chunks.append(data)

    def clean(self, html: str) -> str:
        self.feed(html)
        self.close()
        raw_text = "".join(self._chunks)
        normalized = re.sub(r"[\t\r]+", " ", raw_text)
        normalized = re.sub(r" *\n+ *", "\n", normalized)
        normalized = re.sub(r" {2,}", " ", normalized)
        normalized = re.sub(r"\n{3,}", "\n\n", normalized)
        return normalized.strip()


def fetch_webpage(url: str) -> str:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=30, context=SSL_CONTEXT) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="ignore")


def clean_webpage(html: str) -> str:
    cleaner = StructuredTextCleaner()
    return cleaner.clean(html)


def trim_content(text: str, limit: int = MAX_CONTENT_CHARS) -> str:
    if len(text) <= limit:
        return text
    truncated = text[:limit]
    cutoff = truncated.rfind(". ")
    if cutoff > limit * 0.6:
        truncated = truncated[: cutoff + 1]
    return truncated.strip() + "\n\n[Content truncated for analysis.]"


def build_prompt(cleaned_text: str, url: str) -> str:
    instructions = textwrap.dedent(
        f"""
        You are an investigative technology analyst with a mandate to extract
        strategic intelligence for product leaders monitoring artificial intelligence
        and digital transformation. Study the supplied article content captured
        from {url} and produce a structured briefing.

        Requirements:
        - Focus on technology developments, business impact, and regulatory or
          ethical considerations. Omit general world news.
        - Produce exactly five summary bullet points, each limited to twenty
          words, written in crisp journalistic tone without numbering.
        - Craft one additional single-sentence insight that interprets the
          overarching theme or trajectory beyond the bullet points.
        - Return your answer as compact JSON using the schema:
            {{
              "summary_points": ["point 1", ..., "point 5"],
              "insight": "insight sentence"
            }}
        - Do not include markdown code fences, commentary, or any text outside
          the JSON object.

        CONTENT TO ANALYZE:
        {cleaned_text}
        """
    ).strip()
    return instructions


def configure_gemini(api_key: str) -> None:
    genai.configure(api_key=api_key)


def call_gemini(prompt: str) -> dict[str, object]:
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt, safety_settings=None)
    if not response.candidates:
        raise RuntimeError("No candidates returned by Gemini.")
    primary = response.candidates[0]
    text_parts: list[str] = []
    content = getattr(primary, "content", None)
    if content and getattr(content, "parts", None):
        for part in content.parts:
            if hasattr(part, "text") and part.text:
                text_parts.append(part.text)
    text = "".join(text_parts).strip() or getattr(response, "text", "").strip()
    if not text:
        raise RuntimeError("Gemini response did not include textual content.")
    text = re.sub(r"^```json\s*|```$", "", text, flags=re.MULTILINE)
    text = text.strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini response is not valid JSON.") from exc

    if not isinstance(parsed, dict):
        raise RuntimeError("Gemini response JSON is not an object.")
    if "summary_points" not in parsed or "insight" not in parsed:
        raise RuntimeError("Gemini response missing required keys.")
    points = parsed["summary_points"]
    insight = parsed["insight"]
    if not isinstance(points, list) or len(points) != 5:
        raise RuntimeError("Gemini must return exactly five summary points.")
    if not all(isinstance(p, str) and p.strip() for p in points):
        raise RuntimeError("Each summary point must be a non-empty string.")
    if not isinstance(insight, str) or not insight.strip():
        raise RuntimeError("Insight must be a non-empty string.")
    return {"summary_points": [p.strip() for p in points], "insight": insight.strip()}


def format_output(points: list[str], insight: str) -> str:
    bullet_lines = "\n".join(f"• {point}" for point in points)
    return f"Summary:\n{bullet_lines}\nInsight:\n{insight}"


def save_output(formatted: str, output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(formatted)


@dataclass
class RunConfig:
    url: str
    output_path: str


def parse_args(argv: list[str]) -> RunConfig:
    parser = argparse.ArgumentParser(
        description="Summarize technology news with Gemini 2.5 Flash.",
    )
    parser.add_argument(
        "--source",
        choices=sorted(SUPPORTED_URLS.keys()),
        default=DEFAULT_URL_KEY,
        help="Named source to summarize (default: bbc).",
    )
    parser.add_argument(
        "--url",
        help="Custom URL to summarize (overrides --source; must be HTTPS).",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_FILE,
        help="Path to save the summary output (default: summary_output.txt).",
    )
    args = parser.parse_args(argv)
    if args.url:
        if not args.url.startswith("https://"):
            parser.error("Custom URL must use HTTPS.")
        url = args.url
    else:
        url = SUPPORTED_URLS[args.source]
    return RunConfig(url=url, output_path=args.output)


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    config = parse_args(argv)

    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    try:
        html = fetch_webpage(config.url)
    except (HTTPError, URLError, socket.timeout) as exc:
        print(f"Error fetching {config.url}: {exc}", file=sys.stderr)
        return 1

    cleaned = clean_webpage(html)
    prepared = trim_content(cleaned)
    prompt = build_prompt(prepared, config.url)

    try:
        configure_gemini(api_key)
        model_result = call_gemini(prompt)
    except Exception as exc:  # pragma: no cover - network/API variability
        print(f"Error communicating with Gemini: {exc}", file=sys.stderr)
        return 1

    formatted = format_output(model_result["summary_points"], model_result["insight"])
    print(formatted)

    try:
        save_output(formatted, config.output_path)
    except OSError as exc:
        print(f"Error writing output file {config.output_path}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
