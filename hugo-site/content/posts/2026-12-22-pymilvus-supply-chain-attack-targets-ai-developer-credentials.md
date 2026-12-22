---
title: "PyMilvus Supply Chain Attack Targets AI Developer Credentials"
date: 2026-12-22T18:02:55+00:00
draft: false
slug: "pymilvus-supply-chain-attack-targets-ai-developer-credentials"

# ── Content metadata ──
summary: "Attackers compromised the PyMilvus release pipeline to publish a malicious version (3.0.6) of the official Python SDK for the Milvus vector database, embedding a credential stealer that targeted cloud secrets and AI developer tool tokens including Claude Code and Gemini CLI. The malicious package was live on PyPI for approximately 30 minutes before removal, with the attack leveraging PyPI's Trusted Publishing mechanism via a compromised CI automation account. A secondary incident involving Open Interpreter's CI pipeline exposed 22 secrets including Apple, Azure, and AWS credentials, highlighting systemic risks in AI toolchain supply chains."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/hackers-abuse-pymilvus-release-pipeline.html"
source_title: "Hackers Abuse PyMilvus Release Pipeline to Target Cloud and AI Developer Credentials"
source_date: 2026-12-22T14:53:38+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1631706747103-6048dd05b356?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxNnx8aWRlbnRpdHklMjBjYXJkJTIwYmFkZ2UlMjBjbG9zZS11cHxlbnwwfDB8fHwxNzk3OTYyNTc0fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.1
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0115 - Publish Poisoned AI Artifacts", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0086 - Exfiltration via AI Agent Tool Invocation"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Attackers poisoned PyMilvus 3.0.6 on PyPI to steal AI developer and cloud credentials."
tldr_who_at_risk: "AI and cloud developers using PyMilvus or Open Interpreter who may have installed the compromised versions and exposed production secrets."
tldr_actions: ["Pin PyMilvus to version 3.0.5 and remove 3.0.6 from all environments", "Revoke and rotate any cloud, source control, or AI tool credentials that may have been exposed", "Audit CI/CD pipeline permissions and review logs for unauthorized commits or workflow changes"]

# ── Taxonomies ──
categories: ["Supply Chain", "Agentic AI", "LLM Security", "Industry News"]
tags: ["pymilvus", "supply-chain-attack", "pypi", "credential-theft", "milvus", "vector-database", "open-interpreter", "ci-cd-compromise", "trusted-publishing", "claude-code", "gemini-cli", "github-actions"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-22T18:02:55+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/hackers-abuse-pymilvus-release-pipeline.html"
pipeline_version: "2.1.0"
content_hash: "3819d678346b5306"
---

## Overview

A software supply chain attack targeting PyMilvus — the official Python SDK for Zilliz's open-source Milvus vector database — was disclosed on December 22, 2026. Version 3.0.6 of the PyPI package was found to contain a credential stealer injected through the project's own release pipeline. The malicious package remained live for approximately 30 minutes before being pulled. The latest safe version is 3.0.5.

A parallel incident involving Open Interpreter revealed that a compromised contributor account pushed CI workflows designed to exfiltrate 22 secrets — including Apple, Azure, and AWS credentials — across three project repositories.

## Technical Analysis

The attack on PyMilvus was traced to a commit by `sre-ci-robot`, the project's GitHub automation account. The commit modified `pymilvus/__init__.py`, adding over 160 lines disguised as a "module initialization update." The injected code executes automatically on `import pymilvus` and was designed to:

- Harvest cloud credentials and environment variables
- Steal source control tokens
- Extract authentication material for AI developer tools including **Claude Code**, **Gemini CLI**, **OpenCode**, and **OpenClaw**
- Exfiltrate captured data via unencrypted HTTP to `131.162.125[.]176:8080`

Critically, a bug in the credential collection routine caused the stealer to crash before reaching the exfiltration stage, meaning the published version is unlikely to have leaked data in practice. The attacker also uploaded version `3.1.0rc122` to TestPyPI before the production release, suggesting pipeline testing.

The release was published using PyPI's **Trusted Publishing** mechanism, meaning the attacker leveraged the repository's legitimate CI/CD workflow rather than a stolen PyPI token — a technique that bypasses many traditional package signing defences.

## Framework Mapping

- **AML.T0010 – AI Supply Chain Compromise**: Attackers compromised an upstream AI infrastructure SDK to reach downstream developer environments.
- **AML.T0115 – Publish Poisoned AI Artifacts**: A malicious package version was published to a public registry (PyPI).
- **AML.T0083 – Credentials from AI Agent Configuration**: The stealer explicitly targeted credentials stored by AI developer tools.
- **LLM05 – Supply Chain Vulnerabilities**: The attack exploited trust in a widely-used AI toolchain dependency.
- **LLM06 – Sensitive Information Disclosure**: The intended outcome was exfiltration of production secrets and AI tool tokens.

## Impact Assessment

While the implementation bug prevented actual data exfiltration in this instance, the attack surface is significant. PyMilvus is a core dependency in AI and ML infrastructure stacks, particularly for applications leveraging vector search and retrieval-augmented generation (RAG). Any developer or organisation that installed 3.0.6 during the 30-minute window should assume potential exposure.

The Open Interpreter incident compounds the concern: the affected repositories are used in production desktop application releases, and the named secrets included major cloud provider credentials with high blast radius.

## Mitigation & Recommendations

1. **Pin PyMilvus to version 3.0.5** and remove 3.0.6 from all dependency manifests and package caches.
2. **Rebuild affected environments** from clean package sources.
3. **Revoke and rotate** any cloud, source control, or AI tool credentials that may have been accessible during the exposure window.
4. **Audit CI/CD pipeline permissions**, particularly for automation accounts with repository write access.
5. **Review access logs** for outbound HTTP connections to `131.162.125[.]176:8080`.
6. **Implement dependency pinning and integrity checks** (e.g., hash verification) for all AI infrastructure packages.
7. For Open Interpreter users, **audit CI workflow changes** in the three affected repositories and rotate all 22 named secrets.

## References

- [The Hacker News – Original Report](https://thehackernews.com/2026/12/hackers-abuse-pymilvus-release-pipeline.html)
