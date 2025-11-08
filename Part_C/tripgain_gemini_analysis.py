import os
import re
import sys
import time
import argparse
from typing import Tuple

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

# Optional .env support: if present, load it
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# ---- Gemini SDK ----
import google.generativeai as genai


ALLOWED_SOURCES = {
    "wikipedia": "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "bbc": "https://www.bbc.com/news/technology",
    "cnn": "https://edition.cnn.com/business",
}

HEADERS = {
    # A realistic UA helps some sites return the full HTML
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


import random

def fetch_html(url: str) -> str:
    """
    Robust request function with retry logic and Wikipedia-safe headers.
    """
    session = requests.Session()

    # Multiple fallback user agents (rotate to avoid blocking)
    UA_LIST = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/118.0"
    ]

    headers = {
        "User-Agent": random.choice(UA_LIST),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Referer": "https://www.google.com/"
    }

    # Wikipedia requires specific cookie to bypass mobile prompts
    cookies = {
        "GeoIP": "IN:TN:Chennai:13.08:80.27:v4",
        "WMF-Last-Access": "10-Jan-2025",
        "WMF-Last-Access-Global": "10-Jan-2025"
    }

    for attempt in range(3):
        try:
            resp = session.get(
                url,
                headers=headers,
                cookies=cookies,
                timeout=20,
                allow_redirects=True,
            )

            # If blocked with 403/429, retry with another UA
            if resp.status_code in [403, 429]:
                time.sleep(1)
                continue

            resp.raise_for_status()
            return resp.text

        except Exception as e:
            print(f"[WARN] Fetch attempt {attempt+1} failed: {e}")
            time.sleep(1)

    raise RuntimeError("Failed to fetch HTML after 3 attempts.")



def strip_unwanted(soup: BeautifulSoup) -> None:
    """
    Remove scripts, styles, navs, asides, footers, forms, noscript, svg, and comments.
    Keep only meaningful textual content.
    """
    for tag_name in [
        "script",
        "style",
        "nav",
        "footer",
        "form",
        "noscript",
        "svg",
        "iframe",
        "header",
    ]:
        for t in soup.find_all(tag_name):
            t.decompose()

    # Remove elements by common utility classes that are typically non-content
    for cls in [
        "cookie-banner",
        "cookie",
        "banner",
        "advert",
        "ad",
        "promo",
        "newsletter",
        "subscribe",
        "paywall",
        "breadcrumb",
        "share",
        "social",
        "byline",
        "author-card",
        "related",
        "recirc",
    ]:
        for t in soup.select(f".{cls}"):
            t.decompose()

    # Remove comments
    for element in soup(text=lambda text: isinstance(text, NavigableString) and isinstance(text, type(soup.comment))):
        element.extract()


