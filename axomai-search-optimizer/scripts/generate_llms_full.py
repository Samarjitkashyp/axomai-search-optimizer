#!/usr/bin/env python3
"""Generate llms.txt and llms-full.txt from a local docs/content directory.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


SUPPORTED_EXTS = {".md", ".mdx", ".txt"}


def extract_title_and_summary(text: str, fallback: str) -> tuple[str, str]:
    """Extract first H1/heading and first non-empty body paragraph."""
    title = fallback
    summary = ""
    lines = text.splitlines()

    # Strip YAML frontmatter if present
    start_idx = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start_idx = i + 1
                break

    for line in lines[start_idx:]:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# ") and title == fallback:
            title = stripped[2:].strip()
            continue
        if not stripped.startswith(("#", "```", "|", ">", "-", "*")) and not summary:
            summary = re.sub(r"\s+", " ", stripped)[:160]
            break

    return title, summary


def build_llms_files(
    source_dir: Path,
    out_dir: Path,
    site_name: str,
    base_url: str,
    description: str,
) -> tuple[Path, Path, int]:
    """Scan Markdown/text files and write llms.txt + llms-full.txt."""
    base_url = base_url.rstrip("/")
    files = sorted(
        p for p in source_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    )

    index_lines = [
        f"# {site_name}",
        "",
        f"> {description}",
        "",
        "## Pages & Documentation",
    ]
    full_sections = [
        f"# {site_name} — Full Documentation Context",
        "",
        f"> {description}",
        "",
    ]

    for file_path in files:
        rel = file_path.relative_to(source_dir).as_posix()
        content = file_path.read_text(encoding="utf-8", errors="replace").strip()
        title, summary = extract_title_and_summary(content, fallback=rel)
        slug = re.sub(r"\.(md|mdx|txt)$", "", rel, flags=re.IGNORECASE)
        page_url = f"{base_url}/{slug}" if base_url else rel

        desc_part = f": {summary}" if summary else ""
        index_lines.append(f"- [{title}]({page_url}){desc_part}")

        full_sections.append(f"---\n\n<!-- Source: {page_url} -->\n\n{content}\n")

    out_dir.mkdir(parents=True, exist_ok=True)
    llms_txt = out_dir / "llms.txt"
    llms_full_txt = out_dir / "llms-full.txt"

    llms_txt.write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    llms_full_txt.write_text("\n".join(full_sections) + "\n", encoding="utf-8")
    return llms_txt, llms_full_txt, len(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate llms.txt and llms-full.txt.")
    parser.add_argument("source_dir", help="Directory containing .md/.mdx/.txt files")
    parser.add_argument("--out-dir", default=".", help="Output directory (default: current dir)")
    parser.add_argument("--name", default="Project Documentation", help="Site or brand name")
    parser.add_argument("--base-url", default="", help="Base URL, e.g. https://example.com")
    parser.add_argument(
        "--description",
        default="Official documentation and structured reference pages.",
        help="One-sentence entity summary",
    )
    args = parser.parse_args()

    src = Path(args.source_dir)
    if not src.exists() or not src.is_dir():
        print(f"Error: source directory not found: {src}", file=sys.stderr)
        return 1

    llms_path, full_path, count = build_llms_files(
        source_dir=src,
        out_dir=Path(args.out_dir),
        site_name=args.name,
        base_url=args.base_url,
        description=args.description,
    )
    print(f"Generated {llms_path} and {full_path} from {count} files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
