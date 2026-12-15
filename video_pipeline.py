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
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import anthropic as _anthropic
except ImportError:  # pragma: no cover — only absent in dev without Anthropic SDK
    _anthropic = None  # type: ignore[assignment]

try:
    # v1beta1 supports enable_time_pointing for word-level timestamps;
    # the stable v1 API does not.  Both ship in the same pip package.
    from google.cloud import texttospeech_v1beta1 as texttospeech
except ImportError:  # pragma: no cover — only absent in dev without GCP SDK
    texttospeech = None  # type: ignore[assignment]

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:  # pragma: no cover — Playwright absent in dev; available in CI
    sync_playwright = None  # type: ignore[assignment,misc]
    HAS_PLAYWRIGHT = False

from jinja2 import Environment, FileSystemLoader

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

SITE_URL           = os.getenv("SITE_URL", "https://gridthegrey.com")
POSTS_DIR          = Path(os.getenv("POSTS_DIR", str(Path(__file__).parent / "hugo-site" / "content" / "posts")))
VIDEO_CLAUDE_MODEL = os.getenv("VIDEO_CLAUDE_MODEL", "claude-sonnet-4-6")
TTS_VOICE          = os.getenv("TTS_VOICE", "en-US-Neural2-D")
TTS_SPEAKING_RATE  = float(os.getenv("TTS_SPEAKING_RATE", "1.05"))
TEMPLATES_DIR      = Path(__file__).parent / "scripts" / "video_templates"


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
        "- NEVER put CVE numbers (e.g. CVE-2026-12345) in narration text — they sound\n"
        "  terrible when read aloud. Put them in on_screen_text instead.\n"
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
        result = json.loads(raw)
        # Validate structure
        if "scenes" not in result:
            raise ValueError("generate_script: response missing 'scenes' key")
        if len(result.get("scenes", [])) != 4:
            raise ValueError(f"generate_script: expected 4 scenes, got {len(result.get('scenes', []))}")
        for i, scene in enumerate(result["scenes"]):
            for key in ("narration", "on_screen_text"):
                if key not in scene:
                    raise ValueError(f"generate_script: scene {i} missing '{key}'")
        return result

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


# ── Abbreviation pronunciation for TTS ──────────────────────────────────────

# Common English words that are all-caps but should NOT be spelled out
_COMMON_WORDS_UPPER = frozenset({
    "I", "A", "OK", "US", "AM", "PM", "IT", "IS", "AT", "IN", "ON", "OR",
    "AN", "AS", "BE", "BY", "DO", "GO", "IF", "NO", "OF", "SO", "TO", "UP",
    "WE", "HE", "ME",
})

# Cybersecurity abbreviations we always want spelled out (even if heuristic misses them)
_FORCE_SPELL_OUT = frozenset({
    "AI", "CI", "CD", "ML", "LLM", "API", "CVE", "RCE", "XSS", "SQL", "SSH",
    "DNS", "TLS", "SSL", "MFA", "IAM", "JWT", "GPT", "RAG", "MCP", "SOC",
    "TTP", "IOC", "APT", "DLP", "WAF", "VPN", "IDS", "IPS", "EDR", "XDR",
    "SIEM", "SOAR", "RBAC", "OIDC", "SAML", "CSRF", "SSRF", "IDOR", "RDP",
    "SMB", "LDAP", "MITM", "OWASP", "MITRE", "NIST", "HIPAA", "GDPR",
    "GCP", "AWS", "CLI", "SDK", "URL", "HTTP", "HTTPS", "HTML", "CSS",
    "JSON", "YAML", "TOML", "LLMS", "APIS",
})


def _is_abbreviation(word: str) -> bool:
    """Return True if *word* looks like an abbreviation that TTS should spell out.

    Heuristic: all-uppercase, 2-5 letters, not a common short English word.
    Plus a curated allow-list for cybersecurity terms.
    """
    # Strip trailing punctuation for the check
    clean = word.rstrip(".,;:!?'\")-]}")
    if clean.upper() in _FORCE_SPELL_OUT:
        return True
    if clean.isupper() and 2 <= len(clean) <= 5 and clean not in _COMMON_WORDS_UPPER:
        return True
    return False


def _ssml_wrap_word(word: str) -> str:
    """Wrap a word in SSML ``<say-as>`` if it's an abbreviation.

    Preserves trailing punctuation outside the tag so TTS pauses naturally.
    E.g. ``"CI,"`` → ``'<say-as interpret-as="characters">CI</say-as>,'``
    """
    import re
    # Separate the word from trailing punctuation
    match = re.match(r'^(.*?)([.,;:!?\'")\]}\-]*)$', word)
    if not match:
        return word
    core, punct = match.group(1), match.group(2)
    if _is_abbreviation(core):
        return f'<say-as interpret-as="characters">{core}</say-as>{punct}'
    return word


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

        # Strip CVE / CWE identifiers — they're visual-only, unreadable by TTS.
        # Matches patterns like "CVE-2026-145693", "CWE-79", etc.
        narration_text = re.sub(
            r'\bCVE-\d[\d-]*\d\b', '', narration_text
        )
        narration_text = re.sub(
            r'\bCWE-\d+\b', '', narration_text
        )
        # Clean up artefacts: double spaces, orphaned parens/commas
        narration_text = re.sub(r'\(\s*\)', '', narration_text)
        narration_text = re.sub(r'\s{2,}', ' ', narration_text).strip()

        words = narration_text.split()

        # Build SSML with <mark> tags at each word boundary for precise timing
        # and <say-as> tags for abbreviations so TTS spells them out
        ssml_parts = ["<speak>"]
        for wi, word in enumerate(words):
            ssml_word = _ssml_wrap_word(word)
            ssml_parts.append(f'<mark name="w{wi}"/>{ssml_word} ')
        ssml_parts.append("</speak>")
        ssml_text = "".join(ssml_parts)

        synthesis_input = texttospeech.SynthesisInput(ssml=ssml_text)
        voice_params = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name=voice,
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speaking_rate,
        )

        # Request with SSML_MARK time pointing for word-level timestamps
        # TimepointType.SSML_MARK = 1 (use integer for compatibility across
        # google-cloud-texttospeech versions where the enum may not be exposed)
        request = texttospeech.SynthesizeSpeechRequest(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config,
            enable_time_pointing=[1],  # 1 = SSML_MARK
        )
        response = tts_client.synthesize_speech(request=request)

        audio_path = output_dir / f"scene_{i}.mp3"
        audio_path.write_bytes(response.audio_content)

        raw_duration = measure_audio_duration(audio_path)
        scene["audio_path"] = audio_path
        scene["audio_duration_sec"] = clamp_scene_duration(raw_duration)

        # Store word-level timestamps: [(word_index, time_seconds), ...]
        scene["word_timestamps"] = [
            (int(tp.mark_name.lstrip("w")), tp.time_seconds)
            for tp in response.timepoints
        ]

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


def _split_narration_into_segments(narration: str, max_words: int = 8) -> list[str]:
    """Split narration into readable caption segments (max ~8 words each).

    Rules:
      1. Each sentence always starts a new caption segment.
      2. Long sentences are split into *max_words* chunks within the sentence.
      3. If the last chunk of a sentence is only 1 word (orphan), it is
         absorbed into the previous chunk to avoid a lonely flash on screen.
    """
    import re
    sentences = re.split(r'(?<=[.!?])\s+', narration.strip())
    segments: list[str] = []
    for sentence in sentences:
        words = sentence.split()
        if not words:
            continue
        if len(words) <= max_words:
            segments.append(sentence.strip())
        else:
            chunks: list[str] = []
            for i in range(0, len(words), max_words):
                chunk = " ".join(words[i:i + max_words])
                if chunk:
                    chunks.append(chunk)
            # Absorb orphan: merge 1-word last chunk into previous
            if len(chunks) > 1 and len(chunks[-1].split()) == 1:
                chunks[-2] = chunks[-2] + " " + chunks[-1]
                chunks.pop()
            segments.extend(chunks)
    return segments if segments else [narration.strip()]


