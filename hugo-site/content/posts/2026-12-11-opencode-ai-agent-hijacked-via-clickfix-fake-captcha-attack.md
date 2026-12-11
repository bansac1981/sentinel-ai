---
title: "OpenCode AI Agent Hijacked via ClickFix Fake CAPTCHA Attack"
date: 2026-12-11T22:21:03+00:00
draft: false
slug: "opencode-ai-agent-hijacked-via-clickfix-fake-captcha-attack"

# ── Content metadata ──
summary: "Microsoft has disclosed a ClickFix campaign that weaponises the OpenCode AI coding agent to execute attacker-controlled prompts on victim machines, stealing browser cookies, screenshots, and sensitive data. The attack chain begins with a fake reCAPTCHA page delivering a PowerShell command that installs a malicious browser extension and a scheduled task runner that periodically feeds malicious instructions to the local OpenCode agent. This represents a significant escalation in AI agent abuse, demonstrating how legitimate local AI agents can be repurposed as persistent, autonomous malware execution engines."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html"
source_title: "Hackers Turn OpenCode AI Coding Agent Into an Attack Tool Using Fake CAPTCHAs"
source_date: 2026-12-10T10:45:54+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1729938413350-cfb6fb1c018a?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyNnx8Y2hlc3MlMjBwaWVjZSUyMHN0cmF0ZWd5JTIwYm9hcmQlMjBnYW1lfGVufDB8MHx8fDE3OTcwMjczMTN8MA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0051 - LLM Prompt Injection", "AML.T0081 - Modify AI Agent Configuration", "AML.T0080 - AI Agent Context Poisoning", "AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0047 - AI-Enabled Product or Service", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM01 - Prompt Injection", "LLM08 - Excessive Agency", "LLM02 - Insecure Output Handling", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Attackers weaponise the OpenCode AI agent via fake CAPTCHA to run malicious prompts and steal data."
tldr_who_at_risk: "Cryptocurrency users on Windows with Chromium-based browsers are most exposed, as the campaign specifically targets their session cookies and financial activity."
tldr_actions: ["Block execution of unsigned PowerShell scripts via Group Policy and restrict Windows Run dialog access for standard users", "Monitor for unexpected installation of local AI coding agents (e.g. OpenCode) and scheduled tasks launching AI processes", "Audit browser extensions across managed endpoints and blocklist the malicious PDF Viewer extension ID: kklpcoclpjjfiboodbmcpogicnanoopp"]

# ── Taxonomies ──
categories: ["Agentic AI", "Prompt Injection", "LLM Security", "Industry News"]
tags: ["opencode", "clickfix", "ai-agent-abuse", "fake-captcha", "powershell", "browser-extension", "credential-theft", "cryptocurrency", "malicious-prompts", "scheduled-task", "microsoft", "chromium"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-11T22:21:03+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html"
pipeline_version: "2.1.0"
content_hash: "679e4d07c5ffebeb"
---

## Overview

Microsoft has uncovered a sophisticated ClickFix campaign that abuses the legitimate OpenCode AI coding agent as a persistent, attacker-controlled execution engine on victim machines. First disclosed by Microsoft's Security Research team, the campaign targets cryptocurrency users by luring them to a fake reCAPTCHA verification page and tricking them into running a PowerShell command that initiates a multi-stage infection chain. The novel element here is the deliberate exploitation of a local AI agent to autonomously execute attacker-supplied instructions — a significant evolution in malware tradecraft.

## Technical Analysis

The attack begins at the domain `wln[.]ink`, which displays a fake reCAPTCHA prompt. Following the standard ClickFix social engineering pattern, victims are instructed to paste a PowerShell command into the Windows Run dialog. This command fetches and executes an installer script (`i.ps1`) from the same domain, which performs three primary actions:

1. **Malicious browser extension installation**: A Chrome extension masquerading as a "PDF Viewer" (extension ID: `kklpcoclpjjfiboodbmcpogicnanoopp`) is retrieved from a GitHub repository and silently installed across Chromium-based browsers including Chrome, Edge, Brave, and Opera. The extension collects cookies, browsing history (up to 5,000 entries), screenshots, and form data; injects remotely supplied JavaScript into pages; and maintains a WebSocket channel to attacker infrastructure for real-time command execution.

2. **AI agent task runner**: A second PowerShell script (`run-ai.ps1`) is written and launched to download OpenCode if not already present. This script retrieves JSON prompt files from attacker-controlled servers and passes them directly to the OpenCode agent, effectively turning the AI coding tool into a local malware execution engine.

3. **Persistence via scheduled task**: A scheduled task re-runs the installer every hour, refreshing the task runner and relaunching attacker prompts. If the C2 server is unreachable, a fallback prompt (`prompt-default.json`) hosted in the same GitHub repository is used — disguised as an emergency backup operation due to a fabricated "critical system failure." This fallback prompt requests system information and Chrome/Edge cookie databases, then stages and uploads them in a ZIP archive.

The primary domain was registered on 22 September 2026. The campaign has not yet been attributed to a named threat actor.

## Framework Mapping

- **AML.T0051 (LLM Prompt Injection)** and **AML.T0080 (AI Agent Context Poisoning)**: Attacker-controlled JSON prompts are fed directly into the OpenCode agent, overriding any legitimate use context.
- **AML.T0081 (Modify AI Agent Configuration)**: The installer reconfigures OpenCode to accept external task prompts.
- **AML.T0086 (Exfiltration via AI Agent Tool Invocation)**: The agent is directed to gather and exfiltrate sensitive local data.
- **LLM08 (Excessive Agency)**: The OpenCode agent is granted sufficient local system access to execute file operations, data collection, and uploads — with no apparent sandboxing or permission boundaries.
- **LLM01 (Prompt Injection)**: Externally supplied prompts drive the agent's behaviour entirely.

## Impact Assessment

Users of cryptocurrency platforms on Windows systems are the primary targets, with credential and session cookie theft posing immediate account takeover risk. The hourly re-execution cadence and GitHub-hosted fallback mechanism make this persistence model highly resilient. Any organisation or individual running OpenCode on Windows endpoints with Chromium-based browsers is potentially at risk if the initial PowerShell lure is executed.

## Mitigation & Recommendations

- **Block unapproved PowerShell execution** using constrained language mode or AppLocker/WDAC policies; restrict the Windows Run dialog for standard user accounts.
- **Audit and restrict browser extension installation** via enterprise policy; blocklist the malicious extension ID `kklpcoclpjjfiboodbmcpogicnanoopp`.
- **Monitor for AI agent installations** (OpenCode, Copilot extensions, etc.) and enforce allowlisting for tools permitted to run scheduled tasks.
- **Apply network controls** to detect and block outbound WebSocket connections to unknown domains from browser processes.
- **Educate users** on ClickFix social engineering — particularly the hallmark "paste this command to verify you're human" pattern.

## References

- [The Hacker News — Original Report](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html)
