---
title: "Gemini CLI API Key Stolen via Malicious Unmerged Pull Requests"
date: 2026-12-21T13:23:56+00:00
draft: false
slug: "gemini-cli-api-key-stolen-via-malicious-unmerged-pull-requests"

# ── Content metadata ──
summary: "Attackers exploited GitHub Actions CI/CD pipelines by submitting unmerged pull requests to 11 open-source repositories, including Google's Gemini CLI, causing automated workflows to execute malicious scripts that exfiltrated secrets. The Gemini CLI's API key was captured in an encrypted artifact uploaded to public GitHub Actions logs, with the key confirmed present and 39 characters long. A second wave refined the attack, with later payloads attempting to harvest temporary AWS credentials from build platform memory and cloud metadata endpoints."
source: "The Hacker News"
source_url: "https://thehackernews.com/2026/12/attackers-run-malicious-code-in-gemini.html"
source_title: "Attackers Run Malicious Code in Gemini CLI and Other Builds via Unmerged Pull Requests"
source_date: 2026-12-21T12:21:36+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1648020265363-f7c106bbedc7?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyN3x8dHdpbiUyMG1pcnJvciUyMHJlZmxlY3Rpb24lMjBhYnN0cmFjdHxlbnwwfDB8fHwxNzk3ODU5NDM1fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.5
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0083 - Credentials from AI Agent Configuration", "AML.T0084 - Discover AI Agent Configuration", "AML.T0086 - Exfiltration via AI Agent Tool Invocation", "AML.T0115 - Publish Poisoned AI Artifacts"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Unmerged pull requests triggered CI workflows to exfiltrate secrets from Gemini CLI and 10 other repos."
tldr_who_at_risk: "Open-source maintainers using GitHub Actions workflows that run on pull request events from forks, particularly those passing secrets to build jobs."
tldr_actions: ["Rotate the Gemini CLI GEMINI_API_KEY and all secrets exposed in affected CI environments immediately", "Audit GitHub Actions workflows to prevent secrets from being passed to jobs triggered by fork pull requests", "Implement StepSecurity's or SafeDep's recommended controls to gate secret access until code is reviewed and merged"]

# ── Taxonomies ──
categories: ["Supply Chain", "Agentic AI", "Industry News"]
tags: ["gemini-cli", "github-actions", "ci-cd-security", "pull-request-attack", "api-key-theft", "supply-chain", "open-source", "secrets-exfiltration", "devsecops", "cloud-credentials"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-21T13:23:56+00:00"
feed_source: "thehackernews"
original_url: "https://thehackernews.com/2026/12/attackers-run-malicious-code-in-gemini.html"
pipeline_version: "2.1.0"
content_hash: "9a4036a313117022"
---

## Overview

In late December 2026, an attacker exploiting a well-known but underpatched GitHub Actions pattern ran malicious code inside the CI/CD pipelines of at least 11 open-source repositories — without merging a single line of code. The campaign specifically targeted Google's **Gemini CLI**, the AI command-line tool, alongside Genesis, tRPC, Supabase, Excalidraw, Material UI, Chakra UI, nodejs.org, and Strapi's documentation repo. A second, refined wave followed within days, escalating the payload sophistication.

The attack is significant for the AI security community because Gemini CLI's pipeline secrets — specifically its `GEMINI_API_KEY` — were directly exposed, and the exfiltrated data was encrypted and uploaded to publicly accessible GitHub Actions artifacts before anyone could intervene.

## Technical Analysis

The threat actor operated a single GitHub account (`massimotest2028`) and opened 20 pull requests across 11 repositories over a 24-hour window, closing most within a minute. Each PR appeared as a routine maintenance fix but subtly modified a build or install command.

**GitHub Actions Fork Exploitation:** The core technique abused a two-workflow pattern at Gemini CLI:
1. A first workflow ran on the pull request *without* secrets (safe by design).
2. A second chained workflow, `Testing: E2E (Chained)`, checked out the fork's code and re-executed it *with* `GEMINI_API_KEY` in scope — a critical misconfiguration.

The script confirmed the key's presence, recorded its 39-character length in the job log, and uploaded it encrypted (RSA key held only by the attacker) as an 812-byte public artifact.

**Genesis Attack via Pip Install:** At Genesis, the attacker replaced the Python build backend with a custom malicious one. During `pip install`, the payload ran, collecting environment variable names, token lengths, private repository file listings, recent commits, and configuration data — uploading an 11.7 MB encrypted artifact.

**Escalating Cloud Credential Harvesting:** OX Security's payload analysis found later versions of the script attempted to read temporary AWS credentials directly from build platform process memory and cloud metadata endpoints (IMDS), representing a significant escalation beyond simple environment variable scraping.

**Supabase's Approval Gap:** Five pull requests arrived at Supabase within one hour, each iterating on the payload. Crucially, Supabase's approval workflow only ran *after* the preview build had already executed — meaning the malicious code ran before any human review occurred.

## Framework Mapping

- **AML.T0010 (AI Supply Chain Compromise):** Attacker injected malicious build logic into Gemini CLI's supply chain without code merge.
- **AML.T0083 (Credentials from AI Agent Configuration):** API keys and tokens extracted from CI environment variables.
- **AML.T0086 (Exfiltration via AI Agent Tool Invocation):** CI pipeline tooling weaponised as the exfiltration vector.
- **LLM05 (Supply Chain Vulnerabilities):** Compromise of the build toolchain feeding an AI CLI product.
- **LLM06 (Sensitive Information Disclosure):** API keys and cloud credentials leaked outside trust boundaries.

## Impact Assessment

The Gemini CLI `GEMINI_API_KEY` is confirmed exposed and should be treated as compromised. While no confirmed malicious use of stolen secrets has been reported, the encrypted nature of exfiltrated artifacts means external verification is impossible. Cloud credential harvesting attempts raise the spectre of lateral movement into build infrastructure. Eleven projects across the Node.js, React, and AI tooling ecosystems were affected.

## Mitigation & Recommendations

1. **Rotate all secrets** referenced in affected CI jobs immediately, including `GEMINI_API_KEY` and any AWS or cloud credentials used in preview environments.
2. **Restrict `pull_request_target` and chained workflow triggers** so secrets are never accessible in jobs that execute fork-submitted code.
3. **Require approval before any build runs** on external pull requests — not after.
4. **Audit artifacts** stored in GitHub Actions for unintended secret capture.
5. **Apply StepSecurity's Harden-Runner** or equivalent tooling to detect and block unexpected outbound network calls during CI jobs.
6. **Monitor IMDS endpoints** and process memory access patterns in build environments for anomalous reads.

## References

- [The Hacker News — Original Report](https://thehackernews.com/2026/12/attackers-run-malicious-code-in-gemini.html)
- SafeDep and StepSecurity public GitHub reconstructions (referenced in article)
- OX Security payload analysis (referenced in article)