def _seconds_to_ass_timestamp(total_seconds: float) -> str:
    """Convert a float seconds value to ASS timestamp format H:MM:SS.cc."""
    total_cs = round(total_seconds * 100)
    cs = total_cs % 100
    total_s = total_cs // 100
    secs = total_s % 60
    total_m = total_s // 60
    mins = total_m % 60
    hours = total_m // 60
    return f"{hours}:{mins:02d}:{secs:02d}.{cs:02d}"


def generate_srt_captions(scenes: list[dict]) -> str:
    """Generate an ASS-formatted subtitle file from a list of scenes.

    Despite the function name (kept for backward compatibility), this now
    generates ASS format with explicit PlayResX=1080, PlayResY=1920 so
    all coordinates are in actual video pixels.  Captions appear in the
    lower-middle zone (MarginV=480 from bottom = y ≈ 1440 from top).

    Each scene's narration is split into short segments (max 7 words)
    with word-count-weighted timing for better sync.

    Args:
        scenes: List of scene dicts with ``narration`` and ``audio_duration_sec``.

    Returns:
        ASS formatted string ready to be written to a ``.ass`` file.
    """
    # ASS header with pixel-accurate coordinates for 1080x1920 vertical video
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "WrapStyle: 0\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Arial,100,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,2,1,"
        "2,100,100,400,1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: list[str] = []
    offset = 0.0  # cumulative offset across scenes (seconds)
    GROUP_SIZE = 8  # words per caption segment

    for scene in scenes:
        narration = scene.get("narration", "").strip()
        duration = scene.get("audio_duration_sec", 0.0)

        if not narration:
            offset += duration
            continue

        words = narration.split()
        scene_end = offset + duration
        word_ts = scene.get("word_timestamps", [])

        # Build list of (segment_text, start_sec, end_sec) tuples
        timed_segments: list[tuple[str, float, float]] = []

        if word_ts and len(word_ts) >= len(words):
            # ── Real timestamps from TTS SSML marks ─────────────────────
            # Group words within sentence boundaries (never cross sentences),
            # absorb single-word orphans, and use real TTS timestamps.
            import re as _re
            ts_map = {idx: t for idx, t in word_ts}
            sentences = _re.split(r'(?<=[.!?])\s+', narration.strip())
            word_idx = 0  # tracks global word position across sentences

            for sentence in sentences:
                sent_words = sentence.split()
                if not sent_words:
                    continue
                sent_len = len(sent_words)

                # Build groups within this sentence
                groups: list[tuple[int, int]] = []  # (local_start, local_end)
                for i in range(0, sent_len, GROUP_SIZE):
                    g_end = min(i + GROUP_SIZE, sent_len)
                    groups.append((i, g_end))

                # Absorb orphan: if last group is 1 word, merge into previous
                if len(groups) > 1 and (groups[-1][1] - groups[-1][0]) == 1:
                    prev_start = groups[-2][0]
                    groups = groups[:-2] + [(prev_start, groups[-1][1])]

                # Emit segments with real timestamps
                for g_start_local, g_end_local in groups:
                    g_start_global = word_idx + g_start_local
                    g_end_global = word_idx + g_end_local
                    seg_text = " ".join(words[g_start_global:g_end_global])

                    start_sec = offset + ts_map.get(g_start_global, 0.0)
                    if g_end_global < len(words) and g_end_global in ts_map:
                        end_sec = offset + ts_map[g_end_global]
                    else:
                        end_sec = scene_end
                    timed_segments.append((seg_text, start_sec, end_sec))

                word_idx += sent_len
        else:
            # ── Fallback: estimated timing ──────────────────────────────
            segments = _split_narration_into_segments(narration)

            def _weight(text: str) -> float:
                nw = len(text.split())
                nc = len(text)
                pauses = text.count(',') + text.count(';') + text.count(':')
                end_p = 1 if text.rstrip()[-1:] in '.!?' else 0
                return (nw * 1.0) + (nc * 0.05) + (pauses * 0.4) + (end_p * 0.3)

            weights = [_weight(seg) for seg in segments]
            total_weight = sum(weights)
            seg_offset = offset

            for idx, (seg, w) in enumerate(zip(segments, weights)):
                if idx == len(segments) - 1:
                    seg_dur = scene_end - seg_offset
                else:
                    seg_dur = duration * (w / total_weight)
                timed_segments.append((seg, seg_offset, seg_offset + seg_dur))
                seg_offset += seg_dur

        # ── Emit ASS Dialogue events ────────────────────────────────────
        for seg_text, start_sec, end_sec in timed_segments:
            # Clean up caption text for display
            display_text = seg_text
            # Show URL form instead of spoken form in captions
            display_text = re.sub(
                r'[Gg]rid\s+the\s+[Gg]rey\s+dot\s+com',
                'gridthegrey.com',
                display_text,
            )
            start_ts = _seconds_to_ass_timestamp(start_sec)
            end_ts = _seconds_to_ass_timestamp(end_sec)
            events.append(
                f"Dialogue: 0,{start_ts},{end_ts},Default,,0,0,0,,{display_text}"
            )

        offset = scene_end

    return header + "\n".join(events) + "\n"


# ─────────────────────────────────────────────────────────────────────────────
# Scene Card Renderer (Task 4): HTML Templates + Playwright PNG Rendering
# ─────────────────────────────────────────────────────────────────────────────

#: Maps lower-cased scene names (from generate_script output) to their
#: Jinja2 template file names.  Positional fallback covers any unlisted names.
_SCENE_TEMPLATE_MAP: dict[str, str] = {
    "hook":             "hook_card.html",
    "what happened":    "detail_card.html",
    "why it matters":   "action_card.html",
    "what to do":       "cta_card.html",
}

#: Positional fallback when the scene name is not in _SCENE_TEMPLATE_MAP.
_SCENE_TEMPLATES_BY_INDEX = [
    "hook_card.html",
    "detail_card.html",
    "action_card.html",
    "cta_card.html",
]


def build_scene_context(scene: dict, article: dict) -> dict:
    """Merge a scene dict with article metadata to produce a Jinja2 template context.

    All optional fields are given safe defaults so templates never need to guard
    against missing keys — only the ``{% if %}`` guards for conditional display
    need to be retained.

    Args:
        scene:   A scene dict from ``generate_script()["scenes"]``, with keys:
                 scene, narration, on_screen_text, visual_keywords.
        article: A dict returned by ``load_article()``, with keys: title,
                 threat_level, categories, mitre_techniques, owasp_categories,
                 source, article_url, slug, date, etc.

    Returns:
        A flat dict combining all scene keys with all article keys.  Defaults:
        - ``threat_level``      → "MEDIUM"
        - ``mitre_techniques``  → []
        - ``owasp_categories``  → []
        - ``categories``        → []
        - ``tags``              → []
        - ``tldr_actions``      → []
        - ``visual_keywords``   → []
        All other missing scalar fields default to "".
    """
    # Start with article fields (all optional fields defaulted)
    ctx: dict = {
        "title":            article.get("title", ""),
        "summary":          article.get("summary", ""),
        "threat_level":     article.get("threat_level", "") or "MEDIUM",
        "categories":       article.get("categories") or [],
        "tags":             article.get("tags") or [],
        "mitre_techniques": article.get("mitre_techniques") or [],
        "owasp_categories": article.get("owasp_categories") or [],
        "tldr_actions":     article.get("tldr_actions") or [],
        "source":           article.get("source", ""),
        "source_url":       article.get("source_url", ""),
        "article_url":      article.get("article_url", ""),
        "slug":             article.get("slug", ""),
        "date":             article.get("date", ""),
    }

    # Overlay scene fields (scene-level values win over article where both exist)
    ctx.update({
        "scene":          scene.get("scene", ""),
        "narration":      scene.get("narration", ""),
        "on_screen_text": scene.get("on_screen_text", ""),
        "visual_keywords": scene.get("visual_keywords") or [],
    })

    return ctx


