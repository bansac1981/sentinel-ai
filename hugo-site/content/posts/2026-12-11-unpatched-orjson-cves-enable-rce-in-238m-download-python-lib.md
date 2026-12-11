---
title: "Unpatched orjson CVEs Enable RCE in 238M-Download Python Lib"
date: 2026-12-11T18:05:42+00:00
draft: false
slug: "unpatched-orjson-cves-enable-rce-in-238m-download-python-lib"

# ── Content metadata ──
summary: "Five critical unpatched CVEs in orjson, a Python JSON library with 238 million monthly downloads, allow privilege escalation, information disclosure, and arbitrary code execution. Trail of Bits and OpenAI discovered the flaws using GPT-5.6, GPT-6, and GPT-6 Cyber \u2014 making this a notable case of AI-assisted vulnerability research. The maintainer has not issued fixes despite coordinated disclosure attempts, leaving thousands of dependent packages exposed."
source: "BleepingComputer"
source_url: "https://www.bleepingcomputer.com/news/security/unpatched-critical-orjson-python-library-flaws-allow-code-execution"
source_title: "Unpatched critical orjson Python library flaws allow code execution"
source_date: 2026-12-11T17:48:35+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1542226957-a2334753ab78?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHw5fHxicmlkZ2UlMjBpbnNwZWN0aW9uJTIwZW5naW5lZXIlMjBhcmNoaXRlY3R1cmV8ZW58MHwwfHx8MTc5NzAxMjM0Mnww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.8
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0047 - AI-Enabled Product or Service", "AML.T0010 - AI Supply Chain Compromise", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM02 - Insecure Output Handling"]

# ── TL;DR ──
tldr_what: "Five critical unpatched CVEs in orjson enable RCE, privilege escalation, and data exposure across 238M monthly downloads."
tldr_who_at_risk: "Any application or service using orjson versions up to 3.13.0 \u2014 including web APIs, data pipelines, and AI/ML workloads \u2014 is directly at risk."
tldr_actions: ["Audit all direct and transitive dependencies for orjson usage and assess exposure", "Consider temporarily replacing orjson with Python's standard json library until patches are available", "Monitor Trail of Bits and orjson release channels for a patched version and apply immediately when published"]

# ── Taxonomies ──
categories: ["Supply Chain", "Research", "Industry News"]
tags: ["orjson", "python", "cve-2026-111182", "cve-2026-111186", "cve-2026-111189", "cve-2026-120505", "cve-2026-120506", "heap-buffer-overflow", "rce", "supply-chain", "ai-assisted-research", "trail-of-bits", "openai", "unpatched", "json-deserialization"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-11T18:05:42+00:00"
feed_source: "bleepingcomputer"
original_url: "https://www.bleepingcomputer.com/news/security/unpatched-critical-orjson-python-library-flaws-allow-code-execution"
pipeline_version: "2.1.0"
content_hash: "a5da89527fcf2bd2"
---

## Overview

Five critical vulnerabilities in **orjson**, one of Python's most widely used JSON serialization libraries with over 238 million monthly downloads, remain unpatched as of December 2026. Researchers at **Trail of Bits** and **OpenAI** identified the flaws and attempted coordinated disclosure with the library's maintainer, but two subsequent releases (3.12.0 and 3.13.0) shipped without fixes. The vulnerabilities allow attackers to escalate privileges, disclose sensitive data, and execute arbitrary code — a severe risk given orjson's deep penetration across web APIs, data pipelines, and AI/ML infrastructure.

Notably, the flaws were discovered using **GPT-5.6, GPT-6, and GPT-6 Cyber** on July 25, 2026, marking a significant public example of frontier AI models being used in offensive vulnerability research at scale.

## Technical Analysis

The five CVEs cover a range of memory safety and logic flaws:

- **CVE-2026-111182**: Improper hash collision validation during JSON deserialization allows key substitution, enabling authorization bypass and privilege escalation. Affects versions 2.0.10–3.13.0.
- **CVE-2026-111186**: Insufficient memory bounds checking when serializing mixed arrays (strings + numbers) can crash applications, disclose memory contents, or allow arbitrary code execution. Affects 3.12.0–3.13.0.
- **CVE-2026-111189**: Use-after-free condition in the deserializer — accessing a released memory buffer — can crash applications or expose data from adjacent requests. Affects 3.5.0–3.13.0.
- **CVE-2026-120505 / CVE-2026-120506**: Heap buffer overflows during serialization of nested arrays and NumPy floating-point arrays, potentially leading to denial of service or remote code execution.

Researchers demonstrated that CVE-2026-111182 can be exploited to forge a valid admin JWT token via deserialization manipulation, dramatically illustrating the real-world privilege escalation risk.

## Framework Mapping

- **AML.T0047 (AI-Enabled Product or Service)**: The vulnerabilities were discovered using OpenAI's GPT-6 Cyber model, representing direct AI involvement in the vulnerability research pipeline.
- **AML.T0010 (AI Supply Chain Compromise)**: orjson is a transitive dependency of approximately 17,000 packages, making it a high-impact supply chain attack surface for AI and non-AI workloads alike.
- **LLM05 (Supply Chain Vulnerabilities)**: AI/ML systems frequently ingest or emit JSON via orjson; unpatched deserialization flaws introduce risk directly into LLM serving stacks and data pipelines.

## Impact Assessment

With ~3,000 direct and ~17,000 indirect dependent packages, the blast radius of these vulnerabilities is substantial. Any Python application processing untrusted JSON input via orjson — including LLM APIs, RAG pipelines, and ML model serving endpoints — is potentially exploitable. The JWT forgery proof-of-concept elevates CVE-2026-111182 to an immediately weaponisable finding. No patch exists as of publication.

## Mitigation & Recommendations

1. **Audit dependencies**: Identify all direct and transitive uses of orjson in your codebase and infrastructure using tools such as `pip-audit` or `syft`.
2. **Temporary replacement**: Consider substituting orjson with Python's standard `json` module or `ujson` for environments processing untrusted input, accepting the performance trade-off until a fix is released.
3. **Input validation**: Apply strict schema validation and size limits on all JSON inputs before deserialization as a defence-in-depth measure.
4. **Monitor for patches**: Subscribe to orjson's GitHub releases and Trail of Bits' disclosure feed; apply any security release immediately.
5. **Restrict network exposure**: Where orjson processes externally supplied JSON, isolate those services from sensitive internal resources to limit lateral movement potential.

## References

- [BleepingComputer — Unpatched critical orjson Python library flaws allow code execution](https://www.bleepingcomputer.com/news/security/unpatched-critical-orjson-python-library-flaws-allow-code-execution)
