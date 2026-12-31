---
title: "AI Models Crack Crypto: US Gov Flags DSA and ECC at Risk"
date: 2026-12-31T13:27:55+00:00
draft: false
slug: "ai-models-crack-crypto-us-gov-flags-dsa-and-ecc-at-risk"

# ── Content metadata ──
summary: "OpenAI and Anthropic researchers using unreleased AI models independently discovered mathematical weaknesses in several public-key cryptographic systems, prompting a joint US government advisory from NSA, CISA, NIST, ONCD, and ODNI. The agencies have identified DSA, deprecated Diffie-Hellman groups, and pairing-based elliptic curve cryptography as immediately vulnerable, with P-256 and Ed25519 also requiring accelerated migration. This represents a significant AI-driven threat to foundational internet security infrastructure, including VPNs, TLS, and major blockchain platforms."
source: "SecurityWeek"
source_url: "https://www.securityweek.com/us-government-names-crypto-algorithms-at-risk-from-ai-discoveries"
source_title: "US Government Names Crypto Algorithms at Risk From AI Discoveries"
source_date: 2026-12-31T08:33:19+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1782338938693-b30d0a45e51b?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwyOXx8UmVzZWFyY2glMjBjeWJlcnNlY3VyaXR5JTIwdGVjaG5vbG9neXxlbnwwfDB8fHwxNzk4NzIzNjczfDA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── Content Type ──
content_type: "threat_report"

# ── AI Security Classification ──
relevance_score: 7.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0040 - AI Model Inference API Access", "AML.T0044 - Full AI Model Access", "AML.T0063 - Discover AI Model Outputs"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "AI models from OpenAI and Anthropic found weaknesses in DSA, Diffie-Hellman, and pairing-based cryptography."
tldr_who_at_risk: "Any organisation using DSA, deprecated Diffie-Hellman groups, P-256, Ed25519, or pairing-based cryptography in VPNs, TLS, or blockchain systems."
tldr_actions: ["Immediately inventory all cryptographic assets and identify use of DSA, deprecated DH groups, and pairing-based elliptic curves", "Prioritise migration to post-quantum cryptographic (PQC) standards per NIST guidance, starting with highest-risk systems", "Monitor NSA/CISA/NIST joint advisories for further technical disclosures as AI research findings are gradually released"]

# ── Taxonomies ──
categories: ["Research", "Industry News", "Regulatory"]
tags: ["post-quantum-cryptography", "cryptographic-vulnerabilities", "ai-discovered-weaknesses", "dsa", "diffie-hellman", "elliptic-curve", "nsa", "cisa", "nist", "openai", "anthropic", "pqc-migration", "ethereum", "zcash", "ipsec-vpn"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["researcher"]

# ── Pipeline metadata ──
fetched_at: "2026-12-31T13:27:55+00:00"
feed_source: "securityweek"
original_url: "https://www.securityweek.com/us-government-names-crypto-algorithms-at-risk-from-ai-discoveries"
pipeline_version: "2.1.0"
content_hash: "1828d9d92d15a0b7"
---

## Overview

The US government has issued a joint advisory identifying several public-key cryptographic algorithms at heightened risk following AI-driven mathematical discoveries made by researchers at OpenAI and Anthropic. The advisory — co-signed by NSA, CISA, NIST, the Office of the National Cyber Director (ONCD), and the Office of the Director of National Intelligence (ODNI) — calls for accelerated migration to post-quantum cryptography (PQC) and treats the findings as a matter of significant national security urgency.

The original warning was issued on December 2, 2026, following private disclosures from both AI companies. On December 5, OpenAI and Anthropic confirmed that researchers working with unrestricted access to unreleased AI models had independently and separately identified weaknesses in the mathematical foundations of certain cryptographic systems. Both companies have restricted access to their research and are withholding details on methodology.

## Technical Analysis

The government has categorised the at-risk algorithms into two tiers of urgency:

**Immediate mitigation required:**
- Digital Signature Algorithm (DSA)
- Deprecated Diffie-Hellman groups
- Elliptic curve pairing-based cryptography

**Accelerated migration required:**
- Prime-field elliptic curves other than P-384 and P-521 — specifically P-256 and Ed25519

Senior administration officials noted that attacks against the first tier would require comparatively few computational resources, while exploiting weaknesses in P-256 and Ed25519 would be significantly more resource-intensive. The practical implication is that well-resourced adversaries — including nation-states — may already be close to operationalising attacks against DSA and deprecated DH groups.

Cryptographer Matthew Green of Johns Hopkins University highlighted that pairing-based cryptography underpins several major blockchain projects including Ethereum and Zcash. DSA and legacy DH implementations remain embedded in IPsec VPNs, some TLS stacks, and older enterprise devices.

## Framework Mapping

While this advisory does not describe a traditional AI attack technique, it represents a novel application of AI capability (AML.T0044 — Full AI Model Access; AML.T0063 — Discover AI Model Outputs) to derive cryptanalytic insights previously considered computationally intractable. The sensitivity of the AI-derived findings also touches on OWASP LLM06 (Sensitive Information Disclosure), given that the research outputs remain tightly restricted.

## Impact Assessment

The breadth of affected systems is substantial. DSA and deprecated Diffie-Hellman groups appear in legacy VPN infrastructure, TLS handshakes, and older authentication systems across government and enterprise environments. Pairing-based cryptography is foundational to Ethereum, Zcash, and other blockchain networks with significant financial infrastructure attached. P-256 is among the most widely deployed elliptic curves on the internet, used in browser TLS, mobile authentication, and cloud APIs.

If the AI-identified weaknesses are weaponised before organisations complete PQC migration, the consequences could include compromise of encrypted communications, forged digital signatures, and attacks on financial blockchain infrastructure.

## Mitigation & Recommendations

1. **Cryptographic inventory**: Immediately audit all systems for use of DSA, deprecated DH groups (e.g., DH-1024), and pairing-based curves (BN254, BLS12-381).
2. **Prioritised PQC migration**: Follow NIST PQC standards (ML-KEM, ML-DSA, SLH-DSA) and begin replacing highest-risk algorithms first.
3. **Replace P-256/Ed25519 on a defined timeline**: While less urgent, these should be scheduled for migration to P-384, P-521, or PQC equivalents.
4. **Monitor disclosure updates**: Watch for further technical details from OpenAI, Anthropic, and government agencies as research findings are gradually released.
5. **Engage blockchain and VPN vendors**: Pressure vendors of Ethereum-based systems, IPsec VPN products, and TLS libraries to issue PQC transition roadmaps.

## References

- [SecurityWeek — US Government Names Crypto Algorithms at Risk From AI Discoveries](https://www.securityweek.com/us-government-names-crypto-algorithms-at-risk-from-ai-discoveries)
