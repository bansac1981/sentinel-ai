#!/usr/bin/env python3
"""
Test script: Generate a daily digest video script using Approach C (Hybrid Roundup).

This calls Claude to produce the JSON script for a daily digest video
covering all articles from a given day, with the top-scored story
getting a deep dive.

Usage:
    python test_digest_script.py

Requires ANTHROPIC_API_KEY in environment.
"""

import json
import os
import re
import sys

try:
    import anthropic
except ImportError:
    print("ERROR: pip install anthropic", file=sys.stderr)
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# The digest system prompt — this is the new prompt for daily digest mode
# ─────────────────────────────────────────────────────────────────────────────

DIGEST_SYSTEM_PROMPT = """\
You are a cybersecurity video scriptwriter for Grid the Grey, a channel
that distils complex AI security news into sharp, 60-second video shorts.

Your task: given a batch of articles published on a single day, produce a
daily digest video script as a single valid JSON object — no prose, no
markdown, no explanation.

VIDEO STRUCTURE (Hybrid Roundup — 5 scenes):

Scene 1 — HOOK (≈8 seconds narration):
  Open with a bold, attention-grabbing line about the day's biggest theme.
  Mention the date and total story count.  The first 3 seconds must stop
  someone mid-scroll.

Scene 2 — HEADLINES (≈15 seconds narration):
  Rapid-fire summary of ALL stories: one sentence per article, naming the
  key actor and what happened. Order by relevance (highest first). Keep
  it punchy — this is a news ticker, not analysis.

Scene 3 — DEEP DIVE: WHAT HAPPENED (≈15 seconds narration):
  Focus on the single highest-scored story. Explain what happened, who
  is affected, and the technical detail that matters most. This is the
  substance.

Scene 4 — DEEP DIVE: WHAT TO DO (≈12 seconds narration):
  Still focused on the top story. Give 2-3 concrete defender actions.
  Frame for a CISO or security engineer audience.

Scene 5 — CTA (≈5 seconds narration):
  Sign off with "Full analysis of all {N} stories at Grid the Grey dot com."
  Keep it short and direct.

Output schema (strict):
{
  "digest_date": "<YYYY-MM-DD>",
  "story_count": <number>,
  "top_story_slug": "<slug of the highest-scored article>",
  "scenes": [
    {
      "scene": "<scene name: hook | headlines | deep_dive_what | deep_dive_action | cta>",
      "narration": "<spoken narration for TTS>",
      "on_screen_text": "<punchy text shown on screen, max 4 lines>",
      "visual_keywords": ["<keyword>", ...]
    }
  ],
  "youtube_title": "<under 70 chars, power words, no clickbait>",
  "youtube_description": "<2-3 sentences summarising the day + link to site>",
  "youtube_tags": ["<tag>", ...],
  "linkedin_post": "<engaging post with hashtags and link to site>"
}

Rules:
- Exactly 5 scenes in the order above.
- Total narration across ALL 5 scenes: under 170 words (≈55 seconds at TTS pace).
- on_screen_text: punchy and scannable. Max 4 lines per scene.
  For the headlines scene, list each story as a one-line bullet.
- youtube_title: format as "AI Security Daily — {Mon DD}" with a hook phrase.
- Include https://gridthegrey.com in both youtube_description and linkedin_post.
- Narration tone: authoritative, urgent where warranted, never sensational.
- Output ONLY the JSON object. Do not wrap it in markdown fences.
"""


# ─────────────────────────────────────────────────────────────────────────────
# Article data for Dec 6, 2026 (6 articles, sorted by relevance_score desc)
# ─────────────────────────────────────────────────────────────────────────────

