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

Task 2: Script Generator (Claude Sonnet)
-----------------------------------------
Calls the Claude API to generate a 4-scene narration script as JSON.

Usage (later tasks will add more):
    python video_pipeline.py --slug <article-slug>

Environment variables:
    POSTS_DIR           — path to Hugo posts directory (default: hugo-site/content/posts)
    SITE_URL            — base site URL (default: https://gridthegrey.com)
    ANTHROPIC_API_KEY   — Anthropic API key
    VIDEO_CLAUDE_MODEL  — Claude model to use (default: claude-sonnet-4-6)
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

SITE_URL           = os.getenv("SITE_URL", "https://gridthegrey.com")
POSTS_DIR          = Path(os.getenv("POSTS_DIR", str(Path(__file__).parent / "hugo-site" / "content" / "posts")))
VIDEO_CLAUDE_MODEL = os.getenv("VIDEO_CLAUDE_MODEL", "claude-sonnet-4-6")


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
# Script Generator
# ─────────────────────────────────────────────────────────────────────────────

def build_video_system_prompt() -> str:
    """Return the system prompt for the Claude Sonnet script generator.

    Instructs Claude to act as a cybersecurity video scriptwriter for Grid the
    Grey, produce a strictly-formatted JSON response with 4 scenes, keep total
    narration under 150 words, include the article URL in social copy, etc.

    Returns:
        A string containing the full system prompt.
    """
    return (
        "You are a cybersecurity video scriptwriter for Grid the Grey, a channel "
        "that distills complex cybersecurity news into sharp, 60-second shorts.\n\n"
        "Your task: given article metadata, produce a 4-scene narration script "
        "as a single valid JSON object — no prose, no markdown, no explanation.\n\n"
        "Output schema (strict):\n"
        "{\n"
        '  "scenes": [\n'
        "    {\n"
        '      "scene": "<scene name>",\n'
        '      "narration": "<spoken narration for this scene>",\n'
        '      "on_screen_text": "<punchy text shown on screen, max 3 lines>",\n'
        '      "visual_keywords": ["<keyword>", ...]\n'
        "    }\n"
        "  ],\n"
        '  "youtube_title": "<under 70 chars, power words, no clickbait>",\n'
        '  "youtube_description": "<2-3 sentences + article URL>",\n'
        '  "youtube_tags": ["<tag>", ...],\n'
        '  "linkedin_post": "<engaging post with article URL and hashtags>"\n'
        "}\n\n"
        "Rules:\n"
        "- Exactly 4 scenes: Hook, What Happened, Why It Matters, What To Do.\n"
        "- Hook: open with a compelling question or bold claim — the first 3 seconds matter.\n"
        "- Total narration across all scenes: under 150 words (~60 seconds at TTS pace).\n"
        "- on_screen_text: punchy and scannable, maximum 3 lines per scene.\n"
        "- youtube_title: under 70 characters, include power words, avoid misleading claims.\n"
        "- Include the article_url in both youtube_description and linkedin_post.\n"
        "- Output ONLY the JSON object. Do not wrap it in markdown fences."
    )


def generate_script(article: dict, client, model: str) -> dict:
    """Call Claude to generate a 4-scene narration script for a short-form video.

    Builds a user message from the article metadata, calls the Claude API using
    the same pattern as pipeline.py, strips any markdown fences from the response,
    parses the JSON, and retries once on json.JSONDecodeError.

    Args:
        article: Dict returned by load_article() with keys: title, summary,
                 tldr_what, tldr_who_at_risk, tldr_actions, threat_level,
                 categories, tags, mitre_techniques, owasp_categories,
                 source, source_url, article_url, slug, date.
        client:  An anthropic.Anthropic client instance.
        model:   Claude model identifier string.

    Returns:
        Dict with keys:
            scenes (list of 4 dicts: scene, narration, on_screen_text, visual_keywords),
            youtube_title (str), youtube_description (str),
            youtube_tags (list[str]), linkedin_post (str).

    Raises:
        ValueError: If the API returns malformed JSON on both the initial
                    attempt and the single retry.
    """
    system_prompt = build_video_system_prompt()

    tldr_actions_str = "\n".join(f"  - {a}" for a in article.get("tldr_actions", []))
    mitre_str = ", ".join(article.get("mitre_techniques", [])) or "N/A"
    owasp_str = ", ".join(article.get("owasp_categories", [])) or "N/A"
    tags_str = ", ".join(article.get("tags", [])) or "N/A"

    user_msg = (
        f"Title: {article.get('title', '')}\n"
        f"Date: {article.get('date', '')}\n"
        f"Threat Level: {article.get('threat_level', '')}\n"
        f"Source: {article.get('source', '')} — {article.get('source_url', '')}\n"
        f"Article URL: {article.get('article_url', '')}\n\n"
        f"Summary: {article.get('summary', '')}\n\n"
        f"TL;DR — What: {article.get('tldr_what', '')}\n"
        f"TL;DR — Who's at risk: {article.get('tldr_who_at_risk', '')}\n"
        f"TL;DR — Actions:\n{tldr_actions_str}\n\n"
        f"MITRE ATT&CK techniques: {mitre_str}\n"
        f"OWASP categories: {owasp_str}\n"
        f"Tags: {tags_str}\n\n"
        "Generate the 4-scene video script JSON now."
    )

    def _call_and_parse() -> dict:
        response = client.messages.create(
            model=model,
            max_tokens=2048,
            system=system_prompt,
            messages=[{"role": "user", "content": user_msg}],
        )
        raw = response.content[0].text.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        return json.loads(raw)

    try:
        return _call_and_parse()
    except json.JSONDecodeError:
        pass  # retry once

    try:
        return _call_and_parse()
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"generate_script: Claude returned malformed JSON on both attempts. "
            f"JSONDecodeError: {exc}"
        ) from exc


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
