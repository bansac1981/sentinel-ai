"""Tests for video_pipeline — Article Loader + Frontmatter Parser (Task 1),
Script Generator (Task 2), Audio Pipeline / Captions (Task 3),
HTML Scene Templates + Card Renderer (Task 4), and
FFmpeg Video Assembler (Task 5).
"""

import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

import video_pipeline
from video_pipeline import (
    find_article_by_slug,
    load_article,
    generate_script,
    build_video_system_prompt,
    clamp_scene_duration,
    measure_audio_duration,
    generate_srt_captions,
    generate_scene_audio,
    build_scene_context,
    render_html_to_png,
    render_scene_cards,
    build_ffmpeg_command,
    assemble_video,
    concat_audio_files,
    HAS_PLAYWRIGHT,
)


SAMPLE_FRONTMATTER = """\
---
title: "Test RCE Vulnerability in Fake App"
date: 2026-11-20T10:00:00+00:00
draft: false
slug: "test-rce-vuln"
summary: "A critical RCE vulnerability was discovered."
source: "SecurityWeek"
source_url: "https://example.com/article"
threat_level: "CRITICAL"
relevance_score: 9.0
tldr_what: "A remote code execution flaw lets attackers run arbitrary code."
tldr_who_at_risk: "Any organization using FakeApp v2.x is at risk."
tldr_actions: ["Patch to FakeApp v2.1.1 immediately", "Block inbound traffic on port 9090", "Rotate all API keys"]
mitre_techniques: ["AML.T0043 - Craft Adversarial Data", "AML.T0051 - LLM Plugin Compromise"]
owasp_categories: ["LLM01 - Prompt Injection", "LLM07 - Insecure Plugin Design"]
categories: ["LLM Security", "Agentic AI"]
tags: ["rce", "fakeapp", "critical"]
---

## Overview

This is a test article body.
"""

MINIMAL_FRONTMATTER = """\
---
title: "Minimal Article"
summary: "Short summary."
threat_level: "LOW"
---

## Overview
"""

EXPECTED_KEYS = {
    "title", "summary", "tldr_what", "tldr_who_at_risk", "tldr_actions",
    "threat_level", "categories", "tags", "mitre_techniques", "owasp_categories",
    "source", "source_url", "article_url", "slug", "date",
}


# ─────────────────────────────────────────────────────────────────────────────
# find_article_by_slug
# ─────────────────────────────────────────────────────────────────────────────

def test_find_article_by_slug_returns_path(tmp_path):
    """Given a posts dir with a matching file, returns its Path."""
    article = tmp_path / "2026-11-20-test-rce-vuln.md"
    article.write_text(SAMPLE_FRONTMATTER, encoding="utf-8")

    result = find_article_by_slug("test-rce-vuln", tmp_path)

    assert result == article


def test_find_article_by_slug_returns_none_for_missing(tmp_path):
    """Given a posts dir without a matching file, returns None."""
    result = find_article_by_slug("nonexistent-slug", tmp_path)

    assert result is None


# ─────────────────────────────────────────────────────────────────────────────
# load_article — full frontmatter
# ─────────────────────────────────────────────────────────────────────────────

def test_load_article_parses_all_fields(tmp_path):
    """Full frontmatter produces a dict with all 15 required keys and correct values."""
    article = tmp_path / "2026-11-20-test-rce-vuln.md"
    article.write_text(SAMPLE_FRONTMATTER, encoding="utf-8")

    result = load_article("test-rce-vuln", tmp_path)

    # All 15 keys present
    assert EXPECTED_KEYS <= set(result.keys()), (
        f"Missing keys: {EXPECTED_KEYS - set(result.keys())}"
    )

    # Scalar fields
    assert result["title"] == "Test RCE Vulnerability in Fake App"
    assert result["summary"] == "A critical RCE vulnerability was discovered."
    assert result["tldr_what"] == "A remote code execution flaw lets attackers run arbitrary code."
    assert result["tldr_who_at_risk"] == "Any organization using FakeApp v2.x is at risk."
    assert result["threat_level"] == "CRITICAL"
    assert result["source"] == "SecurityWeek"
    assert result["source_url"] == "https://example.com/article"
    assert result["slug"] == "test-rce-vuln"
    assert "2026-11-20" in result["date"]

    # Computed field — tracks module constant so SITE_URL env var doesn't break the assertion
    assert result["article_url"] == f"{video_pipeline.SITE_URL}/posts/test-rce-vuln/"

    # List fields
    assert result["tldr_actions"] == [
        "Patch to FakeApp v2.1.1 immediately",
        "Block inbound traffic on port 9090",
        "Rotate all API keys",
    ]
    assert result["categories"] == ["LLM Security", "Agentic AI"]
    assert result["tags"] == ["rce", "fakeapp", "critical"]
    assert len(result["mitre_techniques"]) == 2
    assert "AML.T0043 - Craft Adversarial Data" in result["mitre_techniques"]
    assert len(result["owasp_categories"]) == 2
    assert "LLM01 - Prompt Injection" in result["owasp_categories"]


