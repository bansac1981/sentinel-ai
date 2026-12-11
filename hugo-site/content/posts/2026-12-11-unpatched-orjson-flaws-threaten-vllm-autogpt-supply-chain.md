---
title: "Unpatched orjson Flaws Threaten vLLM, AutoGPT Supply Chain"
date: 2026-12-11T10:14:27+00:00
draft: false
slug: "unpatched-orjson-flaws-threaten-vllm-autogpt-supply-chain"

# ── Content metadata ──
summary: "Trail of Bits discovered critical unpatched vulnerabilities in orjson, a widely-used Python/C JSON parsing library with 227 million monthly PyPI downloads. The maintainer has not released a patch, leaving downstream AI and ML frameworks including vLLM, AutoGPT, DSPy, and Streamlit exposed to attacks via untrusted JSON input. Users are advised to remove orjson or migrate to the meteorjson fork immediately."
source: "Simon Willison"
source_url: "https://simonwillison.net/2026/Dec/11/unpatched-critical-vulnerabilities-in-orjson"
source_title: "Unpatched critical vulnerabilities in orjson"
source_date: 2026-12-11T08:30:19+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.pexels.com/photos/9801351/pexels-photo-9801351.jpeg?auto=compress&cs=tinysrgb&h=650&w=940"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0047 - AI-Enabled Product or Service"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities"]

# ── TL;DR ──
tldr_what: "Critical unpatched vulnerabilities in orjson expose 227M monthly PyPI downloads to attack."
tldr_who_at_risk: "Any application using orjson to parse untrusted JSON, including AI frameworks vLLM, AutoGPT, and DSPy, is directly at risk."
tldr_actions: ["Remove orjson from your dependency tree or switch to the meteorjson fork immediately", "Audit all direct and transitive dependencies for orjson usage across your projects", "Monitor Trail of Bits and orjson advisories for a patched upstream release"]

# ── Taxonomies ──
categories: ["Supply Chain", "LLM Security", "Industry News"]
tags: ["orjson", "supply-chain", "unpatched-vulnerability", "python", "json-parsing", "vllm", "autogpt", "trail-of-bits", "pypi", "dspy", "meteorjson"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-11T10:14:27+00:00"
feed_source: "simonwillison"
original_url: "https://simonwillison.net/2026/Dec/11/unpatched-critical-vulnerabilities-in-orjson"
pipeline_version: "2.1.0"
content_hash: "44cff400bfb49c47"
---

## Overview

Trail of Bits, a prominent security research firm, has disclosed critical unpatched vulnerabilities in **orjson**, a high-performance Python/C JSON parsing library. With approximately 227 million monthly downloads and a ranking of 155th most popular package on PyPI, orjson is deeply embedded in the Python ecosystem — including numerous AI and machine learning frameworks. The maintainer has not released a patched version, leaving a large attack surface unmitigated.

The exposure is particularly acute for AI security because major LLM infrastructure tools — including **vLLM**, **AutoGPT**, **DSPy**, and **Streamlit** — list orjson as a dependency. JSON parsing from untrusted sources is a core operation in these systems, making exploitation feasible in real-world deployments.

## Technical Analysis

The specific vulnerability details have not been fully disclosed in the linked report, consistent with responsible disclosure practices given the unpatched status. What is confirmed:

- The vulnerabilities are **critical severity**, discovered by Trail of Bits.
- The attack vector involves processing **JSON from untrusted sources**, an extremely common use case for orjson.
- The C-level implementation of orjson (for performance) increases the risk of memory-safety issues such as buffer overflows or use-after-free conditions.
- Despite Trail of Bits' attempts, the maintainer has not shipped a fix, creating a zero-day scenario for all current users.

The recommended remediation is either:
1. **Remove orjson entirely** and fall back to Python's standard `json` module.
2. **Switch to `meteorjson`**, a community fork that reportedly incorporates the necessary patches.

## Framework Mapping

- **AML.T0010 – AI Supply Chain Compromise**: The vulnerability exists in a foundational library consumed by AI/ML tooling. An attacker exploiting this in a vLLM or AutoGPT deployment would be attacking AI infrastructure via a compromised supply chain component.
- **AML.T0047 – AI-Enabled Product or Service**: The affected dependents (vLLM, AutoGPT, DSPy) are directly AI-enabled products whose security posture is degraded by this unpatched dependency.
- **LLM05 – Supply Chain Vulnerabilities**: This is a textbook case of OWASP's LLM supply chain risk — a widely trusted third-party package introduces critical exposure into LLM serving and agent frameworks.

## Impact Assessment

The blast radius is significant:

- **vLLM** (LLM inference serving) could be targeted to achieve code execution or denial of service during model inference pipelines.
- **AutoGPT** and **DSPy** (agentic AI frameworks) process JSON extensively for tool calls, API responses, and inter-agent communication — all potential attack surfaces.
- Any enterprise or researcher running these frameworks with externally sourced data is exposed.
- The unpatched status means no CVE patch timeline is available, extending exposure indefinitely until maintainer action or migration.

## Mitigation & Recommendations

1. **Audit immediately**: Run `pip show orjson` and check `pip-audit` or `safety` tools across all environments.
2. **Replace orjson**: Either uninstall and use `json` (stdlib) or pin to `meteorjson` as a drop-in replacement.
3. **Check transitive dependencies**: Frameworks like vLLM may pull orjson in without explicit declaration — inspect full dependency trees with `pip list` or `pipdeptree`.
4. **Restrict untrusted JSON input**: As a temporary control, validate and sanitise JSON payloads before passing them to any parser.
5. **Monitor advisories**: Watch Trail of Bits' disclosure and the orjson GitHub repository for any upstream patch.

## References

- [Simon Willison's Weblog – Unpatched critical vulnerabilities in orjson](https://simonwillison.net/2026/Dec/11/unpatched-critical-vulnerabilities-in-orjson/)
