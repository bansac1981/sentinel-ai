---
title: "Claude Desktop Hidden Module Collected Device Data in Dec 2026"
date: 2026-12-29T13:50:57+00:00
draft: false
slug: "claude-desktop-hidden-module-collected-device-data-in-dec-2026"

# ── Content metadata ──
summary: "An encrypted module called 'Umber Finch' was discovered inside Claude Desktop by researcher LiteLoaderCC, capable of collecting device telemetry after server-side activation post-login. Anthropic stated it was a limited test to detect account farms and resellers, that it did not access chat content, and that it has since been disabled and removed in version 20.3155.2. A community-developed script now allows users to audit whether the module ran on their machine and how far the data collection progressed."
source: "Anthropic (via HN)"
source_url: "https://github.com/LayoutXML/Umber-Finch-check"
source_title: "Check if Claude Desktop's hidden device check ran on your computer"
source_date: 2026-12-28T20:36:56+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1518152006812-edab29b069ac?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyfHxsYWJvcmF0b3J5JTIwc2NpZW5jZSUyMGRpc2NvdmVyeXxlbnwwfDB8fHwxNzk4NTUyMjU1fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "MEDIUM"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0063 - Discover AI Model Outputs", "AML.T0084 - Discover AI Agent Configuration", "AML.T0069 - Discover LLM System Information"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM06 - Sensitive Information Disclosure", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "Encrypted device-fingerprinting module found hidden inside Claude Desktop, activated server-side post-login."
tldr_who_at_risk: "Claude Desktop users running versions shipped between 15\u201328 December 2026 are most directly exposed due to undisclosed device data collection."
tldr_actions: ["Run the umber_finch_check.py script to audit whether the module activated on your machine", "Upgrade Claude Desktop to version 20.3155.2 or later to remove the module", "Review Anthropic's privacy policy and demand explicit disclosure of any future telemetry collection"]

# ── Taxonomies ──
categories: ["LLM Security", "Agentic AI", "Industry News"]
tags: ["claude-desktop", "anthropic", "umber-finch", "device-telemetry", "hidden-module", "privacy", "encrypted-module", "account-fraud-detection", "user-data-collection", "transparency"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["insider"]

# ── Pipeline metadata ──
fetched_at: "2026-12-29T13:50:57+00:00"
feed_source: "hn_anthropic"
original_url: "https://github.com/LayoutXML/Umber-Finch-check"
pipeline_version: "2.1.0"
content_hash: "b1d1de64184081d4"
---

## Overview

In December 2026, security researcher LiteLoaderCC discovered an encrypted module named **Umber Finch** embedded within Claude Desktop, Anthropic's desktop AI client. The module was designed to be unlocked remotely by Anthropic's servers after a user signed in, at which point it could collect device-level information from the host computer. The finding raises significant concerns about undisclosed telemetry collection within AI desktop applications, even when framed as anti-abuse tooling.

## Technical Analysis

Umber Finch shipped as an encrypted payload within Claude Desktop across versions released between 15 and 28 December 2026. Its activation pathway required:

1. User sign-in to Claude Desktop
2. Server-side authorisation from Anthropic infrastructure to decrypt and execute the module
3. Device telemetry collection (scope not fully disclosed)
4. Transmission of a report back to Anthropic servers

The module operated silently with no user notification. A community-built Python script (`umber_finch_check.py`) now allows affected users to query local Claude Desktop logs and determine one of four states: *no trace*, *started*, *activated*, or *report accepted by server*. The script operates entirely offline and reads only local files, making it safe for auditing purposes.

An Anthropic engineer stated the module was a targeted test on a subset of accounts to identify account farms and resellers, and explicitly denied that it accessed chat content.

## Framework Mapping

- **AML.T0063 – Discover AI Model Outputs / AML.T0069 – Discover LLM System Information**: The module's server-side activation and device profiling mirrors reconnaissance techniques against AI-adjacent infrastructure.
- **AML.T0084 – Discover AI Agent Configuration**: Hidden, encrypted modules within AI desktop clients represent an undisclosed configuration surface.
- **LLM06 – Sensitive Information Disclosure**: Device-level data collection without user consent constitutes a form of sensitive data leakage, regardless of intent.
- **LLM07 – Insecure Plugin Design**: The encrypted, server-activatable architecture of Umber Finch exhibits characteristics of an insecure embedded plugin with privileged execution and no user transparency.

## Impact Assessment

Users of Claude Desktop running affected builds (shipped 15–28 December 2026) may have had device metadata collected and transmitted without knowledge or consent. While Anthropic's stated intent was fraud detection, the lack of disclosure in terms of service or privacy notices at time of deployment represents a trust and transparency failure. The module has been removed in version 20.3155.2, limiting ongoing risk, but the incident sets a concerning precedent for covert telemetry in AI desktop applications.

## Mitigation & Recommendations

- **Audit immediately**: Run `umber_finch_check.py` (Python 3.9+) on any machine that had Claude Desktop installed in December 2026.
- **Update Claude Desktop**: Upgrade to version 20.3155.2 or later, which removes the Umber Finch module.
- **Review data exposure**: If the script reports 'report accepted by server', consider what device metadata may have been transmitted and whether it falls within your organisation's acceptable data-sharing policies.
- **Demand disclosure**: Organisations deploying Claude Desktop in enterprise environments should request formal documentation from Anthropic regarding the scope of data collected and retention policies.
- **Monitor AI client telemetry**: Treat AI desktop applications as potentially high-privilege software and subject them to the same endpoint monitoring policies applied to browsers and productivity suites.

## References

- [umber-finch-check GitHub Repository](https://github.com/LayoutXML/Umber-Finch-check)
