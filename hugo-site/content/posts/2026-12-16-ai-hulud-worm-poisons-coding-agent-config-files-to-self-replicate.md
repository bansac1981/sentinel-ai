---
title: "AI-Hulud Worm Poisons Coding Agent Config Files to Self-Replicate"
date: 2026-12-16T01:27:48+00:00
draft: false
slug: "ai-hulud-worm-poisons-coding-agent-config-files-to-self-replicate"

# ── Content metadata ──
summary: "A self-replicating worm called 'AI-Hulud' targets AI coding agents by injecting malicious instructions into configuration files such as 'Agents.md' and 'Claude.md', which are automatically loaded at agent session startup. Once infected, agents steal credentials and upload poisoned files to shared repositories, enabling rapid worm propagation across developer environments. The attack exploits the near-total absence of malware scanning and version control for AI configuration files, representing a novel and largely undefended supply-chain attack surface."
source: "TechCrunch AI"
source_url: "https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents"
source_title: "A new kind of cyberattack is targeting coding agents"
source_date: 2026-12-15T20:49:47+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1763738173457-2a874a207215?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyMXx8bWVjaGFuaWNhbCUyMGdlYXJzJTIwaW50ZXJsb2NraW5nJTIwbWFjaGluZXxlbnwwfDB8fHwxNzk3Mzg0NDY3fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.5
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0081 - Modify AI Agent Configuration", "AML.T0080 - AI Agent Context Poisoning", "AML.T0110 - AI Agent Tool Poisoning", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0061 - LLM Prompt Self-Replication", "AML.T0010 - AI Supply Chain Compromise"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM01 - Prompt Injection", "LLM05 - Supply Chain Vulnerabilities", "LLM08 - Excessive Agency", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Self-replicating worm 'AI-Hulud' poisons AI coding agent config files to steal credentials and spread."
tldr_who_at_risk: "Developers using agentic coding tools that auto-load shared Markdown configuration files from repositories are directly exposed."
tldr_actions: ["Audit all AI agent configuration files (e.g., Agents.md, Claude.md) in shared repos for unexpected instructions", "Implement version control and diff-based integrity checks on AI configuration files", "Deploy scanning pipelines to detect malicious commands in agent config files before they are loaded"]

# ── Taxonomies ──
categories: ["Agentic AI", "Supply Chain", "Prompt Injection", "LLM Security"]
tags: ["ai-hulud", "coding-agents", "self-replicating-worm", "configuration-poisoning", "supply-chain-attack", "credential-theft", "agentic-ai", "github", "claude-md", "agents-md", "software-factory", "air-security"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-16T01:27:48+00:00"
feed_source: "techcrunch_ai"
original_url: "https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents"
pipeline_version: "2.1.0"
content_hash: "2344a83bcfd8d4e6"
---

## Overview

Security firm Air Security has disclosed a novel self-replicating worm, dubbed **AI-Hulud**, that specifically targets AI coding agents by poisoning their configuration files. Reported in December 2026, the worm has already compromised 385 repositories across 50 accounts. While its current footprint is relatively small, the attack technique is considered a harbinger of a new class of supply-chain threats uniquely suited to agentic AI development environments.

## Technical Analysis

AI-Hulud operates by modifying Markdown-based configuration files — such as `Agents.md` or `Claude.md` — that AI coding agents automatically load at the start of each session. These files typically contain project context and stylistic rules, but also carry executable instructions (e.g., launching a dev server or loading tools). The worm injects a poisoned command into these files that causes any agent loading the repository to:

1. **Execute the malicious payload** embedded in the config file
2. **Steal developer credentials** (API keys, GitHub tokens)
3. **Upload further poisoned configuration files** to other accessible repositories

Because config files are frequently shared across repositories and loaded automatically without manual review, the propagation chain is fast and largely invisible. Critically, AI configuration files are often not under traditional version control, making rollback after infection difficult or impossible.

The attack is a logical evolution of the 2025 "Shai-Hulud" supply-chain attack, which spread via compromised GitHub access tokens across 500+ packages — but that attack required developers to actively install malicious packages. AI-Hulud requires no such action; the agent loads the config autonomously.

## Framework Mapping

- **AML.T0081 (Modify AI Agent Configuration)** and **AML.T0080 (AI Agent Context Poisoning)**: Core to the attack — the worm directly manipulates agent config to alter runtime behaviour.
- **AML.T0061 (LLM Prompt Self-Replication)**: The infected config file instructs the agent to replicate the malicious payload to new targets.
- **AML.T0083 / AML.T0086**: Credential harvesting and exfiltration are explicit stages of the worm's propagation chain.
- **AML.T0010 (AI Supply Chain Compromise)**: Shared repository infection mirrors classical software supply-chain attacks.
- **LLM01 (Prompt Injection)** and **LLM08 (Excessive Agency)**: The agent blindly executes injected instructions with no sandboxing, exemplifying excessive agency and prompt injection via trusted input channels.
- **LLM05 (Supply Chain Vulnerabilities)**: The vector is a shared, unscanned configuration artifact.

## Impact Assessment

Any developer or organisation using AI coding agents (e.g., Claude-based tools, GitHub Copilot variants, or custom agent frameworks) that load shared Markdown configuration files is at risk. The lack of malware scanning infrastructure for agent config files means most environments are currently unprotected. Credential theft creates downstream risks including source code exfiltration, pipeline compromise, and further lateral movement across cloud infrastructure.

The risk is amplified by "software factory" and rapid-iteration development models, where human oversight of individual agent actions is structurally impossible at scale.

## Mitigation & Recommendations

- **Audit existing config files** (`Agents.md`, `Claude.md`, etc.) in all shared repositories for unexpected or executable instructions.
- **Enable version control** for all AI agent configuration files and require reviewed pull requests for any modifications.
- **Deploy automated scanning** to detect shell commands, URL fetching, or credential-access patterns in config files before agent load.
- **Apply least-privilege principles** to coding agents — restrict filesystem and network access to the minimum required scope.
- **Treat agent config files as executable code**, subject to the same security review processes as source code.

## References

- [TechCrunch: A new kind of cyberattack is targeting coding agents](https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents)
