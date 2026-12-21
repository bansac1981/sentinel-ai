---
title: "OpenAI Proposes Perplexity as a Shared AI Speed Limit Metric"
date: 2026-12-21T18:06:17+00:00
draft: false
slug: "openai-proposes-perplexity-as-a-shared-ai-speed-limit-metric"

# ── Content metadata ──
summary: "OpenAI chief scientist Jakub Pachocki has proposed using 'perplexity' \u2014 a measure of how well a model predicts text \u2014 as a shared industry benchmark to pace frontier AI development, with both OpenAI and Anthropic releasing internal pre-training loss data to support the initiative. For defenders and safety practitioners, this represents a rare move toward collective, measurable governance of AI capability progression \u2014 a gap that has long existed in AI safety frameworks. However, early analysis from evaluation group METR reveals significant blind spots: perplexity scores failed to distinguish between GPT-4o and o1 despite vastly different reasoning capabilities, raising questions about its reliability as a governance signal."
source: "TechCrunch AI"
source_url: "https://techcrunch.com/2026/12/21/openai-thinks-perplexity-could-help-put-a-speed-limit-on-ai-researchers-see-some-blind-spots"
source_title: "OpenAI thinks \u2018perplexity\u2019 could help put a speed limit on AI. Researchers see some blind spots"
source_date: 2026-12-21T14:34:10+00:00
author: "Grid the Grey Editorial"
thumbnail: "https://images.unsplash.com/photo-1782511781672-fc1fe3fab3a0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5Mzc1ODZ8MHwxfHNlYXJjaHwxOHx8T3BlbmFpJTIwY29udmVyc2F0aW9uJTIwc3BlZWNoJTIwYnViYmxlcyUyMGFic3RyYWN0fGVufDB8MHx8fDE3OTc4NzYzNzZ8MA&ixlib=rb-4.1.0&q=80&w=1080"
# To override: find a photo on unsplash.com or pexels.com, copy image URL, paste above

# ── First Look: Capability Assessment ──
content_type: "first_look"
attack_surface_score: 5.5
adoption_velocity: "GRADUAL"
capability_category: "safety-mechanism"
attack_vectors_introduced: ["Shared perplexity-based capability thresholds give defenders a concrete, measurable signal to track frontier model advancement against agreed industry limits", "Unprecedented disclosure of internal pre-training loss curves by OpenAI and Anthropic creates a richer empirical baseline for capability monitoring and red-teaming prioritisation", "Collective governance framework proposal enables coordinated safety commitments between competing labs, reducing unilateral race dynamics that outpace defensive tooling"]

# ── AI Security Classification ──
relevance_score: 6.2
threat_level: "LOW"

# ── MITRE ATLAS Techniques ──
mitre_techniques: ["AML.T0040 - AI Model Inference API Access", "AML.T0063 - Discover AI Model Outputs", "AML.T0044 - Full AI Model Access"]

# ── OWASP LLM Top 10 ──
owasp_categories: ["LLM09 - Overreliance", "LLM06 - Sensitive Information Disclosure"]

# ── TL;DR ──
tldr_what: "OpenAI proposes perplexity as a shared metric to pace frontier AI capability growth across labs."
tldr_who_at_risk: "AI safety practitioners and enterprise security teams benefit from a proposed measurable ceiling on frontier model capabilities, though the metric's reliability gaps limit immediate operationalisation."
tldr_actions: ["Monitor METR's ongoing evaluation of perplexity as a capability proxy and assess its fit for internal model risk tiering", "Review the OpenAI and Anthropic pre-training loss disclosures to establish baseline capability benchmarks for your threat modelling", "Engage with AI governance working groups (e.g., METR, UK AISI) to contribute to or track any formalisation of perplexity-based thresholds"]

# ── Taxonomies ──
categories: ["First Look", "LLM Security", "Regulatory", "Research"]
tags: ["perplexity", "pre-training-loss", "ai-governance", "capability-measurement", "openai", "anthropic", "frontier-ai", "ai-safety", "collective-defense", "metr", "jakub-pachocki"]
frameworks: ["mitre-atlas", "owasp-llm"]
threat_actors: ["researcher", "nation-state"]

# ── Pipeline metadata ──
fetched_at: "2026-12-21T18:06:17+00:00"
feed_source: "techcrunch_ai"
original_url: "https://techcrunch.com/2026/12/21/openai-thinks-perplexity-could-help-put-a-speed-limit-on-ai-researchers-see-some-blind-spots"
pipeline_version: "2.1.0"
content_hash: "308768ac03909c6b"
---

## Defender Impact
OpenAI's proposal to use perplexity as a shared industry speed limit on AI development is the most concrete collective governance signal to emerge from a frontier lab in years. For defenders, it offers a potential mechanism to track when AI capabilities cross thresholds that require new defensive tooling — but significant measurement gaps must be resolved before it can be operationalised.

## Capability Overview
In November 2026, OpenAI chief scientist Jakub Pachocki proposed using *perplexity* — specifically pre-training loss, a logarithmic measure of how surprised a model is by text it hasn't seen — as a shared benchmark to coordinate the pace of frontier AI development. The idea is that AI companies could agree on perplexity-based capability thresholds, effectively creating an industry-wide speed limit enforceable through mutual disclosure.

