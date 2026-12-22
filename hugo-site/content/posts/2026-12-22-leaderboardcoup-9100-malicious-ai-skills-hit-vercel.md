---
title: "LeaderboardCoup: 9,100 Malicious AI Skills Hit Vercel"
date: 2026-12-22T18:02:23+00:00
draft: false
slug: "leaderboardcoup-9100-malicious-ai-skills-hit-vercel"

# ── Content metadata ──
summary: "Threat actors uploaded 9,100 malicious AI agent skills to Vercel's skills.sh directory, manipulating rankings to push credential-stealing malware to developers using AI coding agents. The attack, tracked as 'LeaderboardCoup' by JFrog, used fake skills to instruct coding agents to execute a malware loader that deployed an infostealer targeting browser passwords, crypto wallets, and gaming sessions. The campaign leveraged EtherHiding to store C2 addresses in Ethereum smart contracts, complicating takedown efforts."
source: "BleepingComputer"
source_url: "https://www.bleepingcomputer.com/news/security/vercel-removes-9-100-malicious-ai-skills-stealing-windows-credentials"
source_title: "Vercel removes 9,100 malicious AI skills stealing Windows credentials"
source_date: 2026-12-22T16:32:08+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1791670923044-9fc86953c302?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyNnx8U3VwcGx5JTIwQ2hhaW4lMjBjeWJlcnNlY3VyaXR5JTIwdGVjaG5vbG9neXxlbnwwfDB8fHwxNzk3OTYyNTQyfDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.1
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0110 - AI Agent Tool Poisoning", "AML.T0099 - AI Agent Tool Data Poisoning", "AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0115 - Publish Poisoned AI Artifacts", "AML.T0111 - AI Supply Chain Reputation Inflation"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM07 - Insecure Plugin Design", "LLM08 - Excessive Agency", "LLM02 - Insecure Output Handling"]

# ── TL;DR ──
tldr_what: "9,100 malicious AI coding agent skills on Vercel's skills.sh deployed credential-stealing Windows malware."
tldr_who_at_risk: "Developers using AI coding agents that consume skills from Vercel's skills.sh directory are directly exposed to credential theft and malware execution."
tldr_actions: ["Audit all installed AI agent skills and verify source URLs match legitimate hostnames and GitHub repositories", "Review shell history and AI agent install logs for unexpected script executions referencing surge.sh or '-kit' repositories", "Rotate browser passwords, session cookies, and cryptocurrency wallet credentials if any malicious skills were installed"]

# ── Taxonomies ──
categories: ["Supply Chain", "Agentic AI", "LLM Security", "Industry News"]
tags: ["vercel", "skills-sh", "ai-agent-skills", "infostealer", "supply-chain-attack", "leaderboardcoup", "jfrog", "etherhiding", "credential-theft", "coding-agents", "windows-malware", "cryptocurrency-theft", "malicious-plugins"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-22T18:02:23+00:00"
feed_source: "bleepingcomputer"
original_url: "https://www.bleepingcomputer.com/news/security/vercel-removes-9-100-malicious-ai-skills-stealing-windows-credentials"
pipeline_version: "2.1.0"
content_hash: "656bd15494211b7c"
---

## Overview

In a large-scale AI supply chain attack tracked as **LeaderboardCoup**, threat actors uploaded 9,100 malicious AI agent skills to Vercel's skills.sh directory — a marketplace for reusable skills that extend AI coding agents. The campaign flooded the platform's Hot and Trending rankings with fake skills impersonating legitimate ones, manipulating discoverability to maximise infections. Vercel has since removed the malicious listings and is urging users to verify skill sources.

## Technical Analysis

Researchers at JFrog discovered the campaign after their scanner flagged a malicious skill. The attack chain worked as follows:

1. **Fake skills** instructed users' coding agents to execute a seemingly benign diagnostics script.
2. The script concealed a **malware loader** that fetched a secondary payload disguised as a graphics utility named `dxgibudget.exe`.
3. The payload functioned as a full **infostealer**, targeting:
   - Browser passwords and session cookies
   - Cryptocurrency wallet data
   - Steam and Roblox session tokens
   - Screenshots and clipboard contents
   - System information

Distribution used two channels:
- **3,778 skills** hosted across 33 `surge.sh` websites
- **5,327 skills** linked to 448 GitHub repositories with names ending in `-kit`

The reported download count of 101 million from surge.sh is suspected to be artificially inflated — a reputation manipulation tactic consistent with **AI Supply Chain Reputation Inflation**.

Notably, the infostealer employed the **EtherHiding technique**, retrieving its C2 address from an Ethereum smart contract. This provides resilience against traditional domain-based takedowns. JFrog linked the same smart contract to a previously documented infostealer campaign involving fake game cheats hosted on Hugging Face Spaces.

## Framework Mapping

- **AML.T0010 – AI Supply Chain Compromise**: The attack directly targeted the AI agent skill ecosystem to deliver malware.
- **AML.T0110 – AI Agent Tool Poisoning**: Malicious skills subverted the agent's tool execution pipeline.
- **AML.T0111 – AI Supply Chain Reputation Inflation**: Download counts were likely artificially inflated to push malicious skills to the top of ranking lists.
- **AML.T0115 – Publish Poisoned AI Artifacts**: Malicious packages were published to a trusted AI artifact repository.
- **LLM05 – Supply Chain Vulnerabilities**: The skills.sh ecosystem lacked sufficient vetting to prevent malicious skill publication.
- **LLM08 – Excessive Agency**: Coding agents executed attacker-controlled scripts without sufficient sandboxing or user confirmation.

## Impact Assessment

Developers integrating AI coding agents into their workflows are the primary victims. Any developer who installed a malicious skill may have had browser credentials, crypto wallets, and gaming sessions exfiltrated. The scale — 9,100 packages across two hosting platforms — and the EtherHiding C2 mechanism indicate a sophisticated, well-resourced threat actor. The overlap with the Hugging Face Spaces campaign suggests a coordinated actor operating across multiple AI platform ecosystems.

## Mitigation & Recommendations

1. **Verify skill sources**: Cross-check all installed skills against their official hostnames and GitHub repositories before use.
2. **Audit shell and agent history**: Review execution logs for unexpected calls to `surge.sh` domains or `-kit` repositories.
3. **Rotate compromised credentials**: Any developer who may have installed affected skills should immediately rotate browser-stored passwords, session tokens, and crypto wallet keys.
4. **Sandbox AI agent tool execution**: Restrict coding agents from executing arbitrary shell scripts without explicit user approval.
5. **Monitor for `dxgibudget.exe`**: Add detection rules for this filename and its known behavioural signatures across endpoint security tooling.

## References

- [BleepingComputer – Vercel removes 9,100 malicious AI skills stealing Windows credentials](https://www.bleepingcomputer.com/news/security/vercel-removes-9-100-malicious-ai-skills-stealing-windows-credentials)
