---
title: "MCP Servers Probed by 877 IPs as AI Tool Scanning Surges"
date: 2026-12-17T11:51:39+00:00
draft: false
slug: "mcp-servers-probed-by-877-ips-as-ai-tool-scanning-surges"

# ── Content metadata ──
summary: "Honeypot data collected between August and November 2026 reveals a sharp rise in internet-wide scanning for exposed Model Context Protocol (MCP) servers, with 2,969 requests logged from 877 unique source addresses. MCP servers represent a critical attack surface because they expose the full capability surface of AI agents \u2014 tools, data sources, and execution paths \u2014 to any unauthenticated requester. The data also shows AI-named credentials appearing in SSH login attempts, suggesting threat actors are actively probing for AI infrastructure components."
source: "SANS Internet Storm Center"
source_url: "https://isc.sans.edu/diary/rss/33596"
source_title: "Probing for AI Tooling: MCP Scans and AI-Named SSH Logins &#x5b;Guest Diary&#x5d;, (Thu, Dec 17th)"
source_date: 2026-12-17T11:41:08+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxfHxBZ2VudGljJTIwQUklMjBjeWJlcnNlY3VyaXR5JTIwdGVjaG5vbG9neXxlbnwwfDB8fHwxNzk3NTA4Mjk4fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0084 - Discover AI Agent Configuration", "AML.T0040 - AI Model Inference API Access", "AML.T0063 - Discover LLM System Information", "AML.T0069 - Discover LLM System Information"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM07 - Insecure Plugin Design", "LLM08 - Excessive Agency", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Internet-wide scans for exposed MCP servers surged to ~1,000 requests/day by November 2026."
tldr_who_at_risk: "Any organisation running an internet-exposed MCP server without authentication is at risk of full agent capability enumeration."
tldr_actions: ["Audit all MCP server deployments and restrict public internet exposure immediately", "Require authentication on all MCP endpoints and monitor for JSON-RPC initialisation handshakes", "Block or alert on requests to known MCP paths (/mcp, /sse, /api/mcp, mcp.json) from unexpected sources"]

# ── Taxonomies ──
categories: ["Agentic AI", "LLM Security", "Research", "Industry News"]
tags: ["mcp", "model-context-protocol", "ai-agent", "honeypot", "reconnaissance", "internet-scanning", "ssh-brute-force", "exposed-endpoints", "dshield", "infrawatch", "reposify", "json-rpc"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal", "researcher"]

# ── Pipeline metadata ──
fetched_at: "2026-12-17T11:51:39+00:00"
feed_source: "sans_isc"
original_url: "https://isc.sans.edu/diary/rss/33596"
pipeline_version: "2.1.0"
content_hash: "04e30e40c50b418c"
---

## Overview

A SANS Internet Storm Center guest diary published in December 2026 documents a significant and accelerating trend: mass internet scanning for exposed Model Context Protocol (MCP) servers. Using two DShield honeypots — one on a residential connection in Qatar and one hosted on Azure UAE North — the researcher logged 2,969 MCP-related requests from 877 unique source IP addresses between 21 August and 11 November 2026. By early November, ISC-wide DShield telemetry indicated approximately 1,000 MCP probe requests per day across the sensor network, up from near-zero in mid-2025.

MCP is the protocol that enables AI assistants and agents to invoke external tools and read data sources. An exposed, unauthenticated MCP server effectively publishes a complete capability manifest of everything an AI agent can do — making it a high-value reconnaissance target for adversaries seeking to abuse or pivot through AI infrastructure.

## Technical Analysis

The researcher categorised observed requests into two behavioural groups:

- **Path-only probes (614 sources):** Simple HTTP GET requests targeting known MCP endpoint paths such as `/mcp`, `/api/mcp`, `/sse`, `/mcp_message`, and `mcp.json` variants. These are consistent with automated scanner tooling checking for endpoint existence.
- **Handshake attempts (263 sources):** Requests that included a valid JSON-RPC body — the actual MCP initialisation exchange. These represent a more sophisticated and targeted attempt to interact with and enumerate a live MCP server.

Attribution via forward-confirmed reverse DNS identified the majority of scanning activity as originating from known commercial reconnaissance operators: Reposify (234 addresses), internet-census (23 addresses), and Infrawatch (542+ addresses). Approximately 78 addresses remained unattributed or only likely-attributed.

The same sensors also logged SSH login attempts using AI tool and framework names as usernames — a separate but complementary signal that attackers are actively targeting AI-specific infrastructure components beyond the web layer.

## Framework Mapping

- **AML.T0084 – Discover AI Agent Configuration:** The core activity observed — systematic enumeration of MCP endpoints to map agent capabilities.
- **AML.T0040 – AI Model Inference API Access:** JSON-RPC handshake attempts indicate adversaries seeking to interact with exposed AI inference or tool-calling interfaces.
- **AML.T0063 / AML.T0069 – Discover LLM System Information:** Enumerating MCP manifests reveals the tools, data sources, and permissions available to an AI agent.
- **LLM07 – Insecure Plugin Design / LLM08 – Excessive Agency:** Exposed MCP servers without authentication are a direct manifestation of insecure plugin design and may grant excessive capability to unauthenticated callers.

## Impact Assessment

Organisations deploying AI agents with MCP integrations — particularly those exposed to the public internet without authentication — face a material risk of capability enumeration, leading to targeted exploitation of specific tools or data sources. The escalation from ~150 requests/day in early 2026 to ~1,000/day by November indicates this attack surface is being systematically catalogued by multiple operators. The presence of AI-named SSH credentials further suggests intentional targeting of AI infrastructure rather than generic opportunistic scanning.

## Mitigation & Recommendations

1. **Restrict MCP server exposure:** MCP servers should never be publicly accessible without authentication. Place them behind VPNs, private networks, or authenticated reverse proxies.
2. **Monitor for MCP endpoint probes:** Add detection rules for HTTP requests to `/mcp`, `/sse`, `/api/mcp`, `mcp.json`, and JSON-RPC bodies from unexpected source IPs.
3. **Rotate credentials and audit SSH configs:** Given AI-tool-named SSH login attempts, review authorised key lists and enforce key-based authentication only.
4. **Inventory all MCP deployments:** Conduct a full audit of any MCP-enabled AI agent infrastructure, including developer and staging environments.

## References

- SANS ISC Guest Diary: https://isc.sans.edu/diary/rss/33596
