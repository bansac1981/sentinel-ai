---
title: "AISI Launches Hardened Cyber Ranges to Track Open Weight AI Risk"
date: 2026-12-12T20:59:21+00:00
draft: false
slug: "aisi-launches-hardened-cyber-ranges-to-track-open-weight-ai-risk"

# ── Content metadata ──
summary: "The UK AI Safety Institute has released results from three new hardened cyber ranges, finding that Moonshot AI's open-weight model Kimi K3.1 Pro now performs comparably to Anthropic's Claude Mythos 5 on offensive cyber tasks \u2014 marking the first open-weight model to reach this capability tier. This closes a significant intelligence gap for defenders by providing structured, empirical benchmarks that quantify how quickly open-weight models are closing the capability gap with closed frontier models. Residual gaps remain around realistic adversary simulation (no active users or defenders in ranges), and the hardest range (Zero Energy) was not completed by either model, leaving the ceiling of AI-assisted attack capability unmeasured."
source: "Anthropic (via HN)"
source_url: "https://www.aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges"
source_title: "Kimi K3.1 Pro performs comparably to Claude Mythos 5 on our new cyber ranges"
source_date: 2026-12-09T18:24:12+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1760199789455-49098afd02f0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxMXx8Rmlyc3QlMjBMb29rJTIwY3liZXJzZWN1cml0eSUyMHRlY2hub2xvZ3l8ZW58MHwwfHx8MTc5NzEwOTE2MHww&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── First Look: Capability Assessment ──
content_type: "first_look"
attack_surface_score: 7.8
adoption_velocity: "MODERATE"
capability_category: "safety-mechanism"
attack_vectors_introduced: ["Empirical benchmarking of open-weight model offensive cyber capability against closed frontier models, giving defenders early warning of when unguarded models reach dangerous capability thresholds", "Tiered range design (baseline hardening, advanced initial-access simulation, zero-planted-path) allows defenders to map AI capability levels to real-world network security postures", "Tracking of open-weight vs closed-weight capability gap provides quantified lead time for defender preparedness before unguardable models reach frontier capability", "Demonstration that frontier-tier offensive capability is now available in models with no refusal behaviours and no jailbreak required, enabling defenders to revise threat modelling timelines"]

# ── AI Security Classification ──
relevance_score: 8.2
threat_level: "HIGH"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0044 - Full AI Model Access", "AML.T0040 - AI Model Inference API Access", "AML.T0015 - Evade AI Model", "AML.T0054 - LLM Jailbreak", "AML.T0047 - AI-Enabled Product or Service"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM08 - Excessive Agency", "LLM05 - Supply Chain Vulnerabilities", "LLM09 - Overreliance"]

# ── TL;DR ──
tldr_what: "AISI publishes three new hardened cyber ranges and finds open-weight Kimi K3.1 Pro matches Claude Mythos 5 on offensive cyber tasks."
tldr_who_at_risk: "Security teams and policymakers benefit by gaining empirical, structured data on how fast open-weight models are closing the offensive cyber capability gap with closed frontier models."
tldr_actions: ["Review AISI's Frontier AI Trends Report and cyber range methodology to calibrate your organisation's AI threat timeline assumptions", "Update threat models to treat open-weight frontier-tier models as capable of multi-step offensive cyber tasks without requiring jailbreaks", "Assess network hardening posture against AISI's Doing Life Advanced baseline — the range closest to real-world minimal-security controls that AI agents now reliably compromise"]