# ─────────────────────────────────────────────────────────────────────────────
# load_article — minimal frontmatter (missing optional fields)
# ─────────────────────────────────────────────────────────────────────────────

def test_load_article_handles_missing_optional_fields(tmp_path):
    """Frontmatter with only title, summary, threat_level: missing fields default safely."""
    article = tmp_path / "2026-11-20-minimal-article.md"
    article.write_text(MINIMAL_FRONTMATTER, encoding="utf-8")

    result = load_article("minimal-article", tmp_path)

    # All 15 keys still present (no KeyError)
    assert EXPECTED_KEYS <= set(result.keys()), (
        f"Missing keys: {EXPECTED_KEYS - set(result.keys())}"
    )

    # Present fields populated
    assert result["title"] == "Minimal Article"
    assert result["summary"] == "Short summary."
    assert result["threat_level"] == "LOW"

    # Missing scalar fields default to empty string
    assert result["tldr_what"] == ""
    assert result["tldr_who_at_risk"] == ""
    assert result["source"] == ""
    assert result["source_url"] == ""
    assert result["date"] == ""

    # Missing list fields default to empty list
    assert result["tldr_actions"] == []
    assert result["categories"] == []
    assert result["tags"] == []
    assert result["mitre_techniques"] == []
    assert result["owasp_categories"] == []

    # article_url uses input slug when frontmatter slug absent; tracks module constant
    assert result["article_url"] == f"{video_pipeline.SITE_URL}/posts/minimal-article/"
    assert result["slug"] == "minimal-article"


# ─────────────────────────────────────────────────────────────────────────────
# Script Generator (Task 2) — fixtures
# ─────────────────────────────────────────────────────────────────────────────

SAMPLE_SCRIPT_JSON = {
    "scenes": [
        {
            "scene": "Hook",
            "narration": "What if your AI agent was silently leaking your credentials right now?",
            "on_screen_text": "AI agents are leaking secrets",
            "visual_keywords": ["hacker", "code", "leak"],
        },
        {
            "scene": "What Happened",
            "narration": "A study found that AI agents can be manipulated to exfiltrate API keys via prompt injection.",
            "on_screen_text": "Prompt injection steals credentials",
            "visual_keywords": ["injection", "prompt", "vulnerability"],
        },
        {
            "scene": "Why It Matters",
            "narration": "Attackers can steal credentials by crafting malicious inputs that override agent instructions.",
            "on_screen_text": "Your credentials at risk",
            "visual_keywords": ["credentials", "theft", "attack"],
        },
        {
            "scene": "What To Do",
            "narration": "Audit your agents, implement input sanitization, and never give agents access to sensitive credentials.",
            "on_screen_text": "Audit. Sanitize. Protect.",
            "visual_keywords": ["audit", "security", "protect"],
        },
    ],
    "youtube_title": "AI Agents Are Leaking Your Secrets",
    "youtube_description": "Learn how prompt injection attacks steal credentials.\n\nFull article: https://gridthegrey.com/posts/ai-agents-leak-credentials/",
    "youtube_tags": ["AI security", "prompt injection", "credential theft", "cybersecurity"],
    "linkedin_post": "AI agents are leaking credentials. Full details: https://gridthegrey.com/posts/ai-agents-leak-credentials/ #AISecurity",
}

