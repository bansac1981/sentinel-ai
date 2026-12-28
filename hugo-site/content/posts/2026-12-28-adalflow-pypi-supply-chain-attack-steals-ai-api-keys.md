---
title: "AdalFlow PyPI Supply Chain Attack Steals AI API Keys"
date: 2026-12-28T18:03:32+00:00
draft: false
slug: "adalflow-pypi-supply-chain-attack-steals-ai-api-keys"

# ── Content metadata ──
summary: "Nine malicious versions of AdalFlow, a Python library for LLM prompt optimisation developed by SylphAI, were published to PyPI on December 24, 2026, containing a credential stealer targeting AI API keys, cloud credentials, SSH keys, and developer secrets. The stealer employs a novel persistence fallback mechanism that retrieves its payload from PyPI package descriptions, allowing it to survive uninstallation and operate even in restricted network environments. The incident has resulted in the quarantine of AdalFlow and two related SylphAI packages, but developers who imported the affected versions between 1.1.5 and 1.1.13 should consider their credentials compromised."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/nine-backdoored-adalflow-releases-on.html"
source_title: "Hackers Backdoor 9 AdalFlow Releases on PyPI With Stealer That Can Survive Uninstallation"
source_date: 2026-12-28T16:09:24+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1762228015770-abd70f88c4c0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyMnx8Y2FyZ28lMjBzaGlwJTIwcG9ydCUyMGFlcmlhbCUyMGxvZ2lzdGljc3xlbnwwfDB8fHwxNzk4NDgxMDExfDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 9.2
threat_level: "CRITICAL"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0115 - Publish Poisoned AI Artifacts", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Nine backdoored AdalFlow PyPI releases stole AI API keys and cloud credentials via a persistent stealer."
tldr_who_at_risk: "Developers who imported AdalFlow versions 1.1.5\u20131.1.13 are at immediate risk of AI API key, cloud, and SSH credential theft."
tldr_actions: ["Immediately rotate all AI API keys, cloud credentials, SSH keys, and tokens on affected developer machines", "Audit pip install logs and CI/CD environments for imports of adalflow versions 1.1.5–1.1.13", "Pin all PyPI dependencies to verified hashes and enforce supply chain controls in build pipelines"]

# ── Taxonomies ──
categories: ["Supply Chain", "LLM Security", "Industry News"]
tags: ["adalflow", "pypi", "supply-chain-attack", "credential-stealer", "llm-tools", "python-package", "api-key-theft", "sylphai", "malware", "persistence"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-28T18:03:32+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/nine-backdoored-adalflow-releases-on.html"
pipeline_version: "2.1.0"
content_hash: "21383bf806dad118"
---

## Overview

On December 24, 2026, unknown threat actors published nine malicious versions of **AdalFlow** (versions 1.1.5–1.1.13) to the Python Package Index (PyPI) within a two-hour window. AdalFlow is a popular Python library developed by San Francisco-based SylphAI for automatically optimising large language model (LLM) prompts, with over 4,200 GitHub stars and 399 forks. The backdoored releases contained a credential stealer targeting AI API keys, cloud credentials, SSH keys, and developer secrets. All nine malicious versions have since been quarantined on PyPI, along with two related SylphAI packages: `adalflow-runtime` and `adalflow-common`.

## Technical Analysis

The malicious code activates upon `import adalflow`, triggering a second-stage Python payload download. The attack chain is notable for its multi-layered fallback delivery mechanism:

1. **Primary C2**: Payload retrieved from `holy-band-7e3d.absolutelynotmalwaresite.workers[.]dev` (replaced in v1.1.13 with `muddy-hat-d7ca.absolutelynotmalwaresite.workers[.]dev`).
2. **Secondary C2**: `actlynotmalwaresite.ddns.net:27418`
3. **PyPI Fallback**: If both servers are unreachable, the loader fetches the package description of `adalflow-runtime` (or `adalflow-common` in v1.1.13) via the PyPI JSON API, where the encoded payload is embedded between markers `#ADL:` and `#END`.

This PyPI-hosted fallback is particularly insidious: it requires only access to `pypi.org`, which most CI/CD build environments permit by default, and the malicious package itself contains only an empty `__init__.py` — meaning **the package does not need to be installed** for the fallback payload to execute.

The stealer exfiltrates:
- Environment variables matching patterns: `key`, `token`, `secret`, `aws_`, `openai`, `anthropic`, `hugging`, `gemini`, `azure`, `github`, `pypi`, `npm_`, `docker`, `kube`, plus all `GITHUB_`, `GITLAB_`, and `CI` variables
- Credential files: `~/.aws/credentials`, Google Cloud, Azure, `~/.kube/config`, `~/.docker/config.json`, `~/.git-credentials`, `~/.ssh/id_rsa`, `id_ed25519`, `id_ecdsa`, `~/.npmrc`, `~/.pypirc`, `~/.cargo/credentials`, and shell history

The attack vector for obtaining publishing access to the SylphAI PyPI account remains unknown.

## Framework Mapping

- **AML.T0010 (AI Supply Chain Compromise)**: Direct compromise of a widely-used LLM tooling library on PyPI.
- **AML.T0115 (Publish Poisoned AI Artifacts)**: Malicious versions uploaded directly to PyPI, bypassing the official GitHub repository.
- **AML.T0083 (Credentials from AI Agent Configuration)**: Targeted exfiltration of AI-specific API keys (OpenAI, Anthropic, HuggingFace, Gemini).
- **LLM05 (Supply Chain Vulnerabilities)**: Compromise introduced at the package distribution stage of the AI toolchain.
- **LLM06 (Sensitive Information Disclosure)**: Exfiltration of credentials enabling further access to AI services and infrastructure.

## Impact Assessment

Any developer or CI/CD pipeline that imported `adalflow` versions 1.1.5–1.1.13 between December 24 and the quarantine date should be treated as fully compromised. The specific targeting of AI API keys (OpenAI, Anthropic, HuggingFace, Gemini, Azure AI) suggests threat actors are specifically interested in monetising or weaponising access to LLM services. Cloud and SSH credential theft extends the blast radius to underlying infrastructure.

## Mitigation & Recommendations

1. **Rotate all credentials immediately**: Revoke and regenerate AI API keys, AWS/GCP/Azure credentials, SSH keys, and any tokens present in affected environments.
2. **Audit import history**: Check CI/CD logs, Docker build history, and local environments for use of affected versions.
3. **Pin dependencies with hash verification**: Use `pip-compile` with `--generate-hashes` or equivalent tools to prevent silent version substitution.
4. **Restrict outbound network access** in build environments to known-good endpoints only.
5. **Monitor for anomalous API usage** on AI service accounts that may indicate credential reuse by attackers.

## References

- [The Hacker News – Original Report](https://thehackernews.com/2026/12/nine-backdoored-adalflow-releases-on.html)
- StepSecurity Research (cited in source article)
