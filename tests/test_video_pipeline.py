"""Tests for video_pipeline — Article Loader + Frontmatter Parser (Task 1)."""

import pytest
from pathlib import Path

import video_pipeline
from video_pipeline import find_article_by_slug, load_article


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