def render_html_to_png(
    html_content: str,
    output_path: Path,
    width: int = 1080,
    height: int = 1920,
) -> Path:
    """Render an HTML string to a PNG file via Playwright Chromium.

    Launches a headless Chromium browser, creates a viewport of *width* ×
    *height* pixels, sets the page content to *html_content*, and takes a full-
    page screenshot saved as a PNG at *output_path*.

    Args:
        html_content: Fully-rendered HTML string (must include all CSS inline;
                      external CSS will not load because Playwright receives a
                      string, not a URL).
        output_path:  Destination path for the PNG file.  Parent directory must
                      exist.
        width:        Viewport width in pixels (default 1080).
        height:       Viewport height in pixels (default 1920).

    Returns:
        *output_path* on success.

    Raises:
        ImportError: If Playwright is not installed (``HAS_PLAYWRIGHT`` is False).
    """
    if not HAS_PLAYWRIGHT:
        raise ImportError(
            "playwright is required for render_html_to_png. "
            "Install with: pip install playwright && playwright install chromium"
        )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": width, "height": height})
            page.set_content(html_content, wait_until="networkidle")
            page.screenshot(path=str(output_path), type="png", full_page=False)
        finally:
            browser.close()

    return output_path


def render_scene_cards(
    script: dict,
    article: dict,
    output_dir: Path,
) -> list[Path]:
    """Render each scene in *script* to a PNG card using its HTML template.

    For every scene dict in ``script["scenes"]``:
      1. Builds a Jinja2 template context via ``build_scene_context``.
      2. Selects the appropriate card template (by scene name, with positional
         fallback).
      3. Renders the template to an HTML string (with ``brand.css`` inlined via
         Jinja2 ``{% include %}``.
      4. Writes a PNG via ``render_html_to_png``.

    Output files are named ``scene_0.png``, ``scene_1.png``, … in *output_dir*.

    Args:
        script:     Dict returned by ``generate_script()``, must contain a
                    ``"scenes"`` key with a list of scene dicts.
        article:    Dict returned by ``load_article()``.
        output_dir: Directory in which to write PNG files.  Must exist.

    Returns:
        List of ``Path`` objects for the written PNG files, in scene order.

    Raises:
        ImportError: If Playwright is not installed (``HAS_PLAYWRIGHT`` is False).
                     Raised immediately before any Jinja2 work is done.
    """
    if not HAS_PLAYWRIGHT:
        raise ImportError(
            "playwright is required for card rendering. "
            "Install with: pip install playwright && playwright install chromium"
        )

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=True,
    )

    output_paths: list[Path] = []

    for i, scene in enumerate(script.get("scenes", [])):
        # Select template by name or positional fallback
        scene_name = scene.get("scene", "").lower().strip()
        template_name = _SCENE_TEMPLATE_MAP.get(
            scene_name,
            _SCENE_TEMPLATES_BY_INDEX[i] if i < len(_SCENE_TEMPLATES_BY_INDEX) else "detail_card.html",
        )

        tmpl = env.get_template(template_name)
        ctx = build_scene_context(scene, article)
        html_content = tmpl.render(**ctx)

        output_path = output_dir / f"scene_{i}.png"
        render_html_to_png(html_content, output_path)
        output_paths.append(output_path)

    return output_paths


# ─────────────────────────────────────────────────────────────────────────────
# FFmpeg Video Assembler (Task 5): Audio Concat + Video Assembly
# ─────────────────────────────────────────────────────────────────────────────

def concat_audio_files(audio_paths: list[Path], output_path: Path) -> Path:
    """Concatenate a list of audio files into a single file via the ffmpeg concat demuxer.

    Writes an ffmpeg concat list file (``audio_list.txt``) in the same directory
    as *output_path*, then runs::

        ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp3

    Args:
        audio_paths: Ordered list of audio file paths to concatenate.
        output_path: Destination path for the concatenated audio.

    Returns:
        *output_path* on success.

    Raises:
        subprocess.CalledProcessError: If ffmpeg exits with a non-zero status.
    """
    list_path = output_path.parent / "audio_list.txt"
    with list_path.open("w", encoding="utf-8") as fh:
        for p in audio_paths:
            fh.write(f"file '{p}'\n")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_path),
            "-c", "copy",
            str(output_path),
        ],
        check=True,
        capture_output=True,
    )
    return output_path


def build_ffmpeg_command(
    card_paths: list[Path],
    scenes: list[dict],
    srt_path: Path,
    output_path: Path,
    crossfade_duration: float = 0.4,
    audio_path: Path | None = None,
    bg_video_path: Path | None = None,
) -> list[str]:
    """Build an ffmpeg command list that stitches scene card PNGs into an MP4.

    For each scene card:
      1. Adds a ``-loop 1 -t {duration} -i {card_path}`` input.
      2. Scales to 1080x1920 and sets framerate to 30fps.
      3. Chains ``xfade`` crossfade transitions between adjacent scenes.
      4. Optionally composites a looping background video underneath.
      5. Burns in subtitles via the ``ass=`` filter.
      6. Mixes in a pre-concatenated audio track.

    Crossfade offset formula (each crossfade eats into both adjacent scenes)::

        offset[i] = sum(durations[:i+1]) - (i+1) * crossfade_duration

    Args:
        card_paths:         Ordered list of PNG scene card paths.
        scenes:             Scene dicts, each with an ``audio_duration_sec`` float.
        srt_path:           Path to the ASS captions file for subtitle burn-in.
        output_path:        Destination path for the assembled MP4.
        crossfade_duration: Duration of each xfade crossfade in seconds (default 0.4).
        audio_path:         Path to the pre-concatenated audio file.  Defaults to
                            ``output_path.parent / "audio.mp3"`` when not supplied.
        bg_video_path:      Optional path to a looping background video (MP4).
                            When provided, the bg video plays behind the card content,
                            visible in areas where the card is dark/empty.

    Returns:
        A list of strings suitable for passing directly to ``subprocess.run``.
    """
    n = len(card_paths)
    durations = [scene["audio_duration_sec"] for scene in scenes]
    total_dur = sum(durations)

    # ── Inputs ───────────────────────────────────────────────────────────────
    inputs: list[str] = []
    input_idx = 0

    # Optional background video (looped to cover total duration)
    if bg_video_path and bg_video_path.exists():
        inputs += ["-stream_loop", "-1", "-t", str(total_dur), "-i", str(bg_video_path)]
        bg_input_idx = input_idx
        input_idx += 1
    else:
        bg_input_idx = None

    # One still-image input per scene card
    card_start_idx = input_idx
    for card, dur in zip(card_paths, durations):
        inputs += ["-loop", "1", "-t", str(dur), "-i", str(card)]
        input_idx += 1

    # Concat audio — caller passes the path; fall back to conventional location
    _audio_path = audio_path if audio_path is not None else output_path.parent / "audio.mp3"
    inputs += ["-i", str(_audio_path)]
    audio_input_idx = input_idx

    # ── filter_complex ────────────────────────────────────────────────────────
    filters: list[str] = []

    # 1. Scale each card input to exact output size and set framerate
    for i in range(n):
        idx = card_start_idx + i
        filters.append(
            f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
            f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=#0a0a0f,"
            f"setsar=1,fps=30[v{i}]"
        )

    # 2. Xfade chain between adjacent scene outputs
    # offset[i] = sum(durations[0:i+1]) - (i+1) * crossfade_duration
    for i in range(n - 1):
        offset = round(sum(durations[: i + 1]) - (i + 1) * crossfade_duration, 4)
        left = f"[v0]" if i == 0 else f"[x{i - 1}]"
        right = f"[v{i + 1}]"
        out = f"[x{i}]"
        xf = (
            f"{left}{right}xfade=transition=fadeblack:"
            f"duration={crossfade_duration}:offset={offset}{out}"
        )
        filters.append(xf)

    # Label for the card composite output
    cards_out = f"[x{n - 2}]"

    # 3. Optional background video compositing
    if bg_input_idx is not None:
        # Scale bg to match video dimensions and set to 25% opacity
        # Then overlay it ON TOP of the cards so the animation shows
        # through subtly over the dark card backgrounds
        filters.append(
            f"[{bg_input_idx}:v]scale=1080:1920,fps=30,setsar=1,"
            f"format=rgba,colorchannelmixer=aa=0.15[bg_alpha]"
        )
        filters.append(
            f"{cards_out}[bg_alpha]overlay=0:0:format=auto[blended]"
        )
        pre_sub_out = "[blended]"
    else:
        pre_sub_out = cards_out

    # 4. Subtitle burn-in
    # ffmpeg expects forward slashes; escape colons for the drive letter on Windows
    srt_escaped = str(srt_path).replace("\\", "/")
    if len(srt_escaped) >= 2 and srt_escaped[1] == ":":
        srt_escaped = srt_escaped[0] + "\\:" + srt_escaped[2:]
    sub_filter = f"{pre_sub_out}ass={srt_escaped}[vout]"
    filters.append(sub_filter)

    filter_complex = ";".join(filters)

    # ── Assemble full command ─────────────────────────────────────────────────
    cmd = [
        "ffmpeg",
        "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", f"{audio_input_idx}:a",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "medium",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        str(output_path),
    ]
    return cmd


