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
import subprocess
import sys
from pathlib import Path

try:
    from google.cloud import texttospeech
except ImportError:  # pragma: no cover — only absent in dev without GCP SDK
    texttospeech = None  # type: ignore[assignment]

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

SITE_URL           = os.getenv("SITE_URL", "https://gridthegrey.com")
POSTS_DIR          = Path(os.getenv("POSTS_DIR", str(Path(__file__).parent / "hugo-site" / "content" / "posts")))
VIDEO_CLAUDE_MODEL = os.getenv("VIDEO_CLAUDE_MODEL", "claude-sonnet-4-6")
TTS_VOICE          = os.getenv("TTS_VOICE", "en-US-Neural2-D")
TTS_SPEAKING_RATE  = float(os.getenv("TTS_SPEAKING_RATE", "1.0"))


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
# Audio Pipeline (Task 3): TTS + Duration + Captions
# ─────────────────────────────────────────────────────────────────────────────

def clamp_scene_duration(duration: float, min_sec: float = 3.0, max_sec: float = 25.0) -> float:
    """Clamp a scene duration to [min_sec, max_sec].

    Audio is the master clock; extreme durations (too short from silence, too
    long from a runaway TTS) are clamped so downstream frame / video stages
    always receive a sane value.

    Args:
        duration: Raw scene duration in seconds.
        min_sec:  Minimum allowed duration (default 3.0).
        max_sec:  Maximum allowed duration (default 25.0).

    Returns:
        Clamped duration in seconds.
    """
    return max(min_sec, min(max_sec, duration))


def measure_audio_duration(audio_path: Path) -> float:
    """Return the duration of an audio file in seconds using ffprobe.

    Args:
        audio_path: Path to the audio file (MP3, WAV, etc.).

    Returns:
        Duration in seconds as a float.

    Raises:
        subprocess.CalledProcessError: If ffprobe exits with a non-zero status.
        KeyError / ValueError: If the ffprobe output is malformed.
    """
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def generate_scene_audio(
    scenes: list[dict],
    output_dir: Path,
    voice: str = TTS_VOICE,
    speaking_rate: float = TTS_SPEAKING_RATE,
) -> list[dict]:
    """Generate an MP3 file for each scene using Google Cloud TTS, then measure
    its duration via ffprobe.

    For each scene a file named ``scene_{i}.mp3`` is written to *output_dir*.
    The scene dict is updated (a copy is not made — the original dict gains the
    new keys) with:
      - ``audio_path`` (Path): absolute path to the MP3 file.
      - ``audio_duration_sec`` (float): clamped duration in seconds.

    Args:
        scenes:        List of scene dicts, each with at least a ``narration``
                       key (str).
        output_dir:    Directory in which to write the MP3 files.  Must exist.
        voice:         Google Cloud TTS voice name (e.g. "en-US-Neural2-D").
        speaking_rate: TTS speaking rate multiplier (1.0 = normal).

    Returns:
        The same list with ``audio_path`` and ``audio_duration_sec`` added to
        each dict.
    """
    if texttospeech is None:
        raise ImportError(
            "google-cloud-texttospeech is required. "
            "Install with: pip install google-cloud-texttospeech"
        )
    tts_client = texttospeech.TextToSpeechClient()

    for i, scene in enumerate(scenes):
        narration_text = scene.get("narration", "")
        synthesis_input = texttospeech.SynthesisInput(text=narration_text)
        voice_params = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name=voice,
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speaking_rate,
        )
        response = tts_client.synthesize_speech(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config,
        )

        audio_path = output_dir / f"scene_{i}.mp3"
        audio_path.write_bytes(response.audio_content)

        raw_duration = measure_audio_duration(audio_path)
        scene["audio_path"] = audio_path
        scene["audio_duration_sec"] = clamp_scene_duration(raw_duration)

    return scenes


def _seconds_to_srt_timestamp(total_seconds: float) -> str:
    """Convert a float seconds value to SRT timestamp format HH:MM:SS,mmm."""
    total_ms = round(total_seconds * 1000)
    ms = total_ms % 1000
    total_s = total_ms // 1000
    secs = total_s % 60
    total_m = total_s // 60
    mins = total_m % 60
    hours = total_m // 60
    return f"{hours:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def generate_srt_captions(scenes: list[dict]) -> str:
    """Generate an SRT-formatted caption string from a list of scenes.

    Each scene with a non-empty ``narration`` produces one SRT entry.  Scenes
    with empty narration are skipped.  Timestamps are cumulative, derived from
    the ``audio_duration_sec`` field of each scene (clamped durations).

    Args:
        scenes: List of scene dicts.  Each must have:
                  - ``narration`` (str): spoken text for the caption.
                  - ``audio_duration_sec`` (float): scene duration in seconds.

    Returns:
        SRT formatted string ready to be written to a ``.srt`` file.
    """
    lines: list[str] = []
    seq = 1
    offset = 0.0

    for scene in scenes:
        narration = scene.get("narration", "").strip()
        duration = scene.get("audio_duration_sec", 0.0)

        if not narration:
            # Advance clock but skip the caption entry
            offset += duration
            continue

        start_ts = _seconds_to_srt_timestamp(offset)
        end_ts = _seconds_to_srt_timestamp(offset + duration)

        lines.append(str(seq))
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(narration)
        lines.append("")  # blank line between entries

        seq += 1
        offset += duration

    return "\n".join(lines)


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
