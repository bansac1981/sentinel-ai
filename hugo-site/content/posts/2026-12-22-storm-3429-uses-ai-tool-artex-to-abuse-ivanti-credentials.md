---
title: "Storm-3429 Uses AI Tool ARTEX to Abuse Ivanti Credentials"
date: 2026-12-22T12:58:44+00:00
draft: false
slug: "storm-3429-uses-ai-tool-artex-to-abuse-ivanti-credentials"

# ── Content metadata ──
summary: "Microsoft has attributed a campaign targeting Ivanti's Entra ID service principals to Storm-3429, a threat actor leveraging an AI-driven automation tool called ARTEX to rapidly exploit exposed credentials and misconfigured applications. The attack, active since December 19 2026, enabled unauthorised access to Microsoft Graph, mailbox reconnaissance, and persistent access across a broad range of enterprise integrations. Ivanti has taken its cloud ITSM service offline and is urging customers to rotate all credentials across dozens of affected service categories."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/microsoft-links-ivanti-credential-abuse.html"
source_title: "Microsoft Links Ivanti Credential Abuse to Suspected AI-Assisted Storm-3429 Campaign"
source_date: 2026-12-22T02:28:11+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1617209122658-75afd953676c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwzMHx8ZG9vciUyMGhhbmRsZSUyMGVudHJhbmNlJTIwYXJjaGl0ZWN0dXJlfGVufDB8MHx8fDE3OTc5NDQzMjN8MA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.2
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0047 - AI-Enabled Product or Service", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0063 - Discover AI Model Outputs", "AML.T0084 - Discover AI Agent Configuration", "AML.T0086 - Exfiltration via AI Agent Tool Invocation"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08 - Excessive Agency", "LLM06 - Sensitive Information Disclosure", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "Storm-3429 used AI tool ARTEX to harvest and abuse Ivanti credentials at scale."
tldr_who_at_risk: "Organisations using Ivanti's cloud ITSM with Entra ID integrations are directly exposed due to harvested OAuth and API credentials."
tldr_actions: ["Immediately rotate all credentials listed by Ivanti, including OAuth secrets, API keys, and service-account passwords", "Audit Microsoft Entra ID application registrations and revoke unrecognised service principals", "Monitor Microsoft Graph and Exchange activity logs for anomalous reconnaissance or mailbox access patterns"]

# ── Taxonomies ──
categories: ["Agentic AI", "LLM Security", "Industry News"]
tags: ["storm-3429", "ivanti", "artex", "credential-abuse", "ai-assisted-attack", "microsoft-entra-id", "microsoft-graph", "itsm", "oauth", "data-extortion", "automation-tooling"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-22T12:58:44+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/microsoft-links-ivanti-credential-abuse.html"
pipeline_version: "2.1.0"
content_hash: "cade0b14b7aa4198"
---

## Overview

Microsoft has publicly attributed a credential-abuse campaign targeting Ivanti's cloud IT Service Management (ITSM) platform to a threat cluster tracked as **Storm-3429**. Active since at least 19 December 2026, the campaign exploited application credentials tied to Microsoft Entra ID tenants, enabling attackers to access Microsoft Graph, conduct mailbox reconnaissance, and establish persistent footholds across enterprise environments. What distinguishes this campaign is the confirmed use of **ARTEX**, an AI-driven automation tool that dramatically accelerates the identification and exploitation of exposed credentials and misconfigured integrations.

## Technical Analysis

ARTEX operates by connecting disparate security gaps — exposed passwords, API keys, and misconfigured application integrations — and chaining them into pathways that reach sensitive data or systems. According to ReliaQuest analysis cited by Microsoft, while a human operator retains strategic control, ARTEX automates the reconnaissance and exploitation phases, allowing a single threat actor to target many organisations simultaneously.

The attack vector did not involve a zero-day vulnerability. Instead, the campaign relied on credential harvesting from Ivanti's ITSM environment, where integrations with dozens of enterprise services store high-value secrets. Harvested credentials spanned:

- **Microsoft Exchange / Graph / Entra ID** — OAuth client secrets, application client secrets
- **Azure DevOps / GitHub / Jira** — authentication tokens and API keys
- **ADFS / SAML / OIDC** — certificate private keys and identity-provider secrets
- **LDAP / Active Directory** — directory bind-account passwords
- **SAP / Salesforce** — integration passwords and security tokens

Suspicious login activity was traced to IP addresses associated with Hong Kong, China, and Singapore, prompting Ivanti to take its cloud ITSM service entirely offline as a containment measure.

## Framework Mapping

- **AML.T0047 (AI-Enabled Product or Service):** ARTEX is a weaponised AI tool used offensively to automate credential exploitation at scale.
- **AML.T0083 (Credentials from AI Agent Configuration):** The attack specifically targeted credentials stored within ITSM integration configurations — analogous to secrets held in AI agent tooling.
- **AML.T0086 (Exfiltration via AI Agent Tool Invocation):** Automated tooling was used to access mailboxes and calendar data via Microsoft Graph API calls.
- **LLM08 (Excessive Agency):** ARTEX's autonomous capability to chain misconfigurations into full compromise exemplifies the risk of AI systems acting with unconstrained reach over sensitive resources.
- **LLM06 (Sensitive Information Disclosure):** Credential harvesting from ITSM integration stores led to downstream exposure of enterprise communication and directory secrets.

## Impact Assessment

Ivanti has confirmed a limited number of customers were directly impacted by data exposure. However, the breadth of credential categories — covering virtually every common enterprise integration — means any organisation using Ivanti's cloud ITSM with live third-party integrations should treat their secrets as compromised until rotated. The AI-assisted automation significantly compresses the attacker's time-to-exploitation, reducing the window for defenders to detect and respond.

## Mitigation & Recommendations

1. **Rotate all credentials immediately** across every integration category listed by Ivanti, prioritising OAuth client secrets, service-account passwords, and certificate private keys.
2. **Audit Entra ID application registrations** — revoke any service principals not explicitly authorised, and review consent grants to Microsoft Graph scopes.
3. **Enable sign-in risk policies** in Microsoft Entra ID Conditional Access to flag or block logins from unfamiliar geographies or anonymous proxies.
4. **Monitor Graph API and Exchange audit logs** for unexpected mailbox search or calendar enumeration activity.
5. **Restrict ITSM integration scopes** to least-privilege API permissions to reduce the blast radius of future credential compromise.

## References

- [The Hacker News — Microsoft Links Ivanti Credential Abuse to Storm-3429](https://thehackernews.com/2026/12/microsoft-links-ivanti-credential-abuse.html)