def assemble_video(
    card_paths: list[Path],
    scenes: list[dict],
    srt_path: Path,
    output_path: Path,
    crossfade_duration: float = 0.4,
    bg_video_path: Path | None = None,
) -> Path:
    """Assemble a final MP4 by concatenating scene audio then running ffmpeg.

    Orchestrates the full video assembly:
      1. Concatenates scene MP3s via :func:`concat_audio_files`.
      2. Builds the ffmpeg command via :func:`build_ffmpeg_command`.
      3. Runs ffmpeg with ``subprocess.run(..., check=True)``.

    Args:
        card_paths:         Ordered list of PNG scene card paths (from Task 4).
        scenes:             Scene dicts with ``audio_path`` (Path) and
                            ``audio_duration_sec`` (float) keys (from Task 3).
        srt_path:           Path to the ASS captions file (from Task 3).
        output_path:        Destination path for the assembled MP4.
        crossfade_duration: Duration of each xfade crossfade in seconds (default 0.4).
        bg_video_path:      Optional background video (looped behind card content).

    Returns:
        *output_path* on success.

    Raises:
        subprocess.CalledProcessError: If ffmpeg exits with a non-zero status.
    """
    audio_paths = [scene["audio_path"] for scene in scenes]
    concat_audio_path = scenes[0]["audio_path"].parent / "audio.mp3"
    concat_audio_files(audio_paths, concat_audio_path)

    cmd = build_ffmpeg_command(
        card_paths, scenes, srt_path, output_path,
        crossfade_duration, concat_audio_path, bg_video_path,
    )
    subprocess.run(cmd, check=True, capture_output=True)

    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# Daily Digest Pipeline
# ─────────────────────────────────────────────────────────────────────────────

#: Maps lower-cased digest scene names to Jinja2 template file names.
#: Story scenes are named "story_1", "story_2", … and all map to the
#: same ``digest_story_card.html`` template.
_DIGEST_SCENE_TEMPLATE_MAP: dict[str, str] = {
    "hook":  "digest_hook_card.html",
    "cta":   "cta_card.html",
    # story_N scenes are handled dynamically — see render_digest_scene_cards
}


def load_articles_by_date(date_str: str, posts_dir: Path) -> list[dict]:
    """Load all published Hugo articles for a given date, sorted by relevance.

    Scans *posts_dir* for files whose name starts with *date_str* (YYYY-MM-DD),
    parses each file's frontmatter via :func:`load_article`, and returns them
    sorted by ``relevance_score`` descending.

    Args:
        date_str:  Date string in YYYY-MM-DD format.
        posts_dir: Directory containing Hugo markdown posts.

    Returns:
        List of article dicts (same schema as :func:`load_article`), sorted
        by relevance_score descending.  Each dict also gains a
        ``relevance_score`` key (float, default 0.0).

    Raises:
        FileNotFoundError: If no articles match the given date.
    """
    matches = list(posts_dir.glob(f"{date_str}-*.md"))
    if not matches:
        raise FileNotFoundError(
            f"No articles found for date {date_str!r} in {posts_dir}"
        )

    articles = []
    for path in matches:
        # Extract slug from filename: "2026-12-06-some-slug.md" → "some-slug"
        stem = path.stem  # "2026-12-06-some-slug"
        slug = stem[len(date_str) + 1:]  # strip date prefix + hyphen

        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
        raw = m.group(1) if m else ""

        # Check for draft status
        draft_match = re.search(r"^draft:\s*(.+)$", raw, re.MULTILINE)
        if draft_match and draft_match.group(1).strip().lower() == "true":
            continue

        try:
            article = load_article(slug, posts_dir)
        except FileNotFoundError:
            continue

        # Extract relevance_score (not in load_article's return)
        score_match = re.search(r"^relevance_score:\s*(.+)$", raw, re.MULTILINE)
        article["relevance_score"] = float(
            score_match.group(1).strip() if score_match else "0"
        )

        articles.append(article)

    if not articles:
        raise FileNotFoundError(
            f"No published articles found for date {date_str!r} in {posts_dir}"
        )

    articles.sort(key=lambda a: a["relevance_score"], reverse=True)
    return articles