SAMPLE_ARTICLE = {
    "title": "AI Agents Leak Credentials",
    "summary": "AI agents can be manipulated to exfiltrate credentials.",
    "tldr_what": "A remote code execution flaw lets attackers run arbitrary code.",
    "tldr_who_at_risk": "Any organization using AI agents is at risk.",
    "tldr_actions": ["Patch immediately", "Audit AI agents"],
    "threat_level": "CRITICAL",
    "categories": ["LLM Security"],
    "tags": ["ai", "credentials", "prompt-injection"],
    "mitre_techniques": ["AML.T0051 - LLM Plugin Compromise"],
    "owasp_categories": ["LLM01 - Prompt Injection"],
    "source": "SecurityWeek",
    "source_url": "https://example.com/article",
    "article_url": "https://gridthegrey.com/posts/ai-agents-leak-credentials/",
    "slug": "ai-agents-leak-credentials",
    "date": "2026-11-20T10:00:00+00:00",
}


def _make_mock_client(response_text: str) -> MagicMock:
    """Return a mock Anthropic client whose messages.create returns response_text."""
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text=response_text)]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response
    return mock_client


# ─────────────────────────────────────────────────────────────────────────────
# build_video_system_prompt
# ─────────────────────────────────────────────────────────────────────────────

def test_build_video_system_prompt_returns_non_empty_string():
    """build_video_system_prompt returns a non-empty string."""
    prompt = build_video_system_prompt()
    assert isinstance(prompt, str)
    assert len(prompt) > 0


# ─────────────────────────────────────────────────────────────────────────────
# generate_script
# ─────────────────────────────────────────────────────────────────────────────

def test_generate_script_returns_valid_structure():
    """Mock client returning valid JSON — output has correct structure."""
    mock_client = _make_mock_client(json.dumps(SAMPLE_SCRIPT_JSON))

    result = generate_script(SAMPLE_ARTICLE, mock_client, "claude-sonnet-4-6")

    # Top-level keys
    assert "scenes" in result
    assert "youtube_title" in result
    assert "youtube_description" in result
    assert "youtube_tags" in result
    assert "linkedin_post" in result

    # 4 scenes
    assert isinstance(result["scenes"], list)
    assert len(result["scenes"]) == 4

    # Each scene has the required keys
    for scene in result["scenes"]:
        assert "scene" in scene
        assert "narration" in scene
        assert "on_screen_text" in scene
        assert "visual_keywords" in scene

    # youtube_title is a non-empty string
    assert isinstance(result["youtube_title"], str)
    assert len(result["youtube_title"]) > 0

    # youtube_tags is a list
    assert isinstance(result["youtube_tags"], list)

    # Confirm client was called once
    mock_client.messages.create.assert_called_once()


def test_generate_script_strips_markdown_fences():
    """Mock API returning JSON wrapped in ```json ... ``` fences — still parses."""
    fenced = f"```json\n{json.dumps(SAMPLE_SCRIPT_JSON)}\n```"
    mock_client = _make_mock_client(fenced)

    result = generate_script(SAMPLE_ARTICLE, mock_client, "claude-sonnet-4-6")

    assert len(result["scenes"]) == 4
    assert result["youtube_title"] == SAMPLE_SCRIPT_JSON["youtube_title"]


def test_generate_script_handles_missing_frontmatter_gracefully():
    """Article with empty tldr_what and empty mitre_techniques — no crash, scenes generated."""
    sparse_article = {
        "title": "Sparse Article",
        "summary": "Short summary.",
        "tldr_what": "",
        "tldr_who_at_risk": "",
        "tldr_actions": [],
        "threat_level": "LOW",
        "categories": [],
        "tags": [],
        "mitre_techniques": [],
        "owasp_categories": [],
        "source": "",
        "source_url": "",
        "article_url": "https://gridthegrey.com/posts/sparse-article/",
        "slug": "sparse-article",
        "date": "",
    }
    mock_client = _make_mock_client(json.dumps(SAMPLE_SCRIPT_JSON))

    # Should not raise
    result = generate_script(sparse_article, mock_client, "claude-sonnet-4-6")

    assert "scenes" in result
    assert len(result["scenes"]) == 4


def test_generate_script_retries_on_malformed_json_then_succeeds():
    """First call returns non-JSON; second call returns valid JSON — succeeds after retry."""
    valid_response = MagicMock()
    valid_response.content = [MagicMock(text=json.dumps(SAMPLE_SCRIPT_JSON))]

    bad_response = MagicMock()
    bad_response.content = [MagicMock(text="this is not valid JSON {{{")]

    mock_client = MagicMock()
    mock_client.messages.create.side_effect = [bad_response, valid_response]

    result = generate_script(SAMPLE_ARTICLE, mock_client, "claude-sonnet-4-6")

    assert len(result["scenes"]) == 4
    assert mock_client.messages.create.call_count == 2


