#!/usr/bin/env python3
"""Score Markdown, HTML, or text content for AEO, GEO, AIO, and SXO signals.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys


FLUFF_BY_LANG: dict[str, list[str]] = {
    "en": [
        "in today's fast-paced world",
        "in today's digital landscape",
        "game-changer",
        "game-changing",
        "revolutionary",
        "best-in-class",
        "cutting-edge",
        "leverage the power of",
        "delve into",
        "unlock the full potential",
        "needless to say",
    ],
    "hi": [
        "aaj ke digital yug mein",
        "aaj ke samay mein",
        "sabse behtareen",
        "ekdum game changer",
        "bina kisi sandeh ke",
    ],
    "es": [
        "en el mundo digital actual",
        "revolucionario",
        "de vanguardia",
        "el mejor de su clase",
        "desbloquear todo el potencial",
    ],
    "fr": [
        "dans le monde numérique d'aujourd'hui",
        "révolutionnaire",
        "à la pointe de la technologie",
        "libérer tout le potentiel",
    ],
    "de": [
        "in der heutigen digitalen welt",
        "revolutionär",
        "bahnbrechend",
        "das volle potenzial entfesseln",
    ],
}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.chunks: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in {"script", "style", "noscript"}:
            self._skip += 1
        elif t in {"h1", "h2", "h3", "h4", "p", "li", "tr"}:
            self.chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._skip > 0:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if self._skip == 0 and data.strip():
            self.chunks.append(data.strip() + " ")


def html_to_plain_lines(raw_html: str) -> list[str]:
    extractor = _TextExtractor()
    extractor.feed(raw_html)
    text = "".join(extractor.chunks)
    return [line.strip() for line in text.splitlines() if line.strip()]


def analyze_markdown_or_text(content: str, is_html: bool, lang: str = "en") -> dict[str, object]:
    lines = html_to_plain_lines(content) if is_html else content.splitlines()
    plain_text = "\n".join(lines)

    words = re.findall(r"\b\w+\b", plain_text)
    sentences = [s.strip() for s in re.split(r"[.!?]+", plain_text) if len(s.strip()) > 3]
    avg_sentence_len = round(len(words) / max(len(sentences), 1), 1)

    # Question headings & 40-60 word answer blocks (AEO)
    question_headings = 0
    snippet_ready_answers = 0
    for idx, line in enumerate(lines):
        stripped = line.strip()
        is_md_heading = stripped.startswith("#")
        looks_like_question = stripped.endswith("?") and (is_md_heading or len(stripped.split()) <= 14)
        if looks_like_question:
            question_headings += 1
            for next_line in lines[idx + 1 : idx + 4]:
                candidate = next_line.strip()
                if candidate and not candidate.startswith("#"):
                    wc = len(re.findall(r"\b\w+\b", candidate))
                    if 35 <= wc <= 70:
                        snippet_ready_answers += 1
                    break

    # Lists & Tables (AEO + GEO + SXO)
    list_items = sum(1 for l in lines if re.match(r"^\s*([-*]|\d+\.)\s+", l))
    has_markdown_table = bool(re.search(r"^\|.+\|\s*$", plain_text, re.MULTILINE))
    has_html_table = "<table" in content.lower() if is_html else False

    # Numeric stats / percentages (GEO)
    stats_matches = re.findall(r"\b\d+(?:\.\d+)?%|\b\d{2,}\+?\s+(?:users|teams|ms|seconds|days|x)\b", plain_text, re.IGNORECASE)

    # Fluff detection (AIO)
    lower_text = plain_text.lower()
    fluff_list = FLUFF_BY_LANG.get(lang.lower(), FLUFF_BY_LANG["en"])
    fluff_hits = [phrase for phrase in fluff_list if phrase in lower_text]

    return {
        "lang": lang.lower(),
        "word_count": len(words),
        "sentence_count": len(sentences),
        "avg_sentence_words": avg_sentence_len,
        "aeo": {
            "question_headings": question_headings,
            "snippet_ready_answers_35_70w": snippet_ready_answers,
            "list_items": list_items,
        },
        "geo": {
            "has_comparison_table": has_markdown_table or has_html_table,
            "numeric_stats_found": len(stats_matches),
        },
        "aio": {
            "fluff_phrases_detected": fluff_hits,
        },
        "sxo": {
            "readability_flag": "good" if avg_sentence_len <= 20 else "long_sentences",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score content for AEO, GEO, AIO, and SXO.")
    parser.add_argument("file", help="Path to a .md, .txt, or .html file")
    parser.add_argument("--lang", default="en", choices=["en", "hi", "es", "fr", "de"], help="Content language")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists() or not path.is_file():
        print(json.dumps({"error": f"File not found: {args.file}"}, indent=2))
        return 1

    content = path.read_text(encoding="utf-8", errors="replace")
    is_html = path.suffix.lower() in {".html", ".htm"}
    report = analyze_markdown_or_text(content, is_html=is_html, lang=args.lang)
    report["file"] = str(path)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