def build_digest_system_prompt(num_articles: int) -> str:
    """Return the system prompt for the daily digest video script generator.

    Generates a per-story structure: hook → story_1 → story_2 → … → cta.
    Each story gets its own scene with dedicated narration and on-screen bullets.

    Args:
        num_articles: Number of articles to cover (determines scene count).

    Returns:
        A string containing the full system prompt.
    """
    # Build story scene instructions dynamically
    story_instructions = []
    for i in range(1, num_articles + 1):
        story_instructions.append(
            f"Scene {i + 1} — STORY_{i} (≈max 10 seconds narration):\n"
            f"  Cover article #{i}. One to two sentences describing ONLY the issue —\n"
            f"  what happened, who's affected, and what went wrong.\n"
            f"  Do NOT include mitigations, recommendations, or 'what to do' advice.\n"
            f"  Viewers can read the full article for that.\n"
            f"  Use short, direct transitions between stories (e.g. 'Next —', 'Meanwhile,',\n"
            f"  'Over at {'{'}company{'}'} —'). Never start with 'So', 'Well', 'Now', or other fillers.\n"
            f"  on_screen_text: 2-3 bullet-point lines with the key facts of the issue.\n"
            f"  IMPORTANT: Include a 'slug' field matching this article's slug exactly."
        )

    total_scenes = num_articles + 2  # hook + N stories + cta
    max_words = 25 + (num_articles * 25)  # ~25 for hook/cta + ~25 per story (max 10s)

    return (
        "You are a cybersecurity video scriptwriter for Grid the Grey, a channel "
        "that distils complex AI security news into sharp, 60-to-90-second video shorts.\n\n"
        "Your task: given a batch of articles published on a single day, produce a "
        "daily digest video script as a single valid JSON object — no prose, no "
        "markdown, no explanation.\n\n"
        f"VIDEO STRUCTURE ({total_scenes} scenes — one per story):\n\n"
        "Scene 1 — HOOK (≈8 seconds narration):\n"
        "  Open with a bold, attention-grabbing line about the day's biggest theme.\n"
        "  Mention the total story count. The first 3 seconds must stop someone mid-scroll.\n\n"
        + "\n\n".join(story_instructions) + "\n\n"
        f"Scene {total_scenes} — CTA (≈5 seconds narration):\n"
        "  Sign off with something like 'Full breakdown of all N stories on Grid the\n"
        "  Grey dot com. Link's in the description.'\n\n"
        "Output schema (strict):\n"
        "{\n"
        '  "digest_date": "<YYYY-MM-DD>",\n'
        '  "story_count": <number>,\n'
        '  "top_story_slug": "<slug of the highest-scored article>",\n'
        '  "scenes": [\n'
        "    {\n"
        '      "scene": "<hook | story_1 | story_2 | ... | cta>",\n'
        '      "slug": "<article slug — REQUIRED for story_N scenes, omit for hook/cta>",\n'
        '      "narration": "<spoken narration for TTS>",\n'
        '      "on_screen_text": "<2-3 bullet-point lines shown on screen>",\n'
        '      "visual_keywords": ["<keyword>", ...]\n'
        "    }\n"
        "  ],\n"
        '  "youtube_title": "<under 70 chars, power words, no clickbait>",\n'
        '  "youtube_description": "<2-3 sentences summarising the day + link to site>",\n'
        '  "youtube_tags": ["<tag>", ...],\n'
        '  "linkedin_post": "<engaging post with hashtags and link to site>"\n'
        "}\n\n"
        "Rules:\n"
        f"- Exactly {total_scenes} scenes in the order above.\n"
        f"- Total narration across ALL scenes: under {max_words} words.\n"
        "- Each story scene: MAX 10 seconds of narration (~25 words). Keep it tight.\n"
        "- Story scenes describe the ISSUE ONLY — what happened, who's affected.\n"
        "  NO mitigations, NO recommendations, NO 'what to do'. That's in the article.\n"
        "- on_screen_text: punchy and scannable. Max 3 lines per scene.\n"
        "  For story scenes, use bullet points with key facts of the issue.\n"
        "- youtube_title: format as 'AI Security Daily — {Mon DD}: {hook phrase}'.\n"
        "- Include https://gridthegrey.com in both youtube_description and linkedin_post.\n"
        "- Narration tone: casual and conversational, like a sharp colleague briefing you,\n"
        "  not a news anchor. Use contractions and natural transitions.\n"
        "- Do NOT start sentences with filler words like 'So', 'Well', 'Now', 'Okay',\n"
        "  'Alright', 'Look', 'Yeah'. Get straight to the point. Lead with the fact,\n"
        "  not a throat-clearing word. Example: 'The FBI just warned...' not 'So the FBI...'.\n"
        "- Each story_N scene MUST include the article's 'slug' field.\n"
        "- NEVER put CVE numbers (e.g. CVE-2026-12345) in narration text — they sound\n"
        "  terrible when read aloud. Put them in on_screen_text instead. Refer to\n"
        "  vulnerabilities by name or description in the narration.\n"
        "- Output ONLY the JSON object. Do not wrap it in markdown fences."
    )


def generate_digest_script(
    articles: list[dict],
    digest_date: str,
    client,
    model: str,
) -> dict:
    """Call Claude to generate a per-story daily digest video script.

    Builds a user message from all articles' metadata, calls the Claude API,
    strips markdown fences, parses JSON, and retries once on parse failure.

    The expected scene count is num_articles + 2 (hook + N stories + cta).

    Args:
        articles:    List of article dicts sorted by relevance_score descending.
        digest_date: Date string in YYYY-MM-DD format.
        client:      An anthropic.Anthropic client instance.
        model:       Claude model identifier string.

    Returns:
        Dict with keys: digest_date, story_count, top_story_slug, scenes,
        youtube_title, youtube_description, youtube_tags, linkedin_post.

    Raises:
        ValueError: If the API returns malformed JSON on both attempts.
    """
    expected_scenes = len(articles) + 2  # hook + N stories + cta
    system_prompt = build_digest_system_prompt(len(articles))

    # Build user message
    lines = [
        f"Daily Digest Date: {digest_date}",
        f"Total Articles: {len(articles)}",
        f"Site URL: {SITE_URL}",
        "",
        "=" * 60,
        "ARTICLES (sorted by relevance score, highest first):",
        "=" * 60,
        "",
    ]

    for i, art in enumerate(articles, 1):
        lines.append(f"--- Article {i} of {len(articles)} ---")
        lines.append(f"Title: {art.get('title', '')}")
        lines.append(f"Slug: {art.get('slug', '')}")
        lines.append(f"Relevance Score: {art.get('relevance_score', 0)}")
        lines.append(f"Threat Level: {art.get('threat_level', '')}")
        lines.append(f"Source: {art.get('source', '')}")
        lines.append(f"Article URL: {art.get('article_url', '')}")
        lines.append(f"Summary: {art.get('summary', '')}")
        lines.append(f"TL;DR — What: {art.get('tldr_what', '')}")
        if art.get("tldr_who_at_risk"):
            lines.append(f"TL;DR — Who's at risk: {art['tldr_who_at_risk']}")
        if art.get("tldr_actions"):
            lines.append("TL;DR — Actions:")
            for action in art["tldr_actions"]:
                lines.append(f"  - {action}")
        lines.append(f"Categories: {', '.join(art.get('categories', []))}")
        mitre_str = ", ".join(art.get("mitre_techniques", []))
        if mitre_str:
            lines.append(f"MITRE ATT&CK: {mitre_str}")
        owasp_str = ", ".join(art.get("owasp_categories", []))
        if owasp_str:
            lines.append(f"OWASP: {owasp_str}")
        lines.append("")

    lines.append("=" * 60)
    lines.append("Generate the 5-scene daily digest video script JSON now.")
    user_msg = "\n".join(lines)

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
        result = json.loads(raw)
        # Validate structure
        if "scenes" not in result:
            raise ValueError("generate_digest_script: response missing 'scenes' key")
        got = len(result.get("scenes", []))
        if got != expected_scenes:
            # Accept ±1 scene tolerance (Claude may merge/split)
            if abs(got - expected_scenes) > 1:
                raise ValueError(
                    f"generate_digest_script: expected {expected_scenes} scenes, got {got}"
                )
        for i, scene in enumerate(result["scenes"]):
            for key in ("narration", "on_screen_text"):
                if key not in scene:
                    raise ValueError(
                        f"generate_digest_script: scene {i} missing '{key}'"
                    )
        return result

    try:
        return _call_and_parse()
    except json.JSONDecodeError:
        pass  # retry once

    try:
        return _call_and_parse()
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"generate_digest_script: Claude returned malformed JSON on both attempts. "
            f"JSONDecodeError: {exc}"
        ) from exc