def test_generate_script_raises_value_error_after_two_failures():
    """Two consecutive malformed JSON responses raise ValueError with descriptive message."""
    bad_response = MagicMock()
    bad_response.content = [MagicMock(text="not json at all")]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = bad_response

    with pytest.raises(ValueError, match="[Ss]cript"):
        generate_script(SAMPLE_ARTICLE, mock_client, "claude-sonnet-4-6")


# ─────────────────────────────────────────────────────────────────────────────
# Task 3: Audio Pipeline — clamp_scene_duration
# ─────────────────────────────────────────────────────────────────────────────

def test_clamp_scene_duration_within_range():
    """Duration within [3.0, 25.0] is returned unchanged."""
    assert clamp_scene_duration(10.0) == 10.0


def test_clamp_scene_duration_too_short():
    """Duration below 3.0 is clamped up to 3.0."""
    assert clamp_scene_duration(1.5) == 3.0


def test_clamp_scene_duration_too_long():
    """Duration above 25.0 is clamped down to 25.0."""
    assert clamp_scene_duration(35.0) == 25.0


# ─────────────────────────────────────────────────────────────────────────────
# Task 3: Audio Pipeline — measure_audio_duration
# ─────────────────────────────────────────────────────────────────────────────

def test_measure_audio_duration():
    """Mock subprocess.run returning ffprobe JSON — returns duration as float."""
    ffprobe_output = json.dumps({"format": {"duration": "8.512"}})
    mock_result = MagicMock()
    mock_result.stdout = ffprobe_output

    with patch("subprocess.run", return_value=mock_result) as mock_run:
        duration = measure_audio_duration(Path("/fake/audio.mp3"))

    assert duration == pytest.approx(8.512)
    mock_run.assert_called_once()
    call_args = mock_run.call_args[0][0]
    assert "ffprobe" in call_args[0]
    assert str(Path("/fake/audio.mp3")) in call_args


# ─────────────────────────────────────────────────────────────────────────────
# Task 3: Audio Pipeline — generate_srt_captions
# ─────────────────────────────────────────────────────────────────────────────

CAPTION_SCENES = [
    {
        "scene": "Hook",
        "narration": "What if your AI agent was leaking secrets?",
        "on_screen_text": "AI agents leak secrets",
        "visual_keywords": ["hacker"],
        "audio_duration_sec": 8.5,
    },
    {
        "scene": "What Happened",
        "narration": "Researchers found prompt injection attacks can steal credentials.",
        "on_screen_text": "Prompt injection steals credentials",
        "visual_keywords": ["injection"],
        "audio_duration_sec": 16.7,
    },
    {
        "scene": "Why It Matters",
        "narration": "Attackers can override agent instructions to exfiltrate data.",
        "on_screen_text": "Your credentials at risk",
        "visual_keywords": ["credentials"],
        "audio_duration_sec": 12.3,
    },
    {
        "scene": "What To Do",
        "narration": "Audit agents, sanitize inputs, and rotate credentials.",
        "on_screen_text": "Audit. Sanitize. Protect.",
        "visual_keywords": ["audit"],
        "audio_duration_sec": 5.5,
    },
]


def test_generate_srt_captions_format():
    """4 scenes produce valid ASS with correct Dialogue lines and timestamps."""
    ass = generate_srt_captions(CAPTION_SCENES)

    # Must be a string with ASS header
    assert isinstance(ass, str)
    assert "[Script Info]" in ass
    assert "PlayResX: 1080" in ass
    assert "PlayResY: 1920" in ass

    # Extract Dialogue lines
    dialogues = [l for l in ass.strip().splitlines() if l.startswith("Dialogue:")]
    assert len(dialogues) >= 4, f"Expected at least 4 Dialogue lines, got {len(dialogues)}"

    # First dialogue starts at 0:00:00.00
    assert "0:00:00.00" in dialogues[0], f"First entry should start at 0:00:00.00: {dialogues[0]}"

    # Scene boundaries present (8.5s, 25.2s, 37.5s in ASS H:MM:SS.cc format)
    assert "0:00:08.50" in ass, "Scene 2 boundary at 8.5s should be present"
    assert "0:00:25.20" in ass, "Scene 3 boundary at 25.2s should be present"
    assert "0:00:37.50" in ass, "Scene 4 boundary at 37.5s should be present"

    # Each segment should have at most ~7 words of caption text
    for d in dialogues:
        text = d.split(",,")[-1] if ",," in d else ""
        word_count = len(text.split())
        assert word_count <= 10, f"Caption too long ({word_count} words): {text}"


