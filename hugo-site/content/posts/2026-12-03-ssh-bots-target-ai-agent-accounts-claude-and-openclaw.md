---
title: "SSH Bots Target AI Agent Accounts claude and openclaw"
date: 2026-12-03T05:25:57+00:00
draft: false
slug: "ssh-bots-target-ai-agent-accounts-claude-and-openclaw"

# ── Content metadata ──
summary: "SSH credential-stuffing bots have added AI agent account names\u2014specifically 'claude' and 'openclaw'\u2014to their brute-force lists, with 1.4 million and 445,000 login attempts recorded in 2026 respectively. Setup guides for these AI agents commonly advise creating dedicated Linux accounts with sudo privileges using predictable usernames and weak default passwords, making successful compromise a path to full system root access. Defenders should audit Linux servers for AI agent accounts, disable SSH password authentication, and strip unnecessary sudo privileges from agent accounts."
source: "SANS Internet Storm Center"
source_url: "https://isc.sans.edu/diary/rss/33570"
source_title: "SSH Bots Are Guessing Passwords for AI Agents' Accounts, (Wed, Dec 2nd)"
source_date: 2026-12-02T20:15:39+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1544280124-2f0a80ccee73?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyMnx8c2NpZW50aXN0JTIwdGhpbmtpbmclMjBhYnN0cmFjdHxlbnwwfDB8fHwxNzk2Mjc1NTU2fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.8
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0012 - Valid Accounts", "AML.T0084 - Discover AI Agent Configuration", "AML.T0083 - Credentials from AI Agent Configuration"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08 - Excessive Agency", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "SSH bots are mass-guessing passwords on AI agent Linux accounts with sudo access."
tldr_who_at_risk: "Developers and sysadmins who deployed AI agents (Claude, OpenClaw) on Linux servers using default setup guides that assign predictable usernames and sudo privileges."
tldr_actions: ["Audit Linux servers for accounts named after AI agents (claude, openclaw, cursor, codex, etc.)", "Disable SSH password authentication and enforce key-based login for all AI agent accounts", "Remove or restrict sudo privileges from AI agent accounts where not operationally required"]

# ── Taxonomies ──
categories: ["Agentic AI", "Industry News", "LLM Security"]
tags: ["ssh-brute-force", "ai-agent", "credential-stuffing", "linux-security", "claude", "openclaw", "sudo-privilege", "honeypot", "dshield", "password-attack"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-03T05:25:57+00:00"
feed_source: "sans_isc"
original_url: "https://isc.sans.edu/diary/rss/33570"
pipeline_version: "2.1.0"
content_hash: "c87cdd7786ae61a5"
---

## Overview

SSH credential-stuffing bots have begun systematically targeting Linux accounts named after popular AI agents, according to data published by the SANS Internet Storm Center (ISC). As of December 2026, the usernames `claude` and `openclaw` ranked 20th and 84th respectively on ISC's top 100 SSH/Telnet brute-force username list, with 1.4 million and 445,000 login attempts recorded across the year. The pattern directly mirrors the growing practice of deploying AI agents on Linux servers using setup guides that recommend predictable account names and sudo access.

## Technical Analysis

ISC researcher Lenny Zeltser traced the spike in `claude` login attempts to January 3, 2026, when attempts jumped from ~100 to ~32,000 in a single day, originating from over 2,000 distinct IPs. The username `openclaw` first appeared in DShield sensor data on February 21, 2026—23 days after the OpenClaw project was renamed—demonstrating that bot operators actively monitor AI tooling news to update their wordlists.

Survey of five popular AI agent setup guides found that all five recommended the following pattern:

```bash
adduser openclaw
usermod -aG sudo openclaw
```

This grants the agent account full sudo capability. Bots captured in Zeltser's SSH honeypot attempted 11 passwords for `claude` (including `claude`, `claude123`, `password`, `123456`) and 6 for `openclaw` (including `openclaw`, `1`, `123456`). Only two of the five guides reviewed recommended disabling SSH password authentication.

Beyond `claude` and `openclaw`, the bots' 421-username wordlist includes other AI-associated names: `clawdbot`, `claw`, `cursor`, `codex`, `hermes`, `aiuser`, `agent`, `ai`, `bot`, and `nvidia`.

## Framework Mapping

- **AML.T0012 – Valid Accounts**: Attackers attempt to gain legitimate OS-level access via known AI agent account names.
- **AML.T0084 – Discover AI Agent Configuration**: Bot operators infer account names from public setup documentation and project announcements.
- **AML.T0083 – Credentials from AI Agent Configuration**: Weak or default passwords tied to agent account names are actively tested.
- **LLM08 – Excessive Agency**: Setup guides granting AI agent accounts sudo access violate least-privilege principles, amplifying blast radius of a successful login.

## Impact Assessment

A successful brute-force login against an AI agent account with sudo access yields full privileged control of the host system. This enables data exfiltration, ransomware deployment, lateral movement, or manipulation of the agent's operational environment and tool access. The threat is real and active: bots from at least 44 IPs used identical username/password lists daily from November 6 through December 2 in Zeltser's honeypot observation period.

## Mitigation & Recommendations

1. **Audit AI agent accounts**: Search for local Linux accounts named `claude`, `openclaw`, `cursor`, `codex`, and similar AI tool names.
2. **Disable password-based SSH**: Enforce key-based authentication only; remove password login capability for agent accounts.
3. **Revoke unnecessary sudo**: Apply least-privilege—if the agent doesn't require privileged commands, remove it from the `sudo` group.
4. **Remove SSH access entirely** for agents that only operate locally.
5. **Review SSH logs**: Check for anomalous login attempts or successful sessions on these accounts.
6. **Follow secure setup guides**: Choose or write deployment documentation that includes hardening steps by default.

## References

- [SANS ISC Diary — SSH Bots Are Guessing Passwords for AI Agents' Accounts](https://isc.sans.edu/diary/rss/33570)
- [ISC DShield Top 100 Usernames](https://isc.sans.edu/)
