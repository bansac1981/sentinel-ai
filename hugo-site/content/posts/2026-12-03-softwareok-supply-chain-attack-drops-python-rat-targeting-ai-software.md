---
title: "SoftwareOK Supply Chain Attack Drops Python RAT Targeting AI Software"
date: 2026-12-03T05:23:58+00:00
draft: false
slug: "softwareok-supply-chain-attack-drops-python-rat-targeting-ai-software"

# ── Content metadata ──
summary: "Microsoft Threat Intelligence uncovered a software supply chain compromise affecting SoftwareOK utilities Q-Dir and DesktopOK, where tampered installers silently deployed a Python-based RAT called DeviceSync alongside a native backdoor. Notably, attackers used the RAT to actively search for AI and machine-learning software on compromised devices, suggesting deliberate targeting of AI-related assets. The attack persists through Windows sign-in mechanisms, making simple uninstallation insufficient for remediation."
source: "Microsoft Security Blog"
source_url: "https://www.microsoft.com/en-us/security/blog/2026/12/02/unpacking-the-softwareok-attack-chain-a-python-rat-and-native-backdoor"
source_title: "Unpacking the SoftwareOK attack chain: A Python RAT and native backdoor"
source_date: 2026-12-03T02:34:26+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1747999060057-89b7a533f347?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxNXx8YXNzZW1ibHklMjBsaW5lJTIwZmFjdG9yeSUyMGluZHVzdHJpYWx8ZW58MHwwfHx8MTc5NjI3NTQzNnww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0040 - AI Model Inference API Access", "AML.T0063 - Discover AI Model Outputs", "AML.T0084 - Discover AI Agent Configuration"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "Tampered SoftwareOK installers silently deploy Python RAT that hunts for AI and ML software."
tldr_who_at_risk: "Windows users and organisations running Q-Dir or DesktopOK who accepted routine updates from the official SoftwareOK channel are directly exposed."
tldr_actions: ["Remove Q-Dir and DesktopOK packages from all deployment paths and software distribution systems immediately", "Isolate any device where DeviceSync or the native backdoor was detected and audit for persistence mechanisms in startup entries", "Scan compromised environments for AI/ML software enumeration activity that may indicate attacker reconnaissance of AI assets"]

# ── Taxonomies ──
categories: ["Supply Chain", "Agentic AI", "Industry News"]
tags: ["supply-chain-attack", "python-rat", "softwareok", "devicesync", "native-backdoor", "ai-targeting", "windows-malware", "c2-communication", "microsoft-threat-intelligence", "installer-tampering"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-03T05:23:58+00:00"
feed_source: "microsoft_security"
original_url: "https://www.microsoft.com/en-us/security/blog/2026/12/02/unpacking-the-softwareok-attack-chain-a-python-rat-and-native-backdoor"
pipeline_version: "2.1.0"
content_hash: "a4a771991651cb7a"
---

## Overview

Microsoft Threat Intelligence disclosed on December 2, 2026 that threat actors compromised the official download and update channels of SoftwareOK — the developer behind popular Windows utilities Q-Dir and DesktopOK. Users who performed routine, trusted updates were silently infected with **DeviceSync**, a Python-based remote access trojan (RAT), and in some cases an additional native backdoor. A distinctive and concerning element of the attack is the RAT's active reconnaissance for AI and machine-learning software installed on victim devices, suggesting intentional targeting of AI-adjacent environments.

## Technical Analysis

The attack chain begins with tampered installers or updaters hosted on SoftwareOK's legitimate distribution channel. When executed, the modified packages launch the genuine application as a decoy while silently installing DeviceSync in the background.

**DeviceSync (Python RAT):**
- Establishes persistent command-and-control (C2) communication
- Conducts system discovery
- Specifically searches for AI and machine-learning software on the host
- Persists via Windows sign-in startup mechanisms, surviving application removal

**Native Backdoor (secondary payload):**
- Maintains independent C2 connections separate from the Python RAT
- Supports plugin execution, extending attacker capability beyond the initial agent
- Requires separate investigation and remediation from the Python component

The persistence technique is particularly insidious: simply uninstalling or replacing the SoftwareOK utilities does not evict the backdoor, as it relaunches on every Windows sign-in. If the tampered package remains in a software distribution system, it can also reinstall the threat automatically.

## Framework Mapping

- **AML.T0010 – AI Supply Chain Compromise**: The core attack vector involves tampered third-party software distributed through an official vendor channel, directly matching this ATLAS technique.
- **AML.T0063 – Discover AI Model Outputs / AML.T0084 – Discover AI Agent Configuration**: The RAT's deliberate search for AI and ML software constitutes active reconnaissance of AI assets on victim systems.
- **LLM05 – Supply Chain Vulnerabilities**: Compromise of a trusted software distribution channel mirrors OWASP's supply chain risk category for AI-adjacent tooling.
- **LLM06 – Sensitive Information Disclosure**: Persistent C2 access and AI software enumeration creates clear risk of sensitive model data or configuration exfiltration.

## Impact Assessment

Organisations using Q-Dir or DesktopOK as part of standard Windows tooling are directly at risk. The attack is particularly relevant to teams running AI or ML workloads, as the RAT specifically enumerates such software — potentially as a precursor to data theft, model extraction, or lateral movement into AI infrastructure. The dual-payload architecture (Python RAT plus native backdoor with plugin support) indicates a sophisticated, persistent threat actor with post-compromise objectives beyond simple access.

## Mitigation & Recommendations

1. **Immediately remove** Q-Dir and DesktopOK from all deployment paths and software distribution pipelines.
2. **Isolate** any device where DeviceSync or the native backdoor has been confirmed.
3. **Remove persistence mechanisms**: audit Windows startup entries and scheduled tasks for RAT components.
4. **Investigate the native backdoor separately** — it operates independently of the Python RAT and may persist even after DeviceSync removal.
5. **Audit AI/ML environments** for signs of enumeration or unauthorised access that may have originated from compromised endpoints.
6. **Verify software integrity** for all third-party utilities in your distribution systems before redeployment.

## References

- [Microsoft Security Blog – Unpacking the SoftwareOK attack chain](https://www.microsoft.com/en-us/security/blog/2026/12/02/unpacking-the-softwareok-attack-chain-a-python-rat-and-native-backdoor)
