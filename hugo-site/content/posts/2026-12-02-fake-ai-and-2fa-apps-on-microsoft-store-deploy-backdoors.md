---
title: "Fake AI and 2FA Apps on Microsoft Store Deploy Backdoors"
date: 2026-12-02T00:09:06+00:00
draft: false
slug: "fake-ai-and-2fa-apps-on-microsoft-store-deploy-backdoors"

# ── Content metadata ──
summary: "Palo Alto Networks Unit 42 discovered four trojanized applications on the Microsoft Store \u2014 including a fake AI image upscaler and 2FA authenticators \u2014 that evaded sandboxing, used Telegram for C2 communication, and deployed persistent trojans before being removed by Microsoft. The apps leveraged malvertising and SEO poisoning to reach victims, used Microsoft-signed or trusted-party installers to appear legitimate, and employed anti-analysis techniques including an oversized Electron ASAR bundle and AV detection evasion. The campaign highlights the growing risk of malicious apps abusing AI and security tool branding to deceive users on official storefronts."
source: "BleepingComputer"
source_url: "https://www.bleepingcomputer.com/news/security/fake-2fa-and-ai-apps-on-microsoft-store-hide-backdoors"
source_title: "Fake 2FA and AI apps on Microsoft Store hide backdoors"
source_date: 2026-12-01T20:35:25+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1617780421515-08fae9caa171?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxNHx8TWljcm9zb2Z0JTIwbmFycm93JTIwYWxsZXklMjB1cmJhbiUyMHNoYWRvd3xlbnwwfDB8fHwxNzk2MTcwMTQ0fDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0010 - AI Supply Chain Compromise", "AML.T0047 - AI-Enabled Product or Service", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM05 - Supply Chain Vulnerabilities", "LLM07 - Insecure Plugin Design"]

# ── TL;DR ──
tldr_what: "Four trojanized Microsoft Store apps disguised as AI and 2FA tools deployed persistent backdoors."
tldr_who_at_risk: "Windows users who searched for authenticator or AI upscaler tools and downloaded apps from the Microsoft Store between September and November 2026."
tldr_actions: ["Audit installed Microsoft Store apps for the four identified malicious packages and remove them immediately", "Block outbound Telegram connections at the network perimeter to disrupt C2 communication", "Apply strict allowlisting for apps using the runFullTrust capability that bypass AppContainer sandboxing"]

# ── Taxonomies ──
categories: ["Supply Chain", "Industry News", "Agentic AI"]
tags: ["microsoft-store", "trojanized-apps", "fake-ai-app", "backdoor", "malvertising", "seo-poisoning", "telegram-c2", "electron-app", "2fa-spoofing", "unit-42", "supply-chain", "windows"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["cybercriminal"]

# ── Pipeline metadata ──
fetched_at: "2026-12-02T00:09:06+00:00"
feed_source: "bleepingcomputer"
original_url: "https://www.bleepingcomputer.com/news/security/fake-2fa-and-ai-apps-on-microsoft-store-hide-backdoors"
pipeline_version: "2.1.0"
content_hash: "50d8bb86acd60ecb"
---

## Overview

Between September and November 2026, four trojanized Windows applications were available for download on the official Microsoft Store, masquerading as two-factor authentication tools and an AI image upscaler. Discovered by Palo Alto Networks Unit 42, the apps accumulated hundreds of downloads before researchers coordinated with Microsoft to remove them. The campaign demonstrates how threat actors are increasingly abusing AI and security tool branding to lend legitimacy to malware distributed via trusted storefronts.

## Technical Analysis

The campaign operated in two waves. The first wave introduced **2FA Code Engine**, a Win32-based authenticator. After its removal, three MSIX-packaged Electron-based apps followed: **Ascalora** (AI image upscaler), **Velora Auth**, and **Vespera Auth** (both 2FA authenticators). The second-wave apps were particularly sophisticated:

- **Sandbox evasion**: They exploited the `runFullTrust` capability to operate outside the Windows AppContainer sandbox.
- **Concealment**: Malicious code was embedded inside the Electron app's `resources\app.asar` archive, inflated to 182MB to hinder automated analysis.
- **C2 via Telegram**: Apps fingerprinted the host system and used Telegram with XOR-encoded markers to discover command-and-control servers. Generating a legitimate 2FA code could trigger a C2 check-in.
- **AV evasion**: The malware halted activity when third-party antivirus was detected. On systems running Microsoft Defender, it requested administrator privileges via UAC and attempted to exclude the `C:` drive from scanning via PowerShell.

Distribution relied on malvertising and SEO poisoning, with malicious Microsoft Store URLs ranking highly in search results for queries like 'authenticator'.

## Framework Mapping

- **AML.T0010 (AI Supply Chain Compromise)**: Attackers abused an AI product category (image upscaler) to distribute malware through an official storefront.
- **AML.T0047 (AI-Enabled Product or Service)**: The fake AI upscaler app used AI branding as a trust vector.
- **LLM05 (Supply Chain Vulnerabilities)**: Malicious apps distributed via a trusted platform (Microsoft Store) using signed or trusted-party installers represent a supply chain integrity failure.
- **LLM07 (Insecure Plugin Design)**: The use of `runFullTrust` to escape sandboxing mirrors insecure plugin design risks where excessive permissions enable escalated damage.

## Impact Assessment

Users who downloaded any of the four apps between September and November 2026 are at risk of persistent backdoor compromise. The use of legitimate-looking Microsoft-signed installers and functional 2FA/AI features in second-wave apps makes detection difficult for non-technical users. The Telegram-based C2 mechanism is resilient and difficult to block without broad policy enforcement.

## Mitigation & Recommendations

1. **Remove affected apps**: Search for and uninstall 2FA Code Engine, Ascalora, Velora Auth, and Vespera Auth immediately.
2. **Network controls**: Block or alert on unusual outbound Telegram API traffic, which may indicate C2 communication.
3. **Restrict runFullTrust**: Audit and restrict applications declaring `runFullTrust` capability to only verified enterprise-approved packages.
4. **Enable tamper protection**: Ensure Microsoft Defender tamper protection is enabled to prevent C: drive exclusions via PowerShell.
5. **User education**: Warn users to verify publisher identity before installing security or AI tools, even from official storefronts.

## References

- [BleepingComputer — Fake 2FA and AI apps on Microsoft Store hide backdoors](https://www.bleepingcomputer.com/news/security/fake-2fa-and-ai-apps-on-microsoft-store-hide-backdoors)