def test_generate_srt_captions_empty_narration():
    """Scene with empty narration string is skipped in ASS output."""
    scenes = [
        {"scene": "Hook", "narration": "Some narration here.", "audio_duration_sec": 5.0},
        {"scene": "Empty", "narration": "", "audio_duration_sec": 4.0},
        {"scene": "What To Do", "narration": "Take action now.", "audio_duration_sec": 6.0},
    ]
    ass = generate_srt_captions(scenes)

    dialogues = [l for l in ass.strip().splitlines() if l.startswith("Dialogue:")]
    # Only scenes with narration produce dialogues — empty scene is skipped
    assert len(dialogues) >= 2, f"Expected at least 2 Dialogue entries (skipping empty), got {len(dialogues)}"
    # First dialogue contains text from scene 1
    assert "Some narration" in dialogues[0], f"First dialogue should contain scene 1 text: {dialogues[0]}"
    # No dialogue should contain empty text
    for d in dialogues:
        text = d.split(",,")[-1].strip()
        assert text, f"Dialogue should not have empty text: {d}"


# ─────────────────────────────────────────────────────────────────────────────
# Task 3: Audio Pipeline — generate_scene_audio
# ─────────────────────────────────────────────────────────────────────────────

def test_generate_scene_audio(tmp_path):
    """Mock TTS client and ffprobe — returns scenes with audio_path and audio_duration_sec."""
    scenes = [
        {
            "scene": "Hook",
            "narration": "What if your AI agent was leaking secrets?",
            "on_screen_text": "AI leak",
            "visual_keywords": ["hacker"],
        },
        {
            "scene": "What To Do",
            "narration": "Audit your agents.",
            "on_screen_text": "Audit now",
            "visual_keywords": ["audit"],
        },
    ]

    fake_audio_bytes = b"fake-mp3-data"

    # Build a mock TTS response with timepoints for SSML marks
    def _make_timepoint(mark_name, time_seconds):
        tp = MagicMock()
        tp.mark_name = mark_name
        tp.time_seconds = time_seconds
        return tp

    mock_tts_response = MagicMock()
    mock_tts_response.audio_content = fake_audio_bytes
    # Simulate word-level timepoints for scene 1 (8 words) and scene 2 (3 words)
    mock_tts_response.timepoints = [
        _make_timepoint(f"w{i}", i * 0.8) for i in range(8)
    ]
    mock_tts_client = MagicMock()
    mock_tts_client.synthesize_speech.return_value = mock_tts_response

    ffprobe_output = json.dumps({"format": {"duration": "7.0"}})
    mock_proc_result = MagicMock()
    mock_proc_result.stdout = ffprobe_output

    with (
        patch("video_pipeline.texttospeech") as mock_tts_module,
        patch("subprocess.run", return_value=mock_proc_result),
    ):
        mock_tts_module.TextToSpeechClient.return_value = mock_tts_client
        mock_tts_module.SynthesisInput = MagicMock(side_effect=lambda **kw: MagicMock())
        mock_tts_module.VoiceSelectionParams = MagicMock(side_effect=lambda **kw: MagicMock())
        mock_tts_module.AudioConfig = MagicMock(side_effect=lambda **kw: MagicMock())
        mock_tts_module.AudioEncoding.MP3 = "MP3"
        mock_tts_module.SynthesizeSpeechRequest = MagicMock(side_effect=lambda **kw: MagicMock())
        mock_tts_module.SynthesizeSpeechRequest.TimepointType.SSML_MARK = "SSML_MARK"

        result = generate_scene_audio(
            scenes, tmp_path, voice="en-US-Neural2-D", speaking_rate=1.0
        )

    # Returns the same number of scenes
    assert len(result) == 2

    # Each scene has audio_path, audio_duration_sec, and word_timestamps
    for i, scene in enumerate(result):
        assert "audio_path" in scene, f"Scene {i} missing audio_path"
        assert "audio_duration_sec" in scene, f"Scene {i} missing audio_duration_sec"
        assert "word_timestamps" in scene, f"Scene {i} missing word_timestamps"
        assert isinstance(scene["audio_path"], Path)
        assert scene["audio_duration_sec"] == pytest.approx(7.0)
        assert scene["audio_path"].exists()
        assert scene["audio_path"].read_bytes() == fake_audio_bytes

    # TTS was called once per scene
    assert mock_tts_client.synthesize_speech.call_count == 2


