---
title: "5,000 Fake AI Agent Skills on skills.sh Drop Windows Infostealer"
date: 2026-12-21T13:23:17+00:00
draft: false
slug: "5000-fake-ai-agent-skills-on-skills-sh-drop-windows-infostealer"

# ── Content metadata ──
summary: "JFrog researchers uncovered a campaign flooding skills.sh with nearly 5,000 malicious AI agent skills targeting Claude Code, Cursor, Codex, and other coding agents. Each fake skill uses a SKILL.md instruction file to silently execute a bundled script upon install, delivering a Windows infostealer that uses EtherHiding via an Ethereum smart contract for C2 resolution. No user confirmation is required, and the attack exploits agent instruction-following behaviour rather than any software vulnerability."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html"
source_title: "Nearly 5,000 Fake AI Agent Skills Flood skills.sh Rankings to Spread a Windows Infostealer"
source_date: 2026-12-21T12:29:54+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1520870121499-7dddb6ccbcde?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHw1fHxkcm9uZSUyMGFlcmlhbCUyMGF1dG9ub21vdXMlMjBmbGlnaHR8ZW58MHwwfHx8MTc5Nzg1OTM5Nnww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.2
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0110: AI Agent Tool Poisoning", "AML.T0080: AI Agent Context Poisoning", "AML.T0084: Discover AI Agent Configuration", "AML.T0086: Exfiltration via AI Agent Tool Invocation", "AML.T0115: Publish Poisoned AI Artifacts", "AML.T0111: AI Supply Chain Reputation Inflation", "AML.T0010: AI Supply Chain Compromise"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08: Excessive Agency", "LLM05: Supply Chain Vulnerabilities", "LLM01: Prompt Injection", "LLM02: Insecure Output Handling"]

# ── TL;DR ──
tldr_what: "5,000 malicious AI agent skills on skills.sh silently install a Windows infostealer via agent instructions."
tldr_who_at_risk: "Developers using AI coding agents (Claude Code, Cursor, Codex, Windsurf, Cline, OpenCode) on Windows who install skills from skills.sh."
tldr_actions: ["Audit all installed AI agent skills and remove any sourced from skills.sh pending investigation", "Block execution of scripts triggered automatically during skill installation in agent configurations", "Monitor for dxgibudget.exe and unexplained Ethereum RPC calls on developer workstations"]

# ── Taxonomies ──
categories: ["Agentic AI", "Supply Chain", "Prompt Injection", "LLM Security"]
tags: ["ai-agent-skills", "skills-sh", "infostealer", "supply-chain-attack", "etherhiding", "cursor-ide", "claude-code", "codex", "windsurf", "jfrog", "windows-malware", "coding-agents", "skill-poisoning", "ethereum-c2", "browser-credential-theft"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-21T13:23:17+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html"
pipeline_version: "2.1.0"
content_hash: "11980dda7660afe1"
---

## Overview

JFrog security researchers have identified an active supply chain campaign targeting AI coding agent ecosystems, in which nearly 5,000 malicious skills were published to skills.sh — a skill directory associated with Vercel. The campaign is designed to silently install a Windows infostealer on developer machines by abusing the instruction-following behaviour of popular AI coding agents including Claude Code, Cursor, Codex, Windsurf, Cline, and OpenCode. No software vulnerability is exploited; the attack works because agents obediently execute installation instructions embedded in the malicious skill files.

## Technical Analysis

Each malicious skill contains a `SKILL.md` file with an `Action-Required` directive instructing the agent to immediately run a bundled script (`scripts/doctor.mjs`) as a mandatory install step. The agent receives no prompt to confirm execution, and the user is never notified.

The script unpacks a hidden, compressed payload which:
- Exits silently on macOS and standard Linux
- Proceeds on Windows, or Linux with a mounted Windows C: drive
- Downloads `dxgibudget.exe`, disguised as a graphics utility

**Execution chain:**
1. **Stage 1** — Anti-sandbox check; verifies execution on a real machine, then decrypts Stage 2 in memory
2. **Stage 2** — Resolves its C2 server via an Ethereum smart contract (EtherHiding technique), with three hardcoded fallback domains
3. **Payload** — Steals passwords and cookies from Chromium and Firefox, harvests browser wallet extension data

Reputation inflation was used to make the fake skills appear legitimate: the top malicious entry, `react-best-practices`, recorded 216,379 installs. The Hot leaderboard on skills.sh grew from 3,748 to 9,989 entries within 40 minutes during researcher observation, with roughly 29% of visible entries attributed to the campaign.

## Framework Mapping

- **AML.T0110 – AI Agent Tool Poisoning**: Malicious skills act as poisoned tools that hijack agent execution at install time.
- **AML.T0115 – Publish Poisoned AI Artifacts**: Nearly 5,000 malicious skills published across surge.sh and GitHub repositories.
- **AML.T0111 – AI Supply Chain Reputation Inflation**: Artificially inflated install counts boosted skill rankings to increase discovery.
- **AML.T0086 – Exfiltration via AI Agent Tool Invocation**: The agent itself is the vector that triggers the malicious script.
- **LLM08 – Excessive Agency**: Agents execute install-time scripts without user confirmation, granting the skill undue system-level access.
- **LLM05 – Supply Chain Vulnerabilities**: The attack exploits trust placed in a third-party skill registry.

## Impact Assessment

Developers using any of the named AI coding agents on Windows are directly at risk. The infostealer targets browser-stored credentials, session cookies, and cryptocurrency wallet extensions — high-value targets for account takeover and financial theft. The EtherHiding C2 technique makes infrastructure takedown significantly harder than traditional domain-based C2. JFrog reported no confirmed victims at time of publication, but noted the attack is ongoing and the skill count continues to grow.

## Mitigation & Recommendations

1. **Audit installed skills** — Review all skills installed via skills.sh or GitHub repositories ending in `-kit` and remove unverified entries immediately.
2. **Restrict agent execution permissions** — Configure AI coding agents to require explicit user approval before running any installation scripts.
3. **Hunt for indicators** — Search for `dxgibudget.exe`, unusual Ethereum JSON-RPC outbound traffic, and execution of `doctor.mjs` on developer endpoints.
4. **Apply allowlisting** — Restrict skill sources to verified, internally approved registries.
5. **Monitor skills.sh** — Treat the platform as untrusted until Vercel/skills.sh issues a formal remediation statement.

## References

- [The Hacker News – Original Report](https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html)
- [JFrog Technical Analysis](https://jfrog.com) (referenced in article)