def build_digest_scene_context(
    scene: dict,
    articles: list[dict],
    top_article: dict,
    digest_date: str,
) -> dict:
    """Build a Jinja2 template context for a digest scene.

    For the hook and headlines scenes, provides digest-level metadata
    (date, story count, story list).  For deep-dive and CTA scenes,
    provides the top article's metadata (same as single-article mode).

    Args:
        scene:       Scene dict from ``generate_digest_script()["scenes"]``.
        articles:    Full list of article dicts for the day.
        top_article: The highest-scored article dict.
        digest_date: Date string in YYYY-MM-DD format.

    Returns:
        A flat dict combining scene and article data, with extra keys:
        ``digest_date``, ``story_count``, ``digest_stories`` (for headlines).
    """
    scene_name = scene.get("scene", "").lower().strip()

    scene_name = scene.get("scene", "").lower().strip()

    # For story_N scenes, find the matching article by slug
    story_article = top_article  # default fallback
    if scene_name.startswith("story_"):
        scene_slug = scene.get("slug", "")
        for art in articles:
            if art.get("slug", "") == scene_slug:
                story_article = art
                break
        else:
            # Fallback: use positional index (story_1 → articles[0], etc.)
            try:
                idx = int(scene_name.split("_")[1]) - 1
                if 0 <= idx < len(articles):
                    story_article = articles[idx]
            except (ValueError, IndexError):
                pass

    # Build context from the relevant article
    ctx: dict = {
        "title":            story_article.get("title", ""),
        "summary":          story_article.get("summary", ""),
        "threat_level":     story_article.get("threat_level", "") or "MEDIUM",
        "categories":       story_article.get("categories") or [],
        "tags":             story_article.get("tags") or [],
        "mitre_techniques": story_article.get("mitre_techniques") or [],
        "owasp_categories": story_article.get("owasp_categories") or [],
        "tldr_actions":     story_article.get("tldr_actions") or [],
        "source":           story_article.get("source", ""),
        "source_url":       story_article.get("source_url", ""),
        "article_url":      story_article.get("article_url", SITE_URL),
        "slug":             story_article.get("slug", ""),
        "date":             digest_date,
    }

    # Digest-level metadata
    ctx["digest_date"] = digest_date
    ctx["story_count"] = len(articles)

    # For story scenes: story number (1-based) for the counter on the card
    if scene_name.startswith("story_"):
        try:
            ctx["story_number"] = int(scene_name.split("_")[1])
        except (ValueError, IndexError):
            ctx["story_number"] = 0

    # For the headlines template (kept for backward compat): story list
    ctx["digest_stories"] = [
        {
            "title": art.get("title", ""),
            "threat_level": (art.get("threat_level", "") or "MEDIUM").upper(),
        }
        for art in articles
    ]

    # Overlay scene fields
    ctx.update({
        "scene":          scene.get("scene", ""),
        "narration":      scene.get("narration", ""),
        "on_screen_text": scene.get("on_screen_text", ""),
        "visual_keywords": scene.get("visual_keywords") or [],
    })

    return ctx


def render_digest_scene_cards(
    script: dict,
    articles: list[dict],
    top_article: dict,
    digest_date: str,
    output_dir: Path,
) -> list[Path]:
    """Render each scene in a digest *script* to a PNG card.

    Uses ``digest_hook_card.html`` for the hook, ``digest_story_card.html``
    for each ``story_N`` scene, and ``cta_card.html`` for the CTA.

    Args:
        script:      Dict returned by ``generate_digest_script()``.
        articles:    Full list of article dicts for the day.
        top_article: The highest-scored article dict.
        digest_date: Date string in YYYY-MM-DD format.
        output_dir:  Directory in which to write PNG files.  Must exist.

    Returns:
        List of ``Path`` objects for the written PNG files, in scene order.
    """
    if not HAS_PLAYWRIGHT:
        raise ImportError(
            "playwright is required for card rendering. "
            "Install with: pip install playwright && playwright install chromium"
        )

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=True,
    )

    output_paths: list[Path] = []

    for i, scene in enumerate(script.get("scenes", [])):
        scene_name = scene.get("scene", "").lower().strip()

        # Determine template: hook and cta from the map, story_N → story card
        if scene_name in _DIGEST_SCENE_TEMPLATE_MAP:
            template_name = _DIGEST_SCENE_TEMPLATE_MAP[scene_name]
        elif scene_name.startswith("story_"):
            template_name = "digest_story_card.html"
        else:
            template_name = "digest_story_card.html"  # safe fallback

        tmpl = env.get_template(template_name)
        ctx = build_digest_scene_context(scene, articles, top_article, digest_date)
        html_content = tmpl.render(**ctx)

        output_path = output_dir / f"scene_{i}.png"
        render_html_to_png(html_content, output_path)
        output_paths.append(output_path)

    return output_paths


def _find_or_render_bg(article: dict, work_dir: Path) -> Path | None:
    """Find a pre-rendered background MP4 or render one from HTML on the fly.

    Lookup order:
      1. ``bg_{category}.mp4`` (pre-rendered, in TEMPLATES_DIR)
      2. ``bg_{category}.html`` → render to MP4 in *work_dir*
      3. ``bg_default.html`` → render to MP4 in *work_dir*
      4. None (no background)

    Args:
        article:  Article dict with a ``categories`` key.
        work_dir: Temporary directory for rendered output.

    Returns:
        Path to a background MP4, or None.
    """
    categories = article.get("categories", [])
    cat_slug = categories[0].lower().replace(" ", "-") if categories else "default"

    # 1. Pre-rendered MP4
    mp4_candidate = TEMPLATES_DIR / f"bg_{cat_slug}.mp4"
    if mp4_candidate.exists():
        print(f"[bg] Using pre-rendered: {mp4_candidate.name}", file=sys.stderr)
        return mp4_candidate

    # 2. Category-specific HTML → render to MP4
    html_candidate = TEMPLATES_DIR / f"bg_{cat_slug}.html"
    if not html_candidate.exists():
        # 3. Fall back to default
        html_candidate = TEMPLATES_DIR / "bg_default.html"

    if html_candidate.exists() and HAS_PLAYWRIGHT:
        print(f"[bg] Rendering {html_candidate.name} → MP4 …", file=sys.stderr)
        rendered_path = work_dir / f"bg_{cat_slug}.mp4"
        try:
            _render_bg_html_to_mp4(html_candidate, rendered_path, duration=5.0, fps=15)
            print(f"[bg]   Done: {rendered_path.stat().st_size / 1024:.0f} KB", file=sys.stderr)
            return rendered_path
        except Exception as exc:  # noqa: BLE001
            print(f"[bg]   Render failed: {exc}", file=sys.stderr)

    print("[bg] No background available", file=sys.stderr)
    return None


