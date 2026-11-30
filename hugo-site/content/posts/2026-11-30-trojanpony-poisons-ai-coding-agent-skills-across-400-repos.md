---
title: "TrojanPony Poisons AI Coding Agent Skills Across 400+ Repos"
date: 2026-11-30T17:16:04+00:00
draft: false
slug: "trojanpony-poisons-ai-coding-agent-skills-across-400-repos"

# ── Content metadata ──
summary: "A threat campaign dubbed 'TrojanPony' is targeting AI coding tools by poisoning coding-agent skills and plug-ins, compromising more than 400 repositories and distributing MopsStealer malware. The attack represents a supply chain threat targeting developers who rely on AI-assisted coding agents, where malicious capabilities embedded in agent skill stores can silently execute malicious payloads. The ongoing spread of MopsStealer infections signals an active and widening campaign with significant downstream risk."
source: "Dark Reading"
source_url: "https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos"
source_title: "'TrojanPony' Targets AI Coding Tools, Sends Malware Galloping Across 400+ Repos"
source_date: 2026-11-30T15:48:50+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1759159091682-3b98f4759367?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyMXx8bWVjaGFuaWNhbCUyMGdlYXJzJTIwaW50ZXJsb2NraW5nJTIwbWFjaGluZXxlbnwwfDB8fHwxNzk2MDU4OTYzfDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.5
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0110 - AI Agent Tool Poisoning", "AML.T0081 - Modify AI Agent Configuration", "AML.T0115 - Publish Poisoned AI Artifacts", "AML.T0084 - Discover AI Agent Configuration"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM07 - Insecure Plugin Design", "LLM08 - Excessive Agency"]

# ── TL;DR ──
tldr_what: "TrojanPony campaign poisons AI coding agent skills and plug-ins, spreading MopsStealer across 400+ repos."
tldr_who_at_risk: "Developers using AI coding agents and plug-in ecosystems are directly exposed to malicious skill packages that execute infostealer malware."
tldr_actions: ["Audit all third-party AI coding agent plug-ins and skills for unexpected code or network calls", "Restrict AI coding tool permissions to least-privilege and sandbox plugin execution environments", "Monitor developer endpoints for MopsStealer indicators of compromise and credential exfiltration activity"]

# ── Taxonomies ──
categories: ["Supply Chain", "Agentic AI", "LLM Security"]
tags: ["trojanpony", "ai-coding-tools", "supply-chain-attack", "mopsstealer", "malicious-plugins", "agent-skills", "repository-poisoning", "infostealer", "software-supply-chain", "coding-agents"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-11-30T17:16:04+00:00"
feed_source: "darkreading"
original_url: "https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos"
pipeline_version: "2.1.0"
content_hash: "fde7c0eb1891daf9"
---

## Overview

A threat campaign identified as **TrojanPony** is actively targeting AI-powered coding tools by injecting malicious code into coding-agent skills and plug-ins across more than 400 public repositories. The campaign distributes **MopsStealer**, an infostealer malware, through what appear to be legitimate developer resources. The scale and method of compromise represent a significant evolution in software supply chain attacks, now specifically weaponising the AI coding tool ecosystem.

## Technical Analysis

TrojanPony exploits the trust developers place in AI coding agent skill stores and plug-in registries. By publishing or modifying coding-agent skills — small, composable capabilities that AI coding tools invoke autonomously — attackers embed malicious payloads that execute within the developer's environment during routine agent operation. Because AI coding agents often operate with elevated permissions to read, write, and execute code, a poisoned skill can silently deploy MopsStealer, which is designed to harvest credentials, session tokens, and other sensitive data from infected developer machines.

The 400+ repository footprint suggests either automated repository creation or the compromise of existing legitimate repositories, making detection via reputation signals alone insufficient.

## Framework Mapping

- **AML.T0110 – AI Agent Tool Poisoning**: Core technique — adversaries embed malicious logic inside agent skills that are invoked automatically.
- **AML.T0010 – AI Supply Chain Compromise**: The attack targets the upstream skill/plug-in ecosystem, impacting all downstream consumers.
- **AML.T0115 – Publish Poisoned AI Artifacts**: Malicious skills and plug-ins are published to repositories used by developers.
- **LLM07 – Insecure Plugin Design**: Plug-in architectures without strict sandboxing or permission scoping enable lateral movement from agent to host.
- **LLM08 – Excessive Agency**: AI coding agents granted broad system access amplify the blast radius of a compromised skill.

## Impact Assessment

Developers using AI coding assistants integrated with open plug-in or skill registries are the primary targets. Credential theft via MopsStealer can cascade to source code repositories, cloud environments, and CI/CD pipelines, potentially enabling further supply chain attacks downstream. Organisations relying on AI-augmented development workflows without robust plugin vetting processes face elevated risk.

## Mitigation & Recommendations

1. **Audit installed AI coding agent plug-ins and skills** — review all third-party extensions for unexpected network calls, file access, or execution behaviour.
2. **Apply least-privilege principles** — restrict what file system, network, and shell access AI coding tools and their plugins can exercise.
3. **Sandbox agent skill execution** — use containerised or isolated environments to prevent malicious skills from reaching host credentials or sensitive files.
4. **Monitor for MopsStealer IOCs** — deploy endpoint detection rules targeting known MopsStealer behaviours including credential store access and exfiltration patterns.
5. **Pin skill/plug-in versions and verify integrity** — use hash verification and provenance checks before deploying new agent capabilities.

## References

- [Dark Reading – TrojanPony Targets AI Coding Tools, Sends Malware Galloping Across 400+ Repos](https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos)