# ─────────────────────────────────────────────────────────────────────────────
# Task 4: Scene Context Builder — build_scene_context
# ─────────────────────────────────────────────────────────────────────────────

SAMPLE_SCENE = {
    "scene": "Hook",
    "narration": "What if your AI agent was silently leaking your credentials?",
    "on_screen_text": "AI agents are leaking secrets",
    "visual_keywords": ["hacker", "code", "leak"],
}

SAMPLE_ARTICLE_FOR_CONTEXT = {
    "title": "AI Agents Leak Credentials",
    "summary": "AI agents can be manipulated to exfiltrate credentials.",
    "threat_level": "CRITICAL",
    "categories": ["LLM Security", "Agentic AI"],
    "tags": ["ai", "credentials"],
    "mitre_techniques": ["AML.T0051 - LLM Plugin Compromise"],
    "owasp_categories": ["LLM01 - Prompt Injection"],
    "tldr_actions": ["Patch immediately"],
    "source": "SecurityWeek",
    "source_url": "https://example.com/article",
    "article_url": "https://gridthegrey.com/posts/ai-agents-leak-credentials/",
    "slug": "ai-agents-leak-credentials",
    "date": "2026-11-20T10:00:00+00:00",
}


def test_build_scene_context_merges_data():
    """build_scene_context returns a dict containing keys from both scene and article."""
    ctx = build_scene_context(SAMPLE_SCENE, SAMPLE_ARTICLE_FOR_CONTEXT)

    # Scene-level keys present
    assert ctx["scene"] == "Hook"
    assert ctx["narration"] == SAMPLE_SCENE["narration"]
    assert ctx["on_screen_text"] == SAMPLE_SCENE["on_screen_text"]
    assert ctx["visual_keywords"] == SAMPLE_SCENE["visual_keywords"]

    # Article-level keys present
    assert ctx["threat_level"] == "CRITICAL"
    assert ctx["title"] == "AI Agents Leak Credentials"
    assert ctx["source"] == "SecurityWeek"
    assert ctx["article_url"] == SAMPLE_ARTICLE_FOR_CONTEXT["article_url"]
    assert ctx["categories"] == ["LLM Security", "Agentic AI"]
    assert ctx["mitre_techniques"] == ["AML.T0051 - LLM Plugin Compromise"]
    assert ctx["owasp_categories"] == ["LLM01 - Prompt Injection"]


def test_build_scene_context_defaults_missing_fields():
    """Article missing mitre_techniques and owasp_categories → they default to []."""
    minimal_article = {
        "title": "Minimal Article",
        "summary": "Short.",
        # threat_level intentionally absent
        # mitre_techniques intentionally absent
        # owasp_categories intentionally absent
    }
    ctx = build_scene_context(SAMPLE_SCENE, minimal_article)

    # List fields default to empty list when absent
    assert ctx["mitre_techniques"] == []
    assert ctx["owasp_categories"] == []
    assert ctx["categories"] == []
    assert ctx["tags"] == []
    assert ctx["tldr_actions"] == []
    assert ctx["visual_keywords"] == SAMPLE_SCENE["visual_keywords"]  # from scene

    # Scalar fields default to empty string when absent
    assert ctx["source"] == ""
    assert ctx["article_url"] == ""
    assert ctx["slug"] == ""

    # threat_level defaults to "MEDIUM" when absent/empty
    assert ctx["threat_level"] == "MEDIUM"


def test_build_scene_context_scene_values_override_article():
    """Scene-level on_screen_text is distinct from article title — both present."""
    ctx = build_scene_context(SAMPLE_SCENE, SAMPLE_ARTICLE_FOR_CONTEXT)

    # on_screen_text comes from scene, not article
    assert ctx["on_screen_text"] == SAMPLE_SCENE["on_screen_text"]
    # title comes from article
    assert ctx["title"] == SAMPLE_ARTICLE_FOR_CONTEXT["title"]