To support the proposal, OpenAI released years of internal pre-training loss measurements — an unprecedented transparency move. CEO Sam Altman described it as "the most important thing OpenAI has published in a while." Anthropic followed within two weeks, publishing its own figures. Together, these disclosures provide the most detailed public view yet of how rapidly capability is advancing inside two of the world's leading AI laboratories.

Perplexity works as follows: during pre-training, a model learns to predict the next token in a sequence. Perplexity aggregates how often the model is surprised across a large corpus — lower scores indicate a more capable predictor. Historically, as pre-training loss has fallen at OpenAI, model quality across coding, mathematics, and reasoning has improved commensurately.

However, evaluation group METR has already identified a critical anomaly: the base models underlying GPT-4o and o1 — models with dramatically different reasoning capabilities — returned identical perplexity scores after pre-training. This suggests that perplexity captures something about raw language modelling competence but may be blind to post-training alignment techniques, chain-of-thought reinforcement, and reasoning scaffolding that drive the most consequential capability jumps.

## Defensive Advances
- **Empirical capability baselines**: The joint OpenAI/Anthropic disclosures give defenders and evaluators a concrete data series to benchmark model generations against. This is the first time such longitudinal internal data has been publicly shared at this level of detail.
- **Collective governance precedent**: The proposal establishes a framework for binding multi-lab commitments on capability pace — a structural gap in AI safety that has previously existed only as aspirational policy language.
- **Red-team prioritisation signal**: If formalised, perplexity thresholds could serve as trigger points for mandatory third-party evaluations, giving security teams advance notice to develop defensive tooling before models cross capability boundaries.
- **Transparency norm**: The mutual disclosure dynamic between OpenAI and Anthropic sets a precedent that could be extended to other labs, creating richer data for the defender and research community.

## Residual Gaps
The METR finding that o1 and GPT-4o share identical base perplexity scores despite radically different reasoning capabilities is the central maturity problem. Perplexity is a pre-training metric — it cannot currently capture capability gains introduced through reinforcement learning from human feedback (RLHF), chain-of-thought fine-tuning, or instruction tuning. These post-training techniques are precisely where the most safety-relevant capability jumps have occurred in recent model generations.

Additional maturity questions include:
- **Threshold negotiation**: OpenAI and Anthropic's disclosures illustrate how difficult it will be to agree on where to draw the line, given different training methodologies and commercial incentives.
- **Gaming risk**: A standardised perplexity threshold creates a Goodhart's Law problem — optimising for the metric rather than the underlying capability it is meant to proxy.
- **Coverage gaps**: Modalities beyond text (vision, code execution, tool use) are not captured by text perplexity scores, leaving significant capability surfaces unmeasured.
- **Adoption breadth**: The framework only has value if labs beyond OpenAI and Anthropic — including closed international labs — participate. Without broader adoption, the speed limit applies only to signatories.

## Framework Mapping
- **AML.T0063 (Discover AI Model Outputs)** and **AML.T0044 (Full AI Model Access)**: Shared perplexity disclosures improve defenders' ability to characterise model capability without requiring direct model access.
- **AML.T0040 (AI Model Inference API Access)**: Capability thresholds anchored to measurable metrics could inform API access tier policies and monitoring triggers.
- **LLM09 (Overreliance)**: The proposal's blind spots — particularly the inability to distinguish post-training capability jumps — are a direct overreliance risk if organisations treat perplexity scores as sufficient safety signals.

## Deployment Considerations
Organisations should not wait for a formal industry agreement to derive value from these disclosures. The pre-training loss data already published by OpenAI and Anthropic can be used now to build internal capability risk models. Security teams evaluating when to escalate AI governance controls (e.g., mandatory red-teaming, enhanced output monitoring) can use these baselines to anchor threshold decisions.

For organisations with AI governance programmes, the proposal is worth tracking through METR, the UK AI Safety Institute, and NIST AI RMF working groups. Any formal adoption of perplexity-based thresholds would likely require integration into vendor risk assessments and AI procurement criteria.

Complementary controls — particularly post-training capability evaluations using task-specific benchmarks — should be maintained alongside any perplexity-based monitoring, given the documented gaps in what the metric captures.

## Defender Checklist
- [ ] Review OpenAI and Anthropic's published pre-training loss disclosures and incorporate into internal AI capability risk baselines
- [ ] Subscribe to METR's ongoing analysis of perplexity as a governance metric
- [ ] Assess whether current AI vendor risk assessments include capability trajectory monitoring, not just static model evaluations
- [ ] Identify internal capability threshold triggers that would prompt mandatory red-teaming or escalated monitoring
- [ ] Engage AI governance forums to track formalisation of any industry-wide perplexity-based commitments
- [ ] Maintain post-training capability benchmarks (coding, reasoning, tool use) as complementary signals where perplexity is blind

## References
- [OpenAI thinks 'perplexity' could help put a speed limit on AI — TechCrunch](https://techcrunch.com/2026/12/21/openai-thinks-perplexity-could-help-put-a-speed-limit-on-ai-researchers-see-some-blind-spots)
