#!/usr/bin/env python3
"""
Grid the Grey — Shorts Video Pipeline
======================================
Generates short-form video content (script → audio → frames → video)
from Hugo blog articles.

Task 1: Article Loader + Frontmatter Parser
-------------------------------------------
Loads Hugo markdown files and parses their YAML frontmatter into structured
dicts consumed by later pipeline stages.

Usage (later tasks will add more):
    python video_pipeline.py --slug <article-slug>

Environment variables:
    POSTS_DIR   — path to Hugo posts directory (default: hugo-site/content/posts)
    SITE_URL    — base site URL (default: https://gridthegrey.com)
"""

import argparse
import os
import re
import sys
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

SITE_URL  = os.getenv("SITE_URL", "https://gridthegrey.com")
POSTS_DIR = Path(os.getenv("POSTS_DIR", str(Path(__file__).parent / "hugo-site" / "content" / "posts")))


# ─────────────────────────────────────────────────────────────────────────────
# Article Loader
# ─────────────────────────────────────────────────────────────────────────────

def find_article_by_slug(slug: str, posts_dir: Path) -> Path | None:
    """Return the Path for the Hugo post whose filename ends with -{slug}.md.

    Args:
        slug:      The article slug, e.g. "ai-agents-leak-credentials".
        posts_dir: Directory containing Hugo markdown posts.

    Returns:
        Matching Path, or None if no file matches.
    """
    matches = list(posts_dir.glob(f"*-{slug}.md"))
    return matches[0] if matches else None


def load_article(slug: str, posts_dir: Path) -> dict:
    """Load a Hugo article and return its frontmatter as a structured dict.

    Parses the YAML frontmatter between the first pair of ``---`` delimiters
    using regex helpers that follow the same pattern as ``newsletter_digest.py``.

    Args:
        slug:      The article slug, e.g. "ai-agents-leak-credentials".
        posts_dir: Directory containing Hugo markdown posts.

    Returns:
        Dict with keys:
            title, summary, tldr_what, tldr_who_at_risk, tldr_actions,
            threat_level, categories, tags, mitre_techniques, owasp_categories,
            source, source_url, article_url, slug, date.

        Scalar fields missing from frontmatter default to "".
        List fields missing from frontmatter default to [].

    Raises:
        FileNotFoundError: If no article matching slug exists in posts_dir.
    """
    path = find_article_by_slug(slug, posts_dir)
    if path is None:
        raise FileNotFoundError(f"No article found for slug: {slug!r} in {posts_dir}")

    text = path.read_text(encoding="utf-8")

    # Extract the raw frontmatter block
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    raw = m.group(1) if m else ""

    def _get(key: str) -> str:
        """Extract a scalar string value from the raw frontmatter."""
        p = re.search(rf"^{key}:\s*(.+)$", raw, re.MULTILINE)
        return p.group(1).strip().strip('"').strip("'") if p else ""

    def _get_list(key: str) -> list[str]:
        """Extract a YAML list value from the raw frontmatter.

        Handles both inline format:  key: ["a", "b"]
        and block format:            key:
                                       - a
                                       - b
        """
        # Inline list: key: ["item1", "item2"]
        inline = re.search(rf"^{key}:\s*\[(.+?)\]", raw, re.MULTILINE)
        if inline:
            return [
                x.strip().strip('"').strip("'")
                for x in inline.group(1).split(",")
                if x.strip().strip('"').strip("'")
            ]
        # Block list:
        # key:
        #   - item1
        #   - item2
        block = re.findall(rf"^{key}:\s*\n((?:\s+-\s+.+\n?)+)", raw, re.MULTILINE)
        if block:
            return [
                re.sub(r'^\s+-\s+"?(.+?)"?\s*$', r'\1', line)
                for line in block[0].splitlines()
                if line.strip()
            ]
        return []

    # Slug: prefer frontmatter value, fall back to the caller-supplied slug
    frontmatter_slug = _get("slug") or slug

    return {
        "title":             _get("title"),
        "summary":           _get("summary"),
        "tldr_what":         _get("tldr_what"),
        "tldr_who_at_risk":  _get("tldr_who_at_risk"),
        "tldr_actions":      _get_list("tldr_actions"),
        "threat_level":      _get("threat_level"),
        "categories":        _get_list("categories"),
        "tags":              _get_list("tags"),
        "mitre_techniques":  _get_list("mitre_techniques"),
        "owasp_categories":  _get_list("owasp_categories"),
        "source":            _get("source"),
        "source_url":        _get("source_url"),
        "article_url":       f"{SITE_URL}/posts/{frontmatter_slug}/",
        "slug":              frontmatter_slug,
        "date":              _get("date"),
    }


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Grid the Grey — Shorts Video Pipeline"
    )
    parser.add_argument(
        "--slug",
        required=True,
        help="Article slug to process (e.g. 'ai-agents-leak-credentials')",
    )
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=POSTS_DIR,
        help=f"Path to Hugo posts directory (default: {POSTS_DIR})",
    )
    args = parser.parse_args()

    article = load_article(args.slug, args.posts_dir)
    print(f"[video_pipeline] Loaded: {article['title']!r}", file=sys.stderr)
    print(f"[video_pipeline] Threat level: {article['threat_level']}", file=sys.stderr)
    print(f"[video_pipeline] Article URL: {article['article_url']}", file=sys.stderr)
    print(f"[video_pipeline] TL;DR: {article['tldr_what']}", file=sys.stderr)


if __name__ == "__main__":
    main()