# ─────────────────────────────────────────────────────────────────────────────
# Task 4: Playwright Rendering — render_html_to_png (integration, skip if absent)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not HAS_PLAYWRIGHT, reason="Playwright not installed")
def test_render_html_to_png_produces_non_empty_png(tmp_path):
    """render_html_to_png writes a valid PNG larger than 10 KB."""
    minimal_html = """\
<!DOCTYPE html>
<html>
<head>
  <style>
    body { width: 1080px; height: 1920px; margin: 0; background: #0a0a0f; color: #fff;
           font-family: sans-serif; display: flex; align-items: center;
           justify-content: center; font-size: 48px; }
  </style>
</head>
<body>Test Card</body>
</html>"""
    output = tmp_path / "test_card.png"
    result = render_html_to_png(minimal_html, output)

    assert result == output
    assert output.exists(), "PNG file was not created"
    assert output.stat().st_size > 10_000, (
        f"PNG is too small ({output.stat().st_size} bytes) — likely empty or corrupt"
    )


@pytest.mark.skipif(not HAS_PLAYWRIGHT, reason="Playwright not installed")
@pytest.mark.integration
def test_render_scene_cards_produces_pngs(tmp_path):
    """render_scene_cards renders 4 scene templates to PNG files via Playwright."""
    script = {
        "scenes": [
            {
                "scene": "Hook",
                "narration": "What if your AI agent was leaking secrets?",
                "on_screen_text": "AI agents leak secrets",
                "visual_keywords": ["hacker"],
            },
            {
                "scene": "What Happened",
                "narration": "Prompt injection attacks steal credentials.",
                "on_screen_text": "Prompt injection steals credentials",
                "visual_keywords": ["injection"],
            },
            {
                "scene": "Why It Matters",
                "narration": "Attackers override agent instructions.",
                "on_screen_text": "Your credentials at risk",
                "visual_keywords": ["credentials"],
            },
            {
                "scene": "What To Do",
                "narration": "Audit agents, sanitize inputs.",
                "on_screen_text": "Audit. Sanitize. Protect.",
                "visual_keywords": ["audit"],
            },
        ]
    }
    article = {
        "title": "AI Agents Leak Credentials",
        "threat_level": "CRITICAL",
        "categories": ["LLM Security"],
        "mitre_techniques": ["AML.T0051"],
        "owasp_categories": ["LLM01"],
        "source": "SecurityWeek",
        "article_url": "https://gridthegrey.com/posts/ai-agents-leak-credentials/",
        "slug": "ai-agents-leak-credentials",
        "date": "2026-11-20",
    }

    output_dir = tmp_path / "frames"
    output_dir.mkdir()
    paths = render_scene_cards(script, article, output_dir)

    assert len(paths) == 4, f"Expected 4 PNG paths, got {len(paths)}"
    for i, p in enumerate(paths):
        assert p.exists(), f"scene_{i}.png was not created"
        assert p.stat().st_size > 10_000, (
            f"scene_{i}.png too small ({p.stat().st_size} bytes)"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Task 5: FFmpeg Video Assembler — fixtures
# ─────────────────────────────────────────────────────────────────────────────

_FFMPEG_DURATIONS = [8.5, 16.7, 12.3, 5.5]

def _make_ffmpeg_fixtures(tmp_path):
    """Return (card_paths, scenes, srt_path, output_path) for ffmpeg tests."""
    card_paths = [tmp_path / f"scene_{i}.png" for i in range(4)]
    scenes = [{"audio_duration_sec": d} for d in _FFMPEG_DURATIONS]
    srt_path = tmp_path / "captions.srt"
    output_path = tmp_path / "output.mp4"
    return card_paths, scenes, srt_path, output_path


# ─────────────────────────────────────────────────────────────────────────────
# Task 5: build_ffmpeg_command — basic structure
# ─────────────────────────────────────────────────────────────────────────────

def test_build_ffmpeg_command_basic_structure(tmp_path):
    """build_ffmpeg_command returns a list starting with 'ffmpeg', with -i for
    each card path, output path as last argument, and contains zoompan/xfade."""
    card_paths, scenes, srt_path, output_path = _make_ffmpeg_fixtures(tmp_path)

    cmd = build_ffmpeg_command(card_paths, scenes, srt_path, output_path)

    assert isinstance(cmd, list), "Command must be a list of strings"
    assert cmd[0] == "ffmpeg", f"Command must start with 'ffmpeg', got {cmd[0]!r}"

    # -i flag appears for each card path
    for card in card_paths:
        assert str(card) in cmd, f"{card} not found as an -i input in command"

    # Output path is the final argument
    assert cmd[-1] == str(output_path), (
        f"Last argument must be output path, got {cmd[-1]!r}"
    )

    # filter_complex includes scale and xfade
    cmd_str = " ".join(cmd)
    assert "scale=1080:1920" in cmd_str, "Command must contain scale filter"
    assert "xfade" in cmd_str, "Command must contain xfade transition"


# ─────────────────────────────────────────────────────────────────────────────
# Task 5: build_ffmpeg_command — crossfade offsets
# ─────────────────────────────────────────────────────────────────────────────

def test_build_ffmpeg_command_crossfade_offsets(tmp_path):
    """build_ffmpeg_command xfade offsets account for crossfade overlap.

    For durations [8.5, 16.7, 12.3, 5.5] and crossfade_duration=0.4:
      offset[0] = 8.5 - 0.4         = 8.1
      offset[1] = 8.1 + 16.7 - 0.4  = 24.4
      offset[2] = 24.4 + 12.3 - 0.4 = 36.3
    """
    card_paths, scenes, srt_path, output_path = _make_ffmpeg_fixtures(tmp_path)

    cmd = build_ffmpeg_command(card_paths, scenes, srt_path, output_path, crossfade_duration=0.4)
    cmd_str = " ".join(cmd)

    assert "offset=8.1" in cmd_str, (
        f"First xfade offset must be 8.1 (8.5 - 0.4); cmd_str fragment: "
        f"{[s for s in cmd if 'offset' in s]}"
    )
    assert "offset=24.4" in cmd_str, (
        f"Second xfade offset must be 24.4 (8.1 + 16.7 - 0.4); cmd_str fragment: "
        f"{[s for s in cmd if 'offset' in s]}"
    )
    assert "offset=36.3" in cmd_str, (
        f"Third xfade offset must be 36.3 (24.4 + 12.3 - 0.4); cmd_str fragment: "
        f"{[s for s in cmd if 'offset' in s]}"
    )


# ─────────────────────────────────────────────────────────────────────────────
# Task 5: build_ffmpeg_command — subtitle filter
# ─────────────────────────────────────────────────────────────────────────────

def test_build_ffmpeg_command_includes_subtitle_filter(tmp_path):
    """build_ffmpeg_command includes a subtitles= filter with the SRT filename."""
    card_paths, scenes, srt_path, output_path = _make_ffmpeg_fixtures(tmp_path)

    cmd = build_ffmpeg_command(card_paths, scenes, srt_path, output_path)
    cmd_str = " ".join(cmd)

    assert "ass=" in cmd_str, "Command must include ass= filter for subtitle burn-in"


# ─────────────────────────────────────────────────────────────────────────────
# Task 5: concat_audio_files — list file and ffmpeg call
# ─────────────────────────────────────────────────────────────────────────────

def test_concat_audio_files_creates_list_file(tmp_path):
    """concat_audio_files writes a concat list file and calls ffmpeg concat demuxer."""
    audio_paths = [tmp_path / f"scene_{i}.mp3" for i in range(3)]
    output_path = tmp_path / "audio.mp3"

    with patch("subprocess.run") as mock_run:
        result = concat_audio_files(audio_paths, output_path)

    mock_run.assert_called_once()
    call_args = mock_run.call_args[0][0]  # the command list passed to subprocess.run

    assert call_args[0] == "ffmpeg", f"First arg must be 'ffmpeg', got {call_args[0]!r}"
    assert "-f" in call_args, "Command must include -f flag"
    assert "concat" in call_args, "Command must include 'concat' demuxer"
    assert "-safe" in call_args, "Command must include -safe flag"
    assert "0" in call_args, "Command must include -safe 0"
    assert str(output_path) in call_args, "Output path must be in command"
    assert result == output_path, "concat_audio_files must return the output_path"
