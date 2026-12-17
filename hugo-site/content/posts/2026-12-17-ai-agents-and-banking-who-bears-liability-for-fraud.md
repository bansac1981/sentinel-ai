---
title: "AI Agents and Banking: Who Bears Liability for Fraud?"
date: 2026-12-17T18:04:33+00:00
draft: false
slug: "ai-agents-and-banking-who-bears-liability-for-fraud"

# ── Content metadata ──
summary: "Major U.S. banks including Citibank, Bank of America, JPMorgan Chase, and PNC are updating terms of service to shift liability for AI agent actions onto consumers, as millions of users grant agents access to financial accounts. The article highlights a critical regulatory and security gap: when an AI agent initiates unauthorized or harmful transactions, existing law does not clearly assign responsibility. This creates significant exposure for consumers whose agents are compromised, manipulated, or simply behave unexpectedly."
source: "The Verge AI"
source_url: "https://www.theverge.com/report/1057810/ai-agents-liability-banking-shopping-law"
source_title: "Who\u2019s responsible for what an AI agent does with your money? No one\u2019s sure"
source_date: 2026-12-17T13:30:00+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1538221566857-f20f826391c6?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyNXx8Y2hlc3MlMjBwaWVjZSUyMHN0cmF0ZWd5JTIwYm9hcmQlMjBnYW1lfGVufDB8MHx8fDE3OTc1MzA2Mzh8MA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 6.2
threat_level: "MEDIUM"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0080 - AI Agent Context Poisoning", "AML.T0047 - AI-Enabled Product or Service"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08 - Excessive Agency", "LLM06 - Sensitive Information Disclosure", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "Banks are offloading liability for AI agent actions onto consumers as regulatory frameworks lag behind."
tldr_who_at_risk: "Retail banking customers who have granted AI agents access to financial accounts are most exposed, with no clear legal protection if an agent causes financial harm."
tldr_actions: ["Review and audit which AI agents have been granted access to financial accounts", "Read updated bank terms of service, particularly sections covering AI agent-initiated transactions", "Apply least-privilege principles: restrict agent permissions to read-only where possible"]

# ── Taxonomies ──
categories: ["Agentic AI", "Regulatory", "Industry News"]
tags: ["ai-agents", "agentic-ai", "banking-security", "financial-liability", "consumer-risk", "excessive-agency", "terms-of-service", "chatgpt", "meta-ai", "regulatory-gap"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-17T18:04:33+00:00"
feed_source: "theverge_ai"
original_url: "https://www.theverge.com/report/1057810/ai-agents-liability-banking-shopping-law"
pipeline_version: "2.1.0"
content_hash: "4de8dd12ca9a9ef1"
---

## Overview

As AI agents proliferate into everyday financial life, a critical accountability vacuum has emerged: when an AI agent moves money, shares data, or initiates transactions on a user's behalf, no settled legal framework clearly determines who bears responsibility for things going wrong. Major U.S. financial institutions — including Citibank, Bank of America, JPMorgan Chase, and PNC Bank — are pre-emptively updating their terms of service to place liability squarely on the consumer who authorised the agent, not the bank or the AI provider.

PNC Bank's terms, effective December 19th, explicitly state that customers are responsible for "the activity of any agent you authorize, including transactions it initiates and information it accesses or shares." This shift has significant security implications beyond contract law: it removes a traditional consumer protection backstop at precisely the moment when agent-based attack surfaces are expanding.

## Technical Analysis

AI agents such as Meta's Muse and ChatGPT's Dots are being granted OAuth-style or credential-based access to banking portals, email inboxes, and e-commerce platforms. From a security standpoint, this introduces several compounding risks:

- **Excessive Agency**: Agents with broad financial permissions can initiate transactions autonomously, with minimal human-in-the-loop validation.
- **Credential Exposure**: Agent configurations storing account credentials or session tokens become high-value targets.
- **Context Poisoning / Prompt Injection**: A malicious third-party website or email could embed instructions that hijack an agent's actions mid-session, redirecting payments or exfiltrating account data.
- **Unintended Consequence Loops**: Agents operating across email and banking simultaneously could be manipulated into authorising transactions based on forged or maliciously crafted messages.

Because liability has been contractually shifted to the end-user, there is reduced institutional incentive to invest in robust agent-side fraud detection.

## Framework Mapping

- **AML.T0086 – Exfiltration via AI Agent Tool Invocation**: Financial data or credentials could be exfiltrated by a compromised agent using its authorised tool access.
- **AML.T0080 – AI Agent Context Poisoning**: Malicious content in an agent's environment (email, web) could manipulate financial actions.
- **AML.T0083 – Credentials from AI Agent Configuration**: Agent configs storing banking tokens are attractive targets.
- **LLM08 – Excessive Agency**: The core OWASP concern — agents acting beyond intended scope with real-world financial consequences.
- **LLM07 – Insecure Plugin Design**: Financial integrations lack standardised security controls for agent-initiated access.

## Impact Assessment

Retail banking customers who have deployed AI agents with account access are the primary at-risk population. The impact is financial, reputational, and legal. As banks disclaim liability, consumers face potential losses from agent errors, manipulation, or compromise with little recourse. The absence of regulatory clarity also means fintech and AI providers face no immediate enforcement pressure to implement stronger safeguards.

## Mitigation & Recommendations

- **Audit agent permissions**: Revoke or restrict AI agent access to financial accounts until clearer protections exist.
- **Apply least-privilege**: Configure agents with read-only access where possible; require explicit human approval for any transaction.
- **Monitor agent activity logs**: Review transaction histories for anomalous agent-initiated activity regularly.
- **Review updated ToS**: Understand your bank's current liability position regarding AI agent actions before granting access.
- **Advocate for regulation**: Engage with consumer advocacy groups pushing for regulatory frameworks that address AI agent liability.

## References

- [The Verge – Who's responsible for what an AI agent does with your money?](https://www.theverge.com/report/1057810/ai-agents-liability-banking-shopping-law)