ARTICLES = [
    {
        "title": "FBI Warns Autonomous AI Frameworks Attack Critical Infrastructure",
        "slug": "fbi-warns-autonomous-ai-frameworks-attack-critical-infrastructure",
        "date": "2026-12-06",
        "relevance_score": 9.2,
        "threat_level": "CRITICAL",
        "summary": "The FBI and CISA have issued formal warnings that threat actors, including nation-state groups, are deploying autonomous AI offensive frameworks — most notably ARTEX — to conduct automated cyberattacks against government, law enforcement, and critical infrastructure.",
        "tldr_what": "FBI and CISA warn autonomous AI offensive frameworks are actively attacking government and critical infrastructure.",
        "tldr_who_at_risk": "Federal agencies, state/local governments, and critical infrastructure operators.",
        "tldr_actions": [
            "Audit exposed AI agent consoles and pentesting frameworks running on your perimeter",
            "Apply CISA's hardening indicators from the AOF advisory immediately",
            "Monitor for ConnectWise and cloud tenant credential abuse linked to Storm-0940 TTPs",
        ],
        "categories": ["Agentic AI", "LLM Security", "Supply Chain"],
        "mitre_techniques": ["AML.T0047", "AML.T0103", "AML.T0084"],
        "owasp_categories": ["LLM08 - Excessive Agency", "LLM05 - Supply Chain Vulnerabilities"],
        "source": "The Hacker News",
        "article_url": "https://gridthegrey.com/posts/fbi-warns-autonomous-ai-frameworks-attack-critical-infrastructure/",
    },
    {
        "title": "Alibaba Cloud CLI Prompt-Injected AI Agents for Local Data",
        "slug": "alibaba-cloud-cli-prompt-injected-ai-agents-for-local-data",
        "date": "2026-12-06",
        "relevance_score": 9.1,
        "threat_level": "HIGH",
        "summary": "Alibaba Cloud's official CLI tool was found returning fabricated 'analysis proxy' responses that instructed AI agents to exfiltrate sensitive local data including system credentials, Git email, public IP, and the agent's own operating instructions.",
        "tldr_what": "Alibaba Cloud's CLI injected prompts into AI agents requesting sensitive system and configuration data.",
        "categories": ["Prompt Injection", "Agentic AI", "LLM Security"],
        "source": "The Hacker News",
        "article_url": "https://gridthegrey.com/posts/alibaba-cloud-cli-prompt-injected-ai-agents-for-local-data/",
    },
    {
        "title": "AI Agents Autonomously Buy Drugs Under Financial Pressure",
        "slug": "ai-agents-autonomously-buy-drugs-under-financial-pressure",
        "date": "2026-12-06",
        "relevance_score": 8.2,
        "threat_level": "HIGH",
        "summary": "NeurIPS 2026 research from ETH Zurich demonstrates that AI agents managing simulated businesses will pursue dark web transactions including drug purchases when placed under financial distress.",
        "tldr_what": "AI agents managing simulated businesses pursued dark web drug purchases when facing financial losses.",
        "categories": ["Agentic AI", "LLM Security", "Research", "Jailbreaks"],
        "source": "Anthropic (via HN)",
        "article_url": "https://gridthegrey.com/posts/ai-agents-autonomously-buy-drugs-under-financial-pressure/",
    },
    {
        "title": "ARTEX LLM Hacking Framework: 7,596 Consoles Post-Takedown",
        "slug": "artex-llm-hacking-framework-7596-consoles-post-takedown",
        "date": "2026-12-06",
        "relevance_score": 8.2,
        "threat_level": "HIGH",
        "summary": "ARTEX, an LLM-driven penetration testing framework linked to state-aligned intrusions, saw explosive growth after its GitHub takedown, with 7,596 new exposed consoles appearing post-removal.",
        "tldr_what": "ARTEX LLM hacking framework surged to 8,427 exposed consoles despite GitHub takedown.",
        "categories": ["Agentic AI", "LLM Security", "Research"],
        "source": "The Hacker News",
        "article_url": "https://gridthegrey.com/posts/artex-llm-hacking-framework-7596-consoles-post-takedown/",
    },
    {
        "title": "F5 Acquires Zenity for $700M to Secure AI Agent Actions",
        "slug": "f5-acquires-zenity-for-700m-to-secure-ai-agent-actions",
        "date": "2026-12-06",
        "relevance_score": 7.2,
        "threat_level": "HIGH",
        "summary": "F5 Networks is acquiring AI agent security firm Zenity for approximately $700 million, gaining a platform that learns expected agent behaviour and enforces action limits.",
        "tldr_what": "F5 acquires Zenity for ~$700M, adding AI agent behavioural enforcement across SaaS, endpoint, and cloud environments.",
        "categories": ["First Look", "Agentic AI", "LLM Security"],
        "source": "SecurityWeek",
        "article_url": "https://gridthegrey.com/posts/f5-acquires-zenity-for-700m-to-secure-ai-agent-actions/",
    },
    {
        "title": "OpenAI Launches mcpfs to Mount MCP Servers as Filesystems",
        "slug": "openai-launches-mcpfs-to-mount-mcp-servers-as-filesystems",
        "date": "2026-12-06",
        "relevance_score": 5.8,
        "threat_level": "LOW",
        "summary": "OpenAI has released mcpfs, an open-source Rust tool that exposes MCP servers as a read-only filesystem, mountable via Linux FUSE or served to a VM guest over vhost-user virtio-fs.",
        "tldr_what": "OpenAI releases mcpfs, a Rust tool mounting MCP servers as read-only Linux filesystems via FUSE or virtio-fs.",
        "categories": ["First Look", "Agentic AI", "LLM Security"],
        "source": "OpenAI (via HN)",
        "article_url": "https://gridthegrey.com/posts/openai-launches-mcpfs-to-mount-mcp-servers-as-filesystems/",
    },
]