def text_from_container(soup: BeautifulSoup) -> str:
    """
    Extracts text from the main content container, if known patterns are present.
    Fallback: use the whole <body> text.
    """
    # Wikipedia main content
    main = soup.select_one("#mw-content-text") or \
           soup.select_one("main") or \
           soup.select_one("article") or \
           soup.body

    if not main:
        return ""

    # Remove excessive whitespace and empty lines
    text = main.get_text(separator="\n", strip=True)
    text = re.sub(r"\n{2,}", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def clean_page(url: str) -> Tuple[str, str]:
    """
    Returns (title, cleaned_text)
    """
    html = fetch_html(url)
    soup = BeautifulSoup(html, "lxml")  # fast + lenient
    strip_unwanted(soup)
    title = (soup.title.string.strip() if soup.title and soup.title.string else url)
    cleaned = text_from_container(soup)
    return title, cleaned


def build_prompt(page_title: str, page_url: str) -> str:
    """
    Clear, creative prompt that specifies tone, structure, and focus.
    Also enforces the exact output format required by the assignment.
    """
    return f"""
You are an expert technology analyst with a concise, neutral, and insight-driven tone.

TASK:
Analyze the following webpage content and produce:
1) A summary of the most important points in EXACTLY 3–5 bullet points.
2) ONE single-line "Insight" that interprets the overall theme or trend —
   it should not repeat the bullets; it should synthesize them.

CONTEXT FOCUS:
Prioritize technology and business impact (e.g., product launches, market shifts, regulation, risks/opportunities).
If the content is broad (e.g., Wikipedia), extract fundamentals and current relevance.

OUTPUT FORMAT (must be EXACT):
Summary:
• <point 1>
• <point 2>
• <point 3>
• <point 4>
• <point 5>
Insight:
<single-line insight>

Do not add any extra headings or commentary beyond the structure above.

WEBPAGE METADATA:
- Title: {page_title}
- URL: {page_url}

CONTENT TO ANALYZE (verbatim cleaned text) BELOW:
""".strip()


def ensure_exact_format(model_text: str) -> str:
    """
    Best-effort normalization to ensure required headings and bullets exist exactly once.
    If the model already followed instructions, we pass through.
    """
    text = model_text.strip()

    # Guarantee headings appear once and correctly
    if not text.startswith("Summary:"):
        # Try to find where summary starts
        idx = text.find("Summary:")
        if idx != -1:
            text = text[idx:]
        else:
            text = "Summary:\n" + text

    if "Insight:" not in text:
        text = text + "\nInsight:\n"

    # Normalize bullets to "• " at line start
    lines = []
    for line in text.splitlines():
        l = line.strip()
        # Convert common bullet markers to the required one
        if re.match(r"^(\-|\*|\u2022)\s+", l):
            l = "• " + re.sub(r"^(\-|\*|\u2022)\s+", "", l)
        lines.append(l)

    text = "\n".join(lines)

    # Keep at most 5 bullets (if more) to satisfy 3–5 requirement
    parts = text.split("Insight:")
    summary_block = parts[0].strip()
    insight_block = parts[1] if len(parts) > 1 else ""

    # Extract bullets after "Summary:"
    sb_lines = summary_block.splitlines()
    out_summary = ["Summary:"]
    bullets = [ln for ln in sb_lines[1:] if ln.startswith("• ") and len(ln) > 2]

    if len(bullets) < 3:
        # If model gave too few, keep whatever is there
        pass
    elif len(bullets) > 5:
        bullets = bullets[:5]

    out_summary.extend(bullets)

    insight_text = insight_block.strip()
    if not insight_text:
        insight_text = "<insight missing>"

    final = "\n".join(out_summary) + "\nInsight:\n" + insight_text.splitlines()[0]
    return final.strip()


def call_gemini(clean_text: str, page_title: str, page_url: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set. Set environment variable or put it in a .env file.")

    genai.configure(api_key=api_key)

    # Model: Gemini 2.5 Flash
    model = genai.GenerativeModel("gemini-2.5-flash")

    # Very long pages: keep the largest chunk that’s typically safe for flash.
    # (You can raise this if your quota/model supports larger context.)
    max_chars = 180_000
    text = clean_text[:max_chars]

    prompt = build_prompt(page_title, page_url)

    # Send prompt + content as separate parts for clarity
    for attempt in range(2):
        try:
            resp = model.generate_content([prompt, text])
            out = resp.text or ""
            if out.strip():
                return ensure_exact_format(out)
        except Exception as e:
            if attempt == 0:
                time.sleep(1.2)  # quick retry
            else:
                raise

    return "Summary:\n• <no output>\nInsight:\n<no output>"


def save_output(formatted: str, path: str = "summary_output.txt") -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(formatted)


def main():
    parser = argparse.ArgumentParser(description="Gemini 2.5 Flash – Webpage Summarizer with Insight")
    parser.add_argument(
        "--source",
        choices=list(ALLOWED_SOURCES.keys()),
        required=True,
        help="Pick which site to summarize: wikipedia | bbc | cnn",
    )
    args = parser.parse_args()

    url = ALLOWED_SOURCES[args.source]
    print(f"[INFO] Fetching: {url}")

    title, cleaned = clean_page(url)
    if not cleaned:
        print("[ERROR] Could not extract meaningful text from the page.", file=sys.stderr)
        sys.exit(1)

    print("[INFO] Calling Gemini 2.5 Flash...")
    formatted = call_gemini(cleaned, title, url)

    # ---- Console output (exact structure) ----
    print(formatted)

    # ---- Save to file ----
    save_output(formatted, "summary_output.txt")
    print("\n[INFO] Saved to summary_output.txt")


if __name__ == "__main__":
    main()