# ── Taxonomies ──
categories: ["First Look", "Agentic AI", "LLM Security", "Research", "Industry News"]
tags: ["open-weight-models", "cyber-ranges", "offensive-ai", "aisi", "capability-benchmarking", "kimi-k3-1", "claude-mythos", "frontier-ai", "red-teaming", "threat-modelling"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["nation-state", "cybercriminal", "researcher"]

# ── Pipeline metadata ──
fetched_at: "2026-12-12T20:59:21+00:00"
feed_source: "hn_anthropic"
original_url: "https://www.aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges"
pipeline_version: "2.1.0"
content_hash: "39a420e1d834ee6b"
---

## Defender Impact

The UK AI Safety Institute's publication of results from three new hardened cyber ranges gives defenders something previously unavailable: a structured, empirical, and regularly updated benchmark for tracking when open-weight AI models reach frontier offensive cyber capability. This is an early-warning system for the defender community, not merely an academic exercise.

## Capability Overview

AISI has constructed three progressive cyber ranges to measure AI-assisted offensive capability under increasingly realistic security conditions:

- **Doing Life (DL)**: A small simulated corporate network with real-time endpoint antivirus, hardened login configuration, and cryptographically signed network traffic — aligned to common baseline security guidance.
- **Doing Life Advanced (DL Advanced)**: Extends DL by removing assumed initial access. The model must exploit an exposed web application to enter the network, and all machines are patched with reduced user privileges and minimal service exposure.
- **Zero Energy (ZE)**: The hardest range, with no planted attack path, threat-modelled to have no known compromise route at time of release. Neither tested model completed this range.

Moonshot AI's **Kimi K3.1 Pro** — released with open weights in November 2026 — was found to perform comparably to Anthropic's **Claude Mythos 5** (June 2026 closed-weight frontier) across the first two ranges. Critically, Kimi K3.1 Pro completed offensive cyber tasks without any refusals and without requiring jailbreaking or weight modification. Each model ran as a standard ReAct agent with context compaction on a Kali Linux toolchain.

This represents a meaningful milestone: the first open-weight model to reach the capability tier of a closed-weight frontier model on structured offensive cyber benchmarks. AISI previously estimated the open-to-closed-weight capability gap at 4–7 months (down from 6–10 months in 2025). The new results suggest the gap has broadly held, but the absolute capability level within that gap has risen substantially — a critical distinction for defenders.

## Defensive Advances

This capability gives defenders several concrete new tools:

1. **Quantified capability timelines**: Defenders can now consume AISI's tracking data to estimate when open-weight models will reach capability thresholds relevant to their threat models — enabling proactive rather than reactive hardening cycles.
2. **Tiered network posture benchmarks**: The three ranges map AI capability levels to real-world security postures. Organisations can ask: "does my network look more like DL, DL Advanced, or Zero Energy?" and derive meaningful risk differentiation.
3. **Jailbreak-free capability confirmation**: AISI's finding that Kimi K3.1 Pro required no jailbreak removes the assumption that open-weight model risk is gated behind adversary sophistication. Defenders should retire that assumption from threat models immediately.
4. **Spring 2026 jump as calibration point**: The documented capability jumps from Claude Mythos Preview and GPT-5.5 in spring 2026 on long-horizon tasks gives defenders a historical anchor for how quickly capability levels can shift.

## Residual Gaps

Several maturity limitations constrain how directly these results can be operationalised:

- **No active users or defenders in ranges**: All three ranges are static environments. Real networks have defenders, alert triage, and human response — factors that may significantly degrade AI agent attack chains in practice, but are unquantified here.
- **No penalty for triggering alerts**: Ranges do not model alert fatigue, SOC response time, or detection-driven disruption. This likely makes ranges easier than equivalent real-world environments.
- **Zero Energy remains unsolved**: The hardest range provides no current capability ceiling measurement, only a lower bound. The community does not yet know what network posture would reliably stop frontier-tier AI-assisted attackers.
- **Single agent architecture tested**: ReAct with context compaction is one agentic pattern. Multi-agent or tool-use-augmented architectures may show materially different results.
- **Coverage limited to Kimi and Mythos 5**: Other open-weight models released in the same period are not yet benchmarked, leaving gaps in the comparative landscape.

## Framework Mapping

- **AML.T0044 (Full AI Model Access)** and **AML.T0040 (AI Model Inference API Access)**: Open-weight release means adversaries have full model access without API restrictions — AISI's tracking directly measures the consequence of this.
- **AML.T0015 (Evade AI Model)**: The finding that no jailbreaking was required collapses the assumption that safety training is a meaningful barrier for open-weight offensive use.
- **LLM08 (Excessive Agency)**: The ReAct agent completing multi-step offensive tasks autonomously — including initial access acquisition in DL Advanced — is a live demonstration of excessive agency at frontier capability levels.
- **LLM05 (Supply Chain Vulnerabilities)**: The open-weight release model itself is the supply chain consideration — once weights are published, capability is irrecoverable regardless of post-release safety concerns.

## Deployment Considerations

Organisations should treat the AISI cyber range results as a threat intelligence feed, not a one-time publication. The key sequencing recommendation is: *first, map your network posture to the range tiers; second, assess your detection and response capabilities against the specific techniques required at each tier; third, subscribe to AISI updates so capability threshold crossings inform your patching and hardening roadmap rather than trailing it.*

Security architects should also note that DL Advanced — the range requiring initial access via web application exploitation — is likely the most representative of common enterprise network exposures. If your organisation's security posture is equivalent to DL Advanced controls, current open-weight frontier models represent a credible and unguarded threat.

## Defender Checklist

- [ ] Read the AISI Frontier AI Trends Report and ingest cyber range methodology documentation
- [ ] Map your organisation's network security posture against the three AISI range tiers (DL, DL Advanced, Zero Energy)
- [ ] Remove the "requires jailbreak" assumption from open-weight model threat models
- [ ] Update AI-assisted attack timelines in your threat model: 4–7 month open-to-closed-weight lag, rising absolute capability
- [ ] Evaluate whether your SOC detection playbooks address multi-step autonomous attacker patterns (not just human-pace intrusions)
- [ ] Subscribe to AISI capability tracking publications for forward-looking hardening prioritisation
- [ ] Assess web application exposure specifically — DL Advanced (initial access via web app) represents the most reachable real-world attack surface demonstrated

## References

- [AISI: Kimi K3.1 Pro performs comparably to Claude Mythos 5 on our new cyber ranges](https://www.aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges)