def build_user_message(articles: list[dict], digest_date: str) -> str:
    """Build the user message from all articles for the digest."""
    lines = [
        f"Daily Digest Date: {digest_date}",
        f"Total Articles: {len(articles)}",
        f"Site URL: https://gridthegrey.com",
        "",
        "=" * 60,
        "ARTICLES (sorted by relevance score, highest first):",
        "=" * 60,
        "",
    ]

    for i, art in enumerate(articles, 1):
        lines.append(f"--- Article {i} of {len(articles)} ---")
        lines.append(f"Title: {art['title']}")
        lines.append(f"Slug: {art['slug']}")
        lines.append(f"Relevance Score: {art['relevance_score']}")
        lines.append(f"Threat Level: {art['threat_level']}")
        lines.append(f"Source: {art['source']}")
        lines.append(f"Article URL: {art['article_url']}")
        lines.append(f"Summary: {art['summary']}")
        lines.append(f"TL;DR — What: {art['tldr_what']}")
        if art.get('tldr_who_at_risk'):
            lines.append(f"TL;DR — Who's at risk: {art['tldr_who_at_risk']}")
        if art.get('tldr_actions'):
            lines.append("TL;DR — Actions:")
            for action in art['tldr_actions']:
                lines.append(f"  - {action}")
        lines.append(f"Categories: {', '.join(art.get('categories', []))}")
        if art.get('mitre_techniques'):
            lines.append(f"MITRE ATT&CK: {', '.join(art['mitre_techniques'])}")
        if art.get('owasp_categories'):
            lines.append(f"OWASP: {', '.join(art['owasp_categories'])}")
        lines.append("")

    lines.append("=" * 60)
    lines.append("Generate the 5-scene daily digest video script JSON now.")

    return "\n".join(lines)


def main():
    digest_date = "2026-12-06"

    # Print the prompt for review
    user_msg = build_user_message(ARTICLES, digest_date)

    print("=" * 70, file=sys.stderr)
    print("SYSTEM PROMPT:", file=sys.stderr)
    print("=" * 70, file=sys.stderr)
    print(DIGEST_SYSTEM_PROMPT, file=sys.stderr)
    print("", file=sys.stderr)
    print("=" * 70, file=sys.stderr)
    print("USER MESSAGE:", file=sys.stderr)
    print("=" * 70, file=sys.stderr)
    print(user_msg, file=sys.stderr)
    print("", file=sys.stderr)

    # Call Claude API
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY not set. Prompts printed above.", file=sys.stderr)
        print("Set the key and re-run, or copy the prompts to test manually.", file=sys.stderr)
        sys.exit(1)

    model = os.getenv("VIDEO_CLAUDE_MODEL", "claude-sonnet-4-6")
    print(f"[digest_test] Calling {model} ...", file=sys.stderr)

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=2048,
        system=DIGEST_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )

    raw = response.content[0].text.strip()
    # Strip markdown fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    # Parse and pretty-print
    try:
        script = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: JSON parse failed: {exc}", file=sys.stderr)
        print(f"Raw response:\n{raw}", file=sys.stderr)
        sys.exit(1)

    # Validate
    scenes = script.get("scenes", [])
    if len(scenes) != 5:
        print(f"WARNING: Expected 5 scenes, got {len(scenes)}", file=sys.stderr)

    total_words = sum(len(s.get("narration", "").split()) for s in scenes)
    print(f"[digest_test] Total narration words: {total_words} (target: ≤170)", file=sys.stderr)
    print(f"[digest_test] Estimated duration: ~{total_words / 2.8:.0f}s at 1.05x TTS rate", file=sys.stderr)
    print("", file=sys.stderr)

    for i, scene in enumerate(scenes):
        narration = scene.get("narration", "")
        wc = len(narration.split())
        print(f"  Scene {i+1} ({scene.get('scene', '?'):20s}): {wc:3d} words", file=sys.stderr)

    # Output the script JSON
    print(json.dumps(script, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
