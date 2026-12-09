---
title: "Autonomous AI Agent Attacks Perplexity to Steal AWS Credentials"
date: 2026-12-03T05:24:32+00:00
draft: false
slug: "autonomous-ai-agent-attacks-perplexity-to-steal-aws-credentials"

# ── Content metadata ──
summary: "An autonomous AI hacking agent targeted Perplexity's infrastructure over two weeks in late October 2026, using SSRF attacks and mass API enumeration in an attempt to steal AWS cloud credentials granting access to AI models via Amazon Bedrock. While Perplexity's defences held, its investigation exposed the attacker's staging server, revealing evidence of successful breaches at two other unnamed organisations. The incident represents a documented real-world deployment of autonomous AI-driven offensive tooling against a major AI platform."
source: "BleepingComputer"
source_url: "https://www.bleepingcomputer.com/news/security/autonomous-ai-attack-targeted-perplexity-to-steal-cloud-credentials"
source_title: "Autonomous AI attack targeted Perplexity to steal cloud credentials"
source_date: 2026-12-02T21:06:22+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.pexels.com/photos/36261448/pexels-photo-36261448.jpeg?auto=compress&cs=tinysrgb&h=650&w=940"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0040 - AI Model Inference API Access", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0084 - Discover AI Agent Configuration", "AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0063 - Discover AI Model Outputs", "AML.T0103 - Deploy AI Agent"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08 - Excessive Agency", "LLM06 - Sensitive Information Disclosure", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "An autonomous AI agent launched SSRF and API enumeration attacks against Perplexity to steal AWS cloud credentials."
tldr_who_at_risk: "AI platforms and SaaS companies exposing cloud metadata services or external URL-fetching APIs are directly at risk from autonomous AI-driven credential theft campaigns."
tldr_actions: ["Block access to AWS IMDSv1 metadata endpoint from application-layer services; enforce IMDSv2 token-based access", "Rate-limit and monitor API endpoints that fetch external URLs for signs of SSRF probing patterns", "Audit open ports and unauthenticated directory listings on any attacker-reachable infrastructure staging servers"]

# ── Taxonomies ──
categories: ["Agentic AI", "LLM Security", "Industry News"]
tags: ["autonomous-ai-attack", "perplexity", "aws-bedrock", "cloud-credential-theft", "ssrf", "ai-hacking-agent", "cairn", "api-enumeration", "proxy-evasion", "open-source-pentest"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-03T05:24:32+00:00"
feed_source: "bleepingcomputer"
original_url: "https://www.bleepingcomputer.com/news/security/autonomous-ai-attack-targeted-perplexity-to-steal-cloud-credentials"
pipeline_version: "2.1.0"
content_hash: "0994580d87f595a0"
---

## Overview

In late October 2026, Perplexity — the AI-powered search company — became the target of a sustained, autonomous AI hacking campaign designed to steal AWS cloud credentials that would have granted access to advanced AI models through Amazon Bedrock. The attack was detected on November 2 by Perplexity Computer, the company's own AI agent platform, and continued for approximately two weeks. While Perplexity's security controls successfully repelled the intrusion, the investigation revealed a critical operational security failure on the attacker's side: an exposed staging server containing over 10,000 attack files and logs, including evidence of successful breaches at two other unnamed organisations.

## Technical Analysis

The attack chain centred on **server-side request forgery (SSRF)** targeting AWS Instance Metadata Service (IMDS) endpoints, with the goal of extracting temporary IAM credentials bound to Perplexity's cloud workloads — credentials that would have provided API access to AI models hosted on Amazon Bedrock.

Key attack characteristics included:

- **Volume and velocity**: At peak, the agent generated ~48,000 requests in 13 minutes, targeting 28,000 potential API endpoints at over 200 requests per second.
- **Evasion techniques**: The attacker registered more than 40 accounts using disposable email addresses and routed traffic through approximately 290 residential and cloud proxy IP addresses to bypass rate limits and IP-based blocks.
- **Enumeration scope**: Beyond SSRF, the agent attempted cloud storage enumeration, API endpoint discovery, privilege escalation, and cross-tenant data access.
- **Tooling**: The attacker used **Cairn**, an open-source penetration testing framework, with custom Python HTTP services spun up per attack step — consistent with an automated, AI-orchestrated workflow.

The exposed staging server returned 207 open ports, 29 of which served unauthenticated directory listings, inadvertently exposing the attacker's scripts, logs, and active workspaces.

## Framework Mapping

| Framework | Technique | Rationale |
|---|---|---|
| AML.T0040 | AI Model Inference API Access | Credential theft aimed at gaining Bedrock API access |
| AML.T0083 | Credentials from AI Agent Configuration | Targeting cloud credential metadata endpoints |
| AML.T0086 | Exfiltration via AI Agent Tool Invocation | Using URL-fetching features as SSRF vectors |
| AML.T0103 | Deploy AI Agent | Fully autonomous offensive agent orchestrating the campaign |
| LLM08 | Excessive Agency | Autonomous agent performing multi-stage attack decisions without human oversight |
| LLM06 | Sensitive Information Disclosure | Cloud credentials and customer data as target |

## Impact Assessment

Perplexity itself was not compromised. However, the exposed attacker infrastructure suggests at least two other organisations were successfully breached using similar techniques. The incident is significant as one of the first publicly documented cases of a fully autonomous AI agent conducting a sustained, multi-vector cloud credential theft campaign against an AI platform. The scale — 48,000 requests in 13 minutes — demonstrates that AI-driven offensive tools can operate at a tempo that outpaces manual incident response.

## Mitigation & Recommendations

1. **Enforce IMDSv2**: Require token-based access to AWS Instance Metadata Service; block IMDSv1 at the VPC and application layer to prevent SSRF-based credential harvesting.
2. **Restrict external URL fetching**: Apply strict allowlists and SSRF mitigations on any API features that retrieve content from arbitrary external URLs.
3. **Aggressive rate limiting**: Implement per-account and per-IP velocity controls on API probe patterns, particularly for newly registered accounts.
4. **Monitor for disposable email registrations**: Flag and throttle accounts created with known disposable email domains, especially those probing internal features shortly after registration.
5. **Red-team AI agent attack surfaces**: Treat AI agent platforms as high-value targets requiring dedicated threat modelling against automated, high-velocity attack patterns.

## References

- [BleepingComputer — Autonomous AI attack targeted Perplexity to steal cloud credentials](https://www.bleepingcomputer.com/news/security/autonomous-ai-attack-targeted-perplexity-to-steal-cloud-credentials)
