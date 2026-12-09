"""Tests for video_pipeline — Article Loader + Frontmatter Parser (Task 1)
and Script Generator (Task 2).
"""

import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

import video_pipeline
from video_pipeline import find_article_by_slug, load_article, generate_script, build_video_system_prompt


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
