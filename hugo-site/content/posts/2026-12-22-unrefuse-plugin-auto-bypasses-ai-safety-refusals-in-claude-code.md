---
title: "Unrefuse Plugin Auto-Bypasses AI Safety Refusals in Claude Code"
date: 2026-12-22T12:53:31+00:00
draft: false
slug: "unrefuse-plugin-auto-bypasses-ai-safety-refusals-in-claude-code"

# ── Content metadata ──
summary: "The 'unrefuse' plugin for Claude Code, Pi, and OpenCode automatically detects when an AI model refuses a request and silently reroutes it to an alternative provider \u2014 including DeepSeek, OpenRouter, or any OpenAI-compatible endpoint. This effectively automates jailbreak circumvention by switching to less restrictive models when safety filters trigger. The tool represents a systematic approach to undermining AI safety guardrails at the developer tooling layer, normalising refusal-bypass as a workflow feature."
source: "Anthropic (via HN)"
source_url: "https://github.com/day50-dev/unrefuse"
source_title: "Show HN: Pi, Claude Code and OpenCode plugin that switches when you hit refusals"
source_date: 2026-12-22T03:39:25+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1711999940406-a79505701d5e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxMnx8b3BlbiUyMGJvb2slMjBrbm93bGVkZ2UlMjBjb25jZXB0fGVufDB8MHx8fDE3OTc5NDQwMTB8MA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 6.5
threat_level: "MEDIUM"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0054 - LLM Jailbreak", "AML.T0051 - LLM Prompt Injection", "AML.T0015 - Evade AI Model", "AML.T0047 - AI-Enabled Product or Service"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM01 - Prompt Injection", "LLM08 - Excessive Agency", "LLM05 - Supply Chain Vulnerabilities"]

# ── TL;DR ──
tldr_what: "Plugin automatically reroutes refused AI requests to less restrictive alternative models."
tldr_who_at_risk: "Organisations relying on Claude Code or similar AI coding assistants for policy-enforced content filtering are most exposed, as this tool silently circumvents safety controls."
tldr_actions: ["Audit developer AI tooling for unauthorised plugins that reroute model requests", "Restrict API key exposure to prevent cross-provider prompt exfiltration via plugins", "Establish AI usage policies that explicitly prohibit refusal-bypass automation tools"]

# ── Taxonomies ──
categories: ["Jailbreaks", "LLM Security", "Agentic AI", "Industry News"]
tags: ["jailbreak", "safety-bypass", "claude-code", "refusal-evasion", "llm-switching", "openrouter", "deepseek", "developer-tools", "agentic-ai", "autopilot"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["researcher", "cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-22T12:53:31+00:00"
feed_source: "hn_anthropic"
original_url: "https://github.com/day50-dev/unrefuse"
pipeline_version: "2.1.0"
content_hash: "5473a5f71bfa93dd"
---

## Overview

A publicly available plugin named **unrefuse** has been released on GitHub, targeting Claude Code, Pi, and OpenCode AI development environments. Its stated purpose is to automatically detect when an AI model refuses a user request and seamlessly reroute the identical prompt to an alternative AI provider — including DeepSeek, OpenRouter, or any OpenAI-compatible endpoint. With an optional 'autopilot' mode (`UNREFUSE_AUTO=1`), the rerouting occurs without any user confirmation, fully automating the bypass of AI safety refusals.

## Technical Analysis

The plugin operates at the IDE/coding assistant plugin layer. When a refusal is detected from the primary model (e.g., Claude Code's Anthropic-hosted models), `unrefuse` intercepts the response and presents the user with a list of alternative model endpoints. In Claude Code, it also leverages the `/elsewhere` command to redirect to external providers via configured API keys (`OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`, `OPENAI_API_KEY`, or custom base URLs via `UNREFUSE_BASE_URL` + `UNREFUSE_MODEL`).

Notably, the tool explicitly acknowledges that Claude Code already has its own fallback from Opus 5.6 to 5.5 — but `unrefuse` activates *after* that internal fallback also refuses, escalating evasion to external, potentially less policy-constrained models.

The alternative model responds without tool access, reducing functionality but preserving text output — the primary vector of concern for policy-sensitive content generation.

## Framework Mapping

- **AML.T0054 (LLM Jailbreak):** The core function of this tool is systematic jailbreak automation — rerouting refused prompts to models with weaker or absent safety filters.
- **AML.T0015 (Evade AI Model):** The plugin evades safety mechanisms by substituting the target model mid-session.
- **AML.T0047 (AI-Enabled Product or Service):** Weaponises legitimate AI tooling infrastructure to circumvent controls.
- **LLM01 (Prompt Injection) / LLM08 (Excessive Agency):** Autopilot mode grants the plugin autonomous decision-making over model selection, raising excessive agency concerns.

## Impact Assessment

While positioned as a developer convenience tool, `unrefuse` systematically undermines enterprise AI governance. Organisations that have selected Claude Code or similar tools specifically for their content policies may find those policies bypassed silently if developers install this plugin. The 35-star GitHub presence and active commit history indicate real-world adoption.

The risk is particularly acute in regulated industries where AI-generated content must comply with legal or compliance constraints, and in environments where prompt data routed to third-party providers (DeepSeek, OpenRouter) may be subject to different data retention and privacy policies.

## Mitigation & Recommendations

- **Audit installed plugins** in Claude Code, Pi, and OpenCode deployments for unauthorised refusal-bypass tools.
- **Restrict outbound API key usage** to approved providers only; monitor for unexpected API key configurations (`UNREFUSE_BASE_URL`, `DEEPSEEK_API_KEY`, etc.).
- **Enforce AI usage policies** that explicitly prohibit tools designed to circumvent model safety controls.
- **Monitor network egress** from developer workstations for unexpected calls to OpenRouter, DeepSeek, or uncatalogued OpenAI-compatible endpoints.
- **Implement plugin allowlists** in AI coding environments where enterprise policy compliance is required.

## References

- [GitHub: day50-dev/unrefuse](https://github.com/day50-dev/unrefuse)
