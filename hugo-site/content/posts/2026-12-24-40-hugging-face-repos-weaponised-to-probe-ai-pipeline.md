---
title: "40+ Hugging Face Repos Weaponised to Probe AI Pipeline"
date: 2026-12-24T12:47:12+00:00
draft: false
slug: "40-hugging-face-repos-weaponised-to-probe-ai-pipeline"

# ── Content metadata ──
summary: "JFrog researchers uncovered a coordinated campaign using 40+ Hugging Face repositories to test attack vectors against AI model ingestion infrastructure, with fal.ai identified as the apparent target. The repositories contained malicious pickle payloads, SSRF probes, malformed SafeTensors files, and injection test cases designed to exploit unsafe deserialization and cloud metadata endpoints. The operation spanned two linked accounts \u2014 one newly created and one with years of ML publishing history \u2014 indicating a sophisticated, multi-vector reconnaissance effort against AI backend infrastructure."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/researchers-uncover-40-hugging-face.html"
source_title: "Researchers Uncover 40+ Hugging Face Repositories Used to Test Attacks on AI Infrastructure"
source_date: 2026-12-24T09:24:19+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1696272440000-0808a203c852?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxMnx8SHVnZ2luZyUyMEZhY2UlMjBTdXBwbHklMjBDaGFpbiUyMHRlY2hub2xvZ3l8ZW58MHwwfHx8MTc5ODExNjQzMXww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.5
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0115 - Publish Poisoned AI Artifacts", "AML.T0043 - Craft Adversarial Data", "AML.T0084 - Discover AI Agent Configuration", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM02 - Insecure Output Handling", "LLM06 - Sensitive Information Disclosure", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "40+ Hugging Face repos deployed malicious payloads to probe AI model ingestion pipelines for exploitable weaknesses."
tldr_who_at_risk: "AI platforms and cloud services that automatically ingest or process Hugging Face-hosted LoRA models are most directly exposed to unsafe deserialization and SSRF attacks."
tldr_actions: ["Audit all Hugging Face model ingestion pipelines for unsafe pickle deserialization and enforce SafeTensors-only loading", "Block outbound webhook and cloud metadata endpoint access from model processing workers", "Implement allowlisting for trusted Hugging Face accounts before ingesting externally published models"]

# ── Taxonomies ──
categories: ["Supply Chain", "Adversarial ML", "LLM Security", "Research"]
tags: ["hugging-face", "pickle-deserialization", "ssrf", "ai-supply-chain", "safetensors", "lora", "fal-ai", "cloud-metadata", "model-ingestion", "aws-metadata", "jfrog", "reconnaissance"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-24T12:47:12+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/researchers-uncover-40-hugging-face.html"
pipeline_version: "2.1.0"
content_hash: "9e1f01938ac21ef7"
---

## Overview

Cybersecurity firm JFrog has disclosed details of a coordinated reconnaissance campaign abusing Hugging Face repositories to systematically probe AI model ingestion infrastructure. Researchers identified more than 40 purpose-built repositories spanning two accounts — one newly created on December 20, 2026, and one with an established publishing history dating to July 2023 — both publishing campaign-linked artifacts on the same day. The intended target appears to be fal.ai, a platform that processes Hugging Face-hosted LoRA (Low-Rank Adaptation) models.

The campaign is notable for its multi-vector approach: rather than betting on a single exploit, the operator published a diverse toolkit designed to identify weaknesses across the entire model processing pipeline.

## Technical Analysis

JFrog identified six distinct payload categories hosted across the identified repositories:

1. **Malicious pickle files** — Designed to execute environment and cloud metadata reconnaissance upon deserialization, exfiltrating data to a `webhook.site` collector endpoint. Python's `pickle` format is inherently unsafe as it allows arbitrary code execution during deserialization.

2. **SSRF probes** — Crafted to reach AWS and Google Cloud internal metadata services (`169.254.169.254`), localhost services on ports 3000, 6379 (Redis), 8500 (Consul), 9090 (Prometheus), 4646 (Nomad), 8188 (ComfyUI), enabling internal network mapping.

3. **Malformed SafeTensors files** — Designed to stress-test parser validation and error handling in SafeTensors implementations, potentially uncovering parsing vulnerabilities in what is widely considered the safer alternative to pickle.

4. **Injection test cases** — Probing whether model metadata and configuration fields (e.g., model cards) could be used to inject content into backend processing systems.

The two accounts were linked through shared webhook.site collectors, identical model card templates, matching publishing timestamps, and common campaign identifiers such as `probe44896` appearing in repository names across both accounts.

A Hugging Face Space named `brandkit-site` hosted by one account was also found to contain browser-based reconnaissance scripts targeting internal services and cloud metadata endpoints.

## Framework Mapping

- **AML.T0115 (Publish Poisoned AI Artifacts)**: Malicious pickle and SafeTensors files published to Hugging Face to compromise downstream consumers.
- **AML.T0010 (AI Supply Chain Compromise)**: The campaign targets the model ingestion supply chain of AI platforms.
- **AML.T0043 (Craft Adversarial Data)**: Specially constructed model files designed to trigger vulnerabilities in parsing and processing infrastructure.
- **LLM05 (Supply Chain Vulnerabilities)**: External model repositories used as an attack vector against AI backend services.
- **LLM06 (Sensitive Information Disclosure)**: SSRF and pickle payloads designed to harvest cloud credentials and environment metadata.

## Impact Assessment

AI platforms that automatically download and process community-contributed models from Hugging Face — particularly those ingesting LoRA adapters — are directly in scope. Successful exploitation could yield cloud IAM credentials via metadata endpoint access, internal network topology disclosure, and potential remote code execution via unsafe pickle deserialization. The involvement of a long-standing account blends malicious repositories into an apparently legitimate publishing history, reducing suspicion during automated ingestion.

## Mitigation & Recommendations

- **Enforce SafeTensors-only model loading** and validate all inputs; do not load pickle-format model files from untrusted sources.
- **Sandbox model ingestion workers** with egress filtering to block outbound connections to external webhook collectors and restrict access to cloud metadata endpoints.
- **Implement account trust scoring** for Hugging Face model sources, applying enhanced scrutiny to newly registered accounts or unusual naming patterns.
- **Monitor for SSRF indicators** in model processing logs, specifically probes to `169.254.169.254` and internal service ports.
- **Audit SafeTensors parser implementations** for edge-case handling of malformed inputs.

## References

- [The Hacker News — Researchers Uncover 40+ Hugging Face Repositories Used to Test Attacks on AI Infrastructure](https://thehackernews.com/2026/12/researchers-uncover-40-hugging-face.html)