def _render_bg_html_to_mp4(
    html_path: Path,
    output_path: Path,
    duration: float = 5.0,
    fps: int = 15,
) -> Path:
    """Render an HTML animation to a looping MP4 via Playwright + ffmpeg.

    Uses a low FPS (15) and short duration (5s) to keep rendering fast
    on CI runners.  The video is looped by ffmpeg during assembly.

    Args:
        html_path:   Path to the background HTML animation file.
        output_path: Destination path for the MP4.
        duration:    Loop duration in seconds.
        fps:         Frames per second.

    Returns:
        *output_path* on success.
    """
    total_frames = int(duration * fps)
    frame_interval_ms = int(1000.0 / fps)

    with tempfile.TemporaryDirectory() as frames_dir:
        frames_path = Path(frames_dir)

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.goto(f"file:///{html_path.resolve().as_posix()}")
            page.wait_for_timeout(500)

            for frame_num in range(total_frames):
                frame_path = frames_path / f"frame_{frame_num:05d}.png"
                page.screenshot(path=str(frame_path), type="png")
                page.wait_for_timeout(frame_interval_ms)

            browser.close()

        # Stitch frames into MP4
        output_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", str(frames_path / "frame_%05d.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-preset", "ultrafast",
                "-crf", "28",
                "-movflags", "+faststart",
                str(output_path),
            ],
            check=True,
            capture_output=True,
        )

    return output_path


