---
title: "Dolos Attack Hides Prompt Injection Inside Images via Steganography"
date: 2026-12-09T19:15:33+00:00
draft: false
slug: "dolos-attack-hides-prompt-injection-inside-images-via-steganography"

# ── Content metadata ──
summary: "The 'Dolos' attack technique embeds malicious instructions inside images using steganography to execute prompt injection against AI agents in a highly obfuscated manner. This represents an evolution of traditional prompt injection by hiding adversarial payloads within visual data, making detection significantly harder for both automated filters and human reviewers. The threat is particularly acute for multimodal AI agents that process image inputs as part of agentic workflows."
source: "Dark Reading"
source_url: "https://www.darkreading.com/cyberattacks-data-breaches/dolos-ai-attack-malicious-instructions-images"
source_title: "'Dolos' AI Attack Hides Malicious Instructions Inside Images"
source_date: 2026-12-09T16:58:35+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1610986603166-f78428624e76?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHw2fHxjb2RlJTIwdGVybWluYWwlMjB0ZXh0JTIwaW5qZWN0aW9uJTIwYWJzdHJhY3R8ZW58MHwwfHx8MTc5Njg0MzczMnww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 8.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0051 - LLM Prompt Injection", "AML.T0068 - LLM Prompt Obfuscation", "AML.T0043 - Craft Adversarial Data", "AML.T0080 - AI Agent Context Poisoning", "AML.T0065 - LLM Prompt Crafting"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM01 - Prompt Injection", "LLM02 - Insecure Output Handling", "LLM08 - Excessive Agency"]

# ── TL;DR ──
tldr_what: "Dolos hides malicious prompt injection payloads inside images using steganography to hijack AI agents."
tldr_who_at_risk: "Organisations deploying multimodal AI agents that ingest or process image data are most directly exposed to covert instruction injection."
tldr_actions: ["Audit all multimodal AI pipelines for untrusted image input handling and enforce strict input validation", "Deploy steganographic detection tooling on image content processed by AI agents", "Apply least-privilege constraints on AI agent tool use to limit blast radius of injected instructions"]

# ── Taxonomies ──
categories: ["Prompt Injection", "Adversarial ML", "Agentic AI", "LLM Security"]
tags: ["dolos", "steganography", "prompt-injection", "multimodal-ai", "image-attack", "ai-agents", "obfuscation", "adversarial-inputs"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal", "researcher"]

# ── Pipeline metadata ──
fetched_at: "2026-12-09T19:15:33+00:00"
feed_source: "darkreading"
original_url: "https://www.darkreading.com/cyberattacks-data-breaches/dolos-ai-attack-malicious-instructions-images"
pipeline_version: "2.1.0"
content_hash: "cecb5d613d2ac39e"
---

## Overview

A newly disclosed attack technique named 'Dolos' leverages steganography to conceal malicious instructions inside image files, enabling a covert and highly obfuscated form of prompt injection targeting AI agents. Reported by Dark Reading, the technique represents a significant evolution in adversarial prompt manipulation, moving beyond plaintext or visually obvious embedded instructions to hidden payloads invisible to casual inspection.

As multimodal AI systems — capable of processing both text and images — become central to agentic workflows, the attack surface for prompt injection expands substantially into the visual domain.

## Technical Analysis

Dolos exploits the ability of vision-language models (VLMs) and multimodal LLMs to interpret content embedded within images. By using steganographic techniques, attackers encode adversarial instructions into image pixel data in a manner imperceptible to human observers but interpretable by AI systems trained to extract meaning from visual inputs.

This approach bypasses common prompt injection defences that focus on textual input sanitisation or keyword filtering, as the malicious payload exists in a non-textual, visually benign carrier. When an AI agent processes the image, it may extract and act on the hidden instructions, potentially overriding its original task, leaking data, or invoking unintended tools.

The obfuscation dimension is key: traditional content moderation pipelines and prompt firewalls are not designed to scan for steganographically hidden instructions within images, making Dolos particularly difficult to detect at scale.

## Framework Mapping

- **AML.T0051 (LLM Prompt Injection):** The core attack vector — adversarial instructions injected via image content to manipulate model behaviour.
- **AML.T0068 (LLM Prompt Obfuscation):** Steganography is used to conceal the injection payload, directly evading detection mechanisms.
- **AML.T0043 (Craft Adversarial Data):** The image is specifically crafted to carry hidden instructions exploitable by the target model.
- **AML.T0080 (AI Agent Context Poisoning):** The injected instructions corrupt the agent's operational context, redirecting its behaviour.
- **LLM01 (Prompt Injection)** and **LLM08 (Excessive Agency):** Hidden instructions may cause agents with broad tool access to take unintended, potentially harmful actions.

## Impact Assessment

Organisations using multimodal LLM agents — particularly those processing user-uploaded images, web-scraped content, or documents with embedded visuals — face meaningful exposure. The steganographic obfuscation significantly raises the bar for detection, increasing the likelihood that such attacks could succeed undetected in production environments. Autonomous agents with access to external APIs, file systems, or communication tools are especially at risk of being weaponised.

## Mitigation & Recommendations

1. **Input sanitisation for images:** Strip or re-encode images processed by AI agents to disrupt potential steganographic payloads before model ingestion.
2. **Steganographic detection:** Integrate steganalysis tools into AI data pipelines to flag anomalous image content prior to processing.
3. **Least-privilege agent design:** Restrict AI agent tool permissions to minimise the impact of any successfully injected instruction.
4. **Output monitoring:** Implement behavioural monitoring on agent outputs and tool invocations to detect anomalous actions indicative of injection.
5. **Prompt injection red-teaming:** Extend existing red-team exercises to include multimodal and steganographic injection scenarios.

## References

- [Dark Reading — 'Dolos' AI Attack Hides Malicious Instructions Inside Images](https://www.darkreading.com/cyberattacks-data-breaches/dolos-ai-attack-malicious-instructions-images)
