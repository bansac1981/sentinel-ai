---
title: "Operation ShadowCloud: GitHub C2 Exposes 80,409 Espionage Commands"
date: 2026-12-05T14:39:14+00:00
draft: false
slug: "operation-shadowcloud-github-c2-exposes-80409-espionage-commands"

# ── Content metadata ──
summary: "Researchers at Apiiro uncovered Operation ShadowCloud, a two-year Chinese-speaking cyber espionage campaign that abused GitHub repositories as command-and-control infrastructure, inadvertently leaving a full record of 80,409 commands in public commit histories. The campaign deployed backdoors including GitDoor and GraphDoor against government targets across 23 countries, with operations continuing even after public disclosure. While not an AI-specific threat, the operational security failure via public version control and use of a Windows kernel exploit (CVE-2026-42980) highlight significant tradecraft and supply chain risks."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/github-commit-history-exposes-80409.html"
source_title: "GitHub Commit History Exposes 80,409 Espionage Commands From Chinese-Speaking Hackers"
source_date: 2026-12-04T12:02:04+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1590595906931-81f04f0ccebb?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyfHxHaXRodWIlMjBzZXJ2ZXIlMjByYWNrJTIwYWJzdHJhY3QlMjBibHVlJTIwbGlnaHR8ZW58MHwwfHx8MTc5NjQ4MTU1M3ww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 6.5
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: []

# ── OWASP LLM Top 10 ──
owasp_categories: []

# ── TL;DR ──
tldr_what: "Chinese-speaking APT exposed 80,409 C2 commands via GitHub commit history over two years."
tldr_who_at_risk: "Government, military, and diplomatic entities across 23 countries targeted by GitDoor and GraphDoor backdoors."
tldr_actions: ["Monitor GitHub repositories for unusual commit patterns indicative of C2 activity", "Apply Microsoft patch for CVE-2026-42980 immediately on all Windows systems", "Audit outbound connections to public code repositories from sensitive network segments"]

# ── Taxonomies ──
categories: ["Industry News"]
tags: ["github-c2", "cyber-espionage", "chinese-apt", "gitdoor", "operation-shadowcloud", "cve-2026-42980", "government-targeting", "backdoor", "windows-kernel-exploit"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["nation-state"]

# ── Pipeline metadata ──
fetched_at: "2026-12-05T14:39:14+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/github-commit-history-exposes-80409.html"
pipeline_version: "2.1.0"
content_hash: "e3b0c44298fc1c14"
---

*Full analysis pending. [Read the original article at The Hacker News](https://thehackernews.com/2026/12/github-commit-history-exposes-80409.html)*