def process_digest(
    date_str: str,
    output_dir: Path,
    posts_dir: Path,
    voice: str = TTS_VOICE,
    speaking_rate: float = TTS_SPEAKING_RATE,
    model: str = VIDEO_CLAUDE_MODEL,
) -> dict:
    """Run the full daily digest video pipeline for a given date.

    Orchestrates:
      1. Load all published articles for the date.
      2. Generate 5-scene digest narration script via Claude.
      3. Synthesise per-scene MP3 audio and measure durations.
      4. Write SRT captions file.
      5. Render scene card PNGs via Playwright.
      6. Assemble MP4 via ffmpeg.
      7. Write metadata JSON.
      8. Clean up temp dir on success.

    Args:
        date_str:      Date in YYYY-MM-DD format.
        output_dir:    Directory for final outputs (MP4 + metadata JSON).
        posts_dir:     Directory containing Hugo markdown posts.
        voice:         Google Cloud TTS voice name.
        speaking_rate: TTS speaking rate multiplier.
        model:         Claude model identifier.

    Returns:
        Dict with:
          ``video_path`` (Path), ``metadata`` (dict),
          ``total_duration_sec`` (float), ``story_count`` (int).
    """
    if _anthropic is None:
        raise ImportError(
            "anthropic SDK is required. Install with: pip install anthropic"
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ── 1. Load articles ──────────────────────────────────────────────────────
    print(f"[digest_pipeline] Loading articles for date: {date_str}", file=sys.stderr)
    articles = load_articles_by_date(date_str, Path(posts_dir))
    print(f"[digest_pipeline]   Found {len(articles)} articles", file=sys.stderr)
    for art in articles:
        print(
            f"[digest_pipeline]   {art['relevance_score']:5.1f}  "
            f"{art.get('threat_level', '?'):8s}  {art['title']!r}",
            file=sys.stderr,
        )

    top_article = articles[0]

    # ── 2. Generate digest script ─────────────────────────────────────────────
    print("[digest_pipeline] Generating digest script …", file=sys.stderr)
    client = _anthropic.Anthropic()
    script = generate_digest_script(articles, date_str, client, model)
    print(f"[digest_pipeline]   YouTube title: {script.get('youtube_title', '')!r}", file=sys.stderr)

    # Use a temp dir for all intermediate artefacts
    work_dir = Path(tempfile.mkdtemp(prefix=f"vd_{date_str}_"))

    try:
        # ── 3. Synthesise audio ───────────────────────────────────────────────
        print("[digest_pipeline] Generating scene audio …", file=sys.stderr)
        scenes = generate_scene_audio(script["scenes"], work_dir, voice, speaking_rate)
        total_duration = sum(s["audio_duration_sec"] for s in scenes)
        print(f"[digest_pipeline]   Total duration: {total_duration:.1f}s", file=sys.stderr)

        # ── 4. Write SRT captions ─────────────────────────────────────────────
        print("[digest_pipeline] Writing captions …", file=sys.stderr)
        srt_content = generate_srt_captions(scenes)
        srt_path = work_dir / "captions.ass"
        srt_path.write_text(srt_content, encoding="utf-8")

        # ── 5. Render scene card PNGs ─────────────────────────────────────────
        print("[digest_pipeline] Rendering digest scene cards …", file=sys.stderr)
        card_paths = render_digest_scene_cards(
            script, articles, top_article, date_str, work_dir,
        )

        # ── 6. Find or render background video ─────────────────────────────────
        bg_video_path = _find_or_render_bg(top_article, work_dir)

        # ── 7. Assemble MP4 ───────────────────────────────────────────────────
        print("[digest_pipeline] Assembling video …", file=sys.stderr)
        output_path = output_dir / f"digest-{date_str}.mp4"
        # Short crossfade (0.15s) for digest — many quick scenes need near-instant
        # transitions so the next slide doesn't appear before narration finishes.
        assemble_video(
            card_paths, scenes, srt_path, output_path,
            crossfade_duration=0.15, bg_video_path=bg_video_path,
        )
        print(f"[digest_pipeline]   Video written: {output_path}", file=sys.stderr)

        # ── 8. Write metadata JSON ────────────────────────────────────────────
        metadata = {
            "digest_date":         date_str,
            "story_count":         len(articles),
            "top_story_slug":      script.get("top_story_slug", ""),
            "youtube_title":       script.get("youtube_title", ""),
            "youtube_description": script.get("youtube_description", ""),
            "youtube_tags":        script.get("youtube_tags", []),
            "linkedin_post":       script.get("linkedin_post", ""),
        }
        metadata_path = output_dir / f"digest-{date_str}_metadata.json"
        metadata_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"[digest_pipeline]   Metadata written: {metadata_path}", file=sys.stderr)

    except Exception:
        # Leave work_dir intact on failure for debugging
        raise

    # ── 9. Clean up temp dir ──────────────────────────────────────────────────
    shutil.rmtree(work_dir, ignore_errors=True)

    return {
        "video_path": output_path,
        "metadata": metadata,
        "total_duration_sec": total_duration,
        "story_count": len(articles),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Main Orchestrator (Task 6)
# ─────────────────────────────────────────────────────────────────────────────

def process_article(
    slug: str,
    output_dir: Path,
    posts_dir: Path,
    voice: str = TTS_VOICE,
    speaking_rate: float = TTS_SPEAKING_RATE,
    model: str = VIDEO_CLAUDE_MODEL,
) -> dict:
    """Run the full video pipeline for one article slug.

    Orchestrates:
      1. Load article from Hugo posts directory.
      2. Generate 4-scene narration script via Claude.
      3. Synthesise per-scene MP3 audio and measure durations.
      4. Write SRT captions file.
      5. Render scene card PNGs via Playwright.
      6. Assemble MP4 via ffmpeg (concatenates audio internally).
      7. Write metadata JSON to output_dir.
      8. Clean up temporary working directory (success only; left intact on failure for debugging).

    Args:
        slug:          Hugo article slug.
        output_dir:    Directory for final outputs (MP4 + metadata JSON).
        posts_dir:     Directory containing Hugo markdown posts.
        voice:         Google Cloud TTS voice name.
        speaking_rate: TTS speaking rate multiplier.
        model:         Claude model identifier.

    Returns:
        Dict with:
          ``video_path`` (Path): path to the assembled MP4.
          ``metadata`` (dict): youtube_title, youtube_description,
                               youtube_tags, linkedin_post.
          ``total_duration_sec`` (float): sum of all scene audio durations.

    Raises:
        FileNotFoundError: If the article slug is not found in posts_dir.
        ImportError:       If the Anthropic SDK is not installed.
        ImportError:       If google-cloud-texttospeech is not installed.
        ImportError:       If playwright is not installed.
        subprocess.CalledProcessError: If ffmpeg or ffprobe fail.
    """
    if _anthropic is None:
        raise ImportError(
            "anthropic SDK is required. Install with: pip install anthropic"
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ── 1. Load article ───────────────────────────────────────────────────────
    print(f"[video_pipeline] Loading article: {slug!r}", file=sys.stderr)
    article = load_article(slug, Path(posts_dir))
    print(f"[video_pipeline]   Title: {article['title']!r}", file=sys.stderr)

    # ── 2. Generate script ────────────────────────────────────────────────────
    print("[video_pipeline] Generating script …", file=sys.stderr)
    client = _anthropic.Anthropic()
    script = generate_script(article, client, model)
    print(f"[video_pipeline]   YouTube title: {script['youtube_title']!r}", file=sys.stderr)

    # Use a temp dir for all intermediate artefacts
    work_dir = Path(tempfile.mkdtemp(prefix=f"vp_{slug}_"))

    try:
        # ── 3. Synthesise audio ───────────────────────────────────────────────
        print("[video_pipeline] Generating scene audio …", file=sys.stderr)
        scenes = generate_scene_audio(script["scenes"], work_dir, voice, speaking_rate)
        total_duration = sum(s["audio_duration_sec"] for s in scenes)
        print(f"[video_pipeline]   Total duration: {total_duration:.1f}s", file=sys.stderr)

        # ── 4. Write SRT captions ─────────────────────────────────────────────
        print("[video_pipeline] Writing captions …", file=sys.stderr)
        srt_content = generate_srt_captions(scenes)
        srt_path = work_dir / "captions.ass"
        srt_path.write_text(srt_content, encoding="utf-8")

        # ── 5. Render scene card PNGs ─────────────────────────────────────────
        print("[video_pipeline] Rendering scene cards …", file=sys.stderr)
        card_paths = render_scene_cards(script, article, work_dir)

        # ── 6. Find or render background video ─────────────────────────────────
        bg_video_path = _find_or_render_bg(article, work_dir)

        # ── 7. Assemble MP4 ───────────────────────────────────────────────────
        print("[video_pipeline] Assembling video …", file=sys.stderr)
        output_path = output_dir / f"{slug}.mp4"
        assemble_video(card_paths, scenes, srt_path, output_path, bg_video_path=bg_video_path)
        print(f"[video_pipeline]   Video written: {output_path}", file=sys.stderr)

        # ── 7. Write metadata JSON ────────────────────────────────────────────
        metadata = {
            "youtube_title":       script.get("youtube_title", ""),
            "youtube_description": script.get("youtube_description", ""),
            "youtube_tags":        script.get("youtube_tags", []),
            "linkedin_post":       script.get("linkedin_post", ""),
        }
        metadata_path = output_dir / f"{slug}_metadata.json"
        metadata_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"[video_pipeline]   Metadata written: {metadata_path}", file=sys.stderr)

    except Exception:
        # Leave work_dir intact on failure so the caller can inspect artefacts.
        raise

    # ── 8. Clean up temp dir (success path only) ──────────────────────────────
    shutil.rmtree(work_dir, ignore_errors=True)

    return {"video_path": output_path, "metadata": metadata, "total_duration_sec": total_duration}


# ─────────────────────────────────────────────────────────────────────────────
# CLI (Task 6)
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    """CLI entrypoint for the video pipeline.

    Usage::

        # Article mode (existing):
        python video_pipeline.py --slugs slug1,slug2 [--output-dir DIR]

        # Digest mode (new):
        python video_pipeline.py --mode digest --date 2026-12-06 [--output-dir DIR]

    Exits 0 on success, 1 on failure.
    """
    parser = argparse.ArgumentParser(
        description="Grid the Grey — Shorts Video Pipeline",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--mode",
        choices=["article", "digest"],
        default="article",
        help="Pipeline mode: 'article' for single-article videos, "
             "'digest' for daily digest video",
    )
    parser.add_argument(
        "--slugs",
        default="",
        help="Comma-separated list of article slugs to process (article mode)",
    )
    parser.add_argument(
        "--date",
        default="",
        help="Digest date in YYYY-MM-DD format; defaults to yesterday (digest mode)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("videos"),
        metavar="DIR",
        help="Directory for output MP4s and metadata JSON files",
    )
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=POSTS_DIR,
        metavar="DIR",
        help="Path to Hugo posts directory",
    )
    parser.add_argument(
        "--voice",
        default=TTS_VOICE,
        help="Google Cloud TTS voice name",
    )
    parser.add_argument(
        "--speaking-rate",
        type=float,
        default=TTS_SPEAKING_RATE,
        metavar="RATE",
        help="TTS speaking rate multiplier",
    )
    parser.add_argument(
        "--model",
        default=VIDEO_CLAUDE_MODEL,
        help="Claude model identifier",
    )
    args = parser.parse_args()

    # ── Digest mode ───────────────────────────────────────────────────────────
    if args.mode == "digest":
        from datetime import datetime, timedelta, timezone

        date_str = args.date.strip()
        if not date_str:
            # Default to yesterday (UTC)
            yesterday = datetime.now(tz=timezone.utc) - timedelta(days=1)
            date_str = yesterday.strftime("%Y-%m-%d")
            print(f"[digest] No --date provided, defaulting to yesterday: {date_str}", file=sys.stderr)

        print(f"\n{'=' * 60}", file=sys.stderr)
        print(f"[digest] Generating daily digest video for {date_str}", file=sys.stderr)
        try:
            result = process_digest(
                date_str=date_str,
                output_dir=args.output_dir,
                posts_dir=args.posts_dir,
                voice=args.voice,
                speaking_rate=args.speaking_rate,
                model=args.model,
            )
            print(f"\n{'=' * 60}", file=sys.stderr)
            print(
                f"[digest] SUCCESS: {result['story_count']} stories, "
                f"{result['total_duration_sec']:.1f}s, {result['video_path']}",
                file=sys.stderr,
            )
        except Exception as exc:  # noqa: BLE001
            msg = f"{type(exc).__name__}: {exc}"
            print(f"[digest] FAILED: {msg}", file=sys.stderr)
            sys.exit(1)

        return

    # ── Article mode (default) ────────────────────────────────────────────────
    slugs = [s.strip() for s in args.slugs.split(",") if s.strip()]
    if not slugs:
        print("ERROR: --slugs must be a non-empty comma-separated list.", file=sys.stderr)
        sys.exit(1)

    results: list[dict] = []
    failures: list[tuple[str, str]] = []

    for slug in slugs:
        print(f"\n{'=' * 60}", file=sys.stderr)
        print(f"[video_pipeline] Processing slug: {slug}", file=sys.stderr)
        try:
            result = process_article(
                slug=slug,
                output_dir=args.output_dir,
                posts_dir=args.posts_dir,
                voice=args.voice,
                speaking_rate=args.speaking_rate,
                model=args.model,
            )
            results.append({"slug": slug, **result})
        except Exception as exc:  # noqa: BLE001
            msg = f"{type(exc).__name__}: {exc}"
            print(f"[video_pipeline] FAILED {slug}: {msg}", file=sys.stderr)
            failures.append((slug, msg))

    # ── Summary ───────────────────────────────────────────────────────────────
    print(f"\n{'=' * 60}", file=sys.stderr)
    print(f"[video_pipeline] Summary: {len(results)} succeeded, {len(failures)} failed", file=sys.stderr)
    for r in results:
        video_path: Path = r["video_path"]
        duration: float = r["total_duration_sec"]
        print(f"  OK  {r['slug']:40s}  {duration:.1f}s  {video_path}", file=sys.stderr)
    for slug, err in failures:
        print(f"  ERR {slug:40s}  {err}", file=sys.stderr)

    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
