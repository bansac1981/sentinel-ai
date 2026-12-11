# Shorts Video Pipeline — Design Document

**Project:** Grid the Grey — AI-Automated Short-Form Video Content
**Date:** 2026-12-09
**Status:** Draft — Awaiting Approval

---

## 1. Intent & Why

Grid the Grey publishes 4–6 AI security threat articles daily via a fully automated pipeline (`pipeline.py` → Hugo → GitHub Pages). The site has strong SEO and a daily newsletter, but no video presence.

Short-form video is the dominant discovery format on YouTube and LinkedIn. The goal is to repurpose existing article content into branded Shorts videos to:

1. **Drive traffic** from YouTube/LinkedIn back to gridthegrey.com articles
2. **Build audience** on a new YouTube channel and LinkedIn presence
3. **Support future monetization** (YouTube Partner Program, sponsorships)
4. **Reinforce brand identity** — Grid the Grey as an AI security intelligence source

The user will hand-pick articles daily and retain full approval authority before any video is published.

---

## 2. Goals, Non-Goals, Anti-Goals

### Goals
- Automated video generation from selected articles with minimal manual effort
- On-brand visual identity matching gridthegrey.com (dark theme, red accents)
- Consistent quality across all videos
- Low marginal cost per video (target: < $0.05/video)
- Output suitable for YouTube Shorts (vertical 1080×1920) and LinkedIn
- Review workflow that gives the user full control before publishing

### Non-Goals
- Automated publishing (user uploads manually)
- AI avatar / talking head presenter
- Long-form video content
- TikTok / Instagram automation (can reuse the same MP4 files manually)
- Real-time / live video

### Anti-Goals (what would make this a failure)
- Generic-looking videos that don't feel like Grid the Grey
- Pipeline that's expensive to run or fragile to maintain
- Videos that require significant manual editing before they're usable
- Over-engineered system that takes weeks to build and is hard to modify

---

## 3. Platform Requirements & Duration

| Platform | Format | Duration | Aspect Ratio | Resolution |
|----------|--------|----------|--------------|------------|
| YouTube Shorts | Vertical | **45–60 sec** | 9:16 | 1080×1920 |
| LinkedIn | Vertical or Square | **60–90 sec** | 9:16 or 1:1 | 1080×1920 or 1080×1080 |
| Instagram Reels | Vertical | 30–60 sec | 9:16 | 1080×1920 |

**Primary target: 45–60 seconds, vertical 1080×1920.**

This is long enough to deliver one threat insight with context, short enough for high completion rates (the primary algorithm signal for YouTube Shorts distribution).

LinkedIn version can optionally be a slightly longer cut (up to 90 sec) with the same visuals.

---

## 4. Approaches Considered

### A. MoviePy Assembly (Rejected)
Text overlays composed directly in MoviePy on stock video. Fast to build (~3–5 days) but limited animation quality. Text rendering is basic (no CSS, no brand fonts, no smooth transitions). Output looks functional but generic — not suitable for building a recognizable brand identity.

### B. HTML/CSS Template Rendering → Static Cards + FFmpeg (Selected) ✅
Jinja2 HTML templates styled with brand CSS, rendered as static high-res PNG scene cards via Playwright, stitched into video with ffmpeg using zoompan, crossfades, and burned-in captions. Audio-driven timing ensures voiceover and visuals stay synchronized.

**Why this approach:**
- Leverages existing pattern (Jinja2 SVG templates in `scripts/svg_templates/`)
- Brand-perfect output — uses actual CSS with site fonts, colors, animations
- Fast rendering (4–6 PNGs per video, not 1,350 frames)
- Deterministic (no wall-clock timing issues on CI runners)
- Pure Python + ffmpeg + Playwright — no new language/runtime dependencies
- Templates are HTML/CSS — easy to iterate on visual design

### C. Remotion / React-based (Rejected for MVP)
Professional motion graphics quality but adds Node.js to an all-Python stack. Significantly more build time (~12–18 days) and maintenance burden. Can be revisited if the channel grows and demands broadcast-quality animation.

---

## 5. Architecture

### 5.1 Pipeline Flow

```
┌─────────────────────────────────────────────────────────┐
│                   USER TRIGGERS                          │
│   GitHub Action (manual dispatch) with article slug(s)   │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 1: LOAD ARTICLE                                    │
│  Read Hugo markdown file, parse frontmatter              │
│  Extract: title, summary, tldr_*, threat_level,          │
│           mitre_techniques, owasp_categories,            │
│           categories, source_url                         │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 2: GENERATE SCRIPT                                 │
│  Claude Sonnet: frontmatter → 4-scene narration script   │
│  Sonnet chosen over Haiku for script quality — the        │
│  narration hook, pacing, and YouTube titles are the       │
│  highest-leverage text in the pipeline.                   │
│  Output: JSON with per-scene narration text,             │
│          on-screen text, visual keywords                  │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 3: GENERATE AUDIO (per scene)                      │
│  Google Cloud TTS: narration text → MP3 per scene        │
│  ffprobe: measure exact duration of each MP3             │
│  Audio is the clock — all visual timing derives from it  │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 4: RENDER SCENE CARDS                              │
│  Jinja2: populate HTML templates with script data        │
│  Playwright: render each HTML → 1080×1920 PNG            │
│  4–6 cards per video (one per scene)                     │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 5: FETCH BACKGROUND FOOTAGE (optional)             │
│  Pexels Video API: search by visual keywords from script │
│  Download short stock clips for b-roll overlay           │
│  (Cards can also stand alone without b-roll)             │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 6: ASSEMBLE VIDEO                                  │
│  ffmpeg:                                                 │
│    - Scene PNGs with zoompan (subtle Ken Burns motion)   │
│    - Crossfade transitions between scenes                │
│    - Each scene duration = its audio segment duration     │
│    - Concat per-scene audio into single track            │
│    - Burn in sentence-level captions (.srt)              │
│    - Mix optional background ambient audio (low volume)  │
│    - Output: 1080×1920 MP4 (H.264 + AAC)                │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 7: OUTPUT FOR REVIEW                               │
│  MP4 saved as GitHub Action artifact                     │
│  Also generates: YouTube title, description, tags        │
│  And: LinkedIn post text with article link               │
│  User downloads, reviews, uploads to platforms manually  │
└─────────────────────────────────────────────────────────┘
```

### 5.2 Video Structure (4-Scene Template)

Each video follows a consistent 4-scene structure mapped to existing frontmatter:

| Scene | Duration | Template | Content Source | On-Screen |
|-------|----------|----------|---------------|-----------|
| **Hook** | ~8–12 sec | `hook_card.html` | `tldr_what` + `threat_level` | Bold stat/question, threat level badge, category tag |
| **Detail** | ~15–20 sec | `detail_card.html` | `summary` + `mitre_techniques` | Key facts, MITRE ATT&CK technique badges, source attribution |
| **Action** | ~12–15 sec | `action_card.html` | `tldr_actions` + `owasp_categories` | Mitigation steps, OWASP LLM badges, defender-focused framing |
| **CTA** | ~5–8 sec | `cta_card.html` | Static branding | "Read full analysis → gridthegrey.com", channel branding, subscribe prompt |

**Total: ~45–55 seconds** (driven by actual audio duration)

### 5.3 Visual Design

Brand identity from gridthegrey.com:

```css
/* Core palette */
--bg-dark:       #0a0a0f;    /* Primary background */
--accent-red:    #ff3b3b;    /* Threat highlights, CTAs */
--text-primary:  #ffffff;    /* Headlines */
--text-secondary:#a0a0b0;    /* Body text */
--surface:       #12121a;    /* Card surfaces */
--border:        #1a1a2e;    /* Subtle borders */

/* Threat level colors */
--critical:      #ff3b3b;    /* Red */
--high:          #ff8c00;    /* Orange */
--medium:        #ffd700;    /* Yellow */
--low:           #4ade80;    /* Green */
```

**Scene card design elements:**
- Full-bleed dark background (`#0a0a0f`)
- Threat level indicator bar (top edge, colour-coded)
- "GRID THE GREY" watermark (subtle, bottom corner)
- Bold sans-serif headlines (white)
- Red accent lines and dividers
- Framework badges (MITRE ATLAS, OWASP LLM) as styled chips
- Category tags as coloured pills
- Subtle grid/mesh pattern overlay (matching site aesthetic)

### 5.4 HTML Template Structure

```
scripts/video_templates/
├── base.html              # Shared layout: 1080×1920, brand CSS, grid overlay
├── hook_card.html         # Scene 1: threat hook
├── detail_card.html       # Scene 2: technical detail
├── action_card.html       # Scene 3: defender actions
├── cta_card.html          # Scene 4: call to action
├── brand.css              # Shared brand styles (derived from sentinel.css)
└── fonts/                 # Brand fonts (self-hosted for Playwright)
```

Each template extends `base.html` and receives a Jinja2 context dict:

```python
{
    "scene": "hook",
    "title": "Critical RCE in Flowise AI",
    "threat_level": "CRITICAL",
    "category": "LLM Security",
    "narration_text": "A critical remote code execution...",
    "on_screen_text": "CVE-2025-59528 — Flowise AI",
    "mitre_techniques": ["AML.T0051 - Exploit ML Supply Chain"],
    "owasp_categories": ["LLM06 - Excessive Agency"],
    "source": "The Hacker News",
    "article_url": "https://gridthegrey.com/posts/..."
}
```

### 5.5 Script Generation Prompt

Claude Sonnet receives the article frontmatter and generates a structured JSON script. Sonnet is used instead of Haiku because the script is the highest-leverage content in the pipeline — the hook must stop someone mid-scroll in 3 seconds, the narration must sound natural when spoken by TTS, and the YouTube title must earn clicks. The cost difference is negligible (~$0.008/video more than Haiku).

```json
{
    "scenes": [
        {
            "scene": "hook",
            "narration": "A critical vulnerability in Flowise AI lets attackers execute arbitrary code on any server running the platform.",
            "on_screen_text": "CRITICAL RCE\nFlowise AI — CVE-2025-59528",
            "visual_keywords": ["server", "code", "vulnerability"]
        },
        {
            "scene": "detail",
            "narration": "The flaw exists in the API endpoint that processes custom nodes...",
            "on_screen_text": "Unauthenticated API endpoint\nCustom node execution\nNo input validation",
            "visual_keywords": ["api", "network", "data"]
        },
        {
            "scene": "action",
            "narration": "If you're running Flowise, update to version 2.1.2 immediately...",
            "on_screen_text": "1. Update to v2.1.2+\n2. Restrict API access\n3. Audit custom nodes",
            "visual_keywords": ["security", "update", "shield"]
        },
        {
            "scene": "cta",
            "narration": "Full analysis and MITRE mapping at Grid the Grey dot com.",
            "on_screen_text": "Read full analysis\ngridthegrey.com",
            "visual_keywords": []
        }
    ],
    "youtube_title": "Critical RCE in Flowise AI — What Defenders Need to Know",
    "youtube_description": "CVE-2025-59528: A critical remote code execution vulnerability in Flowise AI. MITRE ATT&CK: AML.T0051. Full analysis: https://gridthegrey.com/posts/...",
    "youtube_tags": ["ai security", "flowise", "cve", "rce", "llm security"],
    "linkedin_post": "🚨 Critical RCE found in Flowise AI (CVE-2025-59528)...\n\nFull analysis → https://gridthegrey.com/posts/..."
}
```

### 5.6 Audio Pipeline

**TTS Engine:** Google Cloud Text-to-Speech (Neural2 voices)

```python
# Per-scene audio generation
for scene in script["scenes"]:
    # 1. Generate audio
    audio_bytes = google_tts.synthesize(
        text=scene["narration"],
        voice="en-US-Neural2-D",   # Male, authoritative
        speaking_rate=1.05,         # Slightly faster for Shorts pacing
        audio_encoding="MP3"
    )
    save(f"scene_{scene['scene']}.mp3", audio_bytes)

    # 2. Measure exact duration
    duration = ffprobe_duration(f"scene_{scene['scene']}.mp3")
    scene["audio_duration_sec"] = duration
```

**Audio is the master clock.** Scene card display duration = its audio segment duration. No hardcoded timings.

**Caption generation:** Sentence-level `.srt` file generated from the narration text, with timestamps derived from scene boundaries:

```srt
1
00:00:00,000 --> 00:00:08,500
A critical vulnerability in Flowise AI
lets attackers execute arbitrary code.

2
00:00:08,500 --> 00:00:25,200
The flaw exists in the API endpoint
that processes custom nodes...
```

### 5.7 FFmpeg Assembly

```bash
ffmpeg \
  # Scene 1: hook card with zoompan for 8.5 seconds (from audio duration)
  -loop 1 -i hook_card.png -t 8.5 \
    -vf "zoompan=z='min(zoom+0.0005,1.15)':d=255:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30" \
  # Scene 2: detail card for 16.7 seconds
  -loop 1 -i detail_card.png -t 16.7 \
    -vf "zoompan=z='min(zoom+0.0005,1.15)':d=501:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30" \
  # ... scenes 3 and 4 similarly ...
  # Crossfade transitions (0.5 sec each)
  -filter_complex "xfade=transition=fadeblack:duration=0.5:offset=8.0, ..." \
  # Audio: concatenated scene audio
  -i concat_audio.mp3 \
  # Captions
  -vf "subtitles=captions.srt:force_style='FontSize=22,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=2,Alignment=2'" \
  # Background music (optional, low volume)
  -i ambient.mp3 -filter_complex "amix=inputs=2:weights=1 0.08" \
  # Output
  -c:v libx264 -preset medium -crf 23 -c:a aac -b:a 128k \
  -movflags +faststart \
  output.mp4
```

*(Actual ffmpeg command will be constructed programmatically in Python with exact durations from audio measurement.)*

### 5.8 GitHub Action Workflow

New file: `.github/workflows/video-shorts.yml`

```yaml
name: Generate Video Short
on:
  workflow_dispatch:
    inputs:
      slugs:
        description: 'Article slug(s), comma-separated'
        required: true
        type: string
      voice:
        description: 'TTS voice'
        required: false
        default: 'en-US-Neural2-D'
        type: string
      duration_target:
        description: 'Target duration (seconds)'
        required: false
        default: '50'
        type: string
```

**Runner requirements:**
- `ubuntu-latest` (GitHub-hosted)
- Playwright (Chromium) — installed via pip
- ffmpeg — pre-installed on GitHub runners
- Python 3.11+ with: `google-cloud-texttospeech`, `playwright`, `jinja2`, `anthropic`
- Claude model: Sonnet (via Bedrock or Anthropic API — same model used for scoring in `pipeline.py`)

**Output:**
- MP4 video files uploaded as workflow artifacts
- Metadata JSON (YouTube title, description, tags, LinkedIn post text)
- Artifacts retained for 30 days (configurable)

---

## 6. File Structure

New files to create:

```
sentinel-ai/
├── video_pipeline.py              # Main orchestrator script
├── scripts/
│   └── video_templates/
│       ├── base.html              # Shared 1080×1920 layout
│       ├── hook_card.html         # Scene 1 template
│       ├── detail_card.html       # Scene 2 template
│       ├── action_card.html       # Scene 3 template
│       ├── cta_card.html          # Scene 4 template
│       ├── brand.css              # Video-specific brand styles
│       └── fonts/                 # Self-hosted brand fonts
├── .github/
│   └── workflows/
│       └── video-shorts.yml       # GitHub Action workflow
└── videos/
    └── .gitkeep                   # Output directory (gitignored)
```

**Existing files leveraged (not modified):**
- `hugo-site/content/posts/*.md` — article source content
- `hugo-site/hugo.toml` — brand config (colors, site name)
- `scripts/svg_templates/` — reference pattern for Jinja2 rendering

---

## 7. Cost Per Video

### Variable Costs (per video)

| Component | Service | Calculation | Cost |
|-----------|---------|-------------|------|
| Script generation | Claude Sonnet API | ~1,500 input tokens × $3/1M + ~500 output tokens × $15/1M | **$0.012** |
| Voice narration | Google Cloud TTS | ~3,000 chars (Neural2 voice, free tier: 1M chars/month) | **$0.000** |
| Stock footage | Pexels Video API | 4–8 API calls (free: 20K/month) | **$0.000** |
| Compute | GitHub Actions | ~3 min on ubuntu-latest (free: 2,000 min/month) | **$0.000** |
| Video encoding | ffmpeg on runner | Included in compute above | **$0.000** |
| **Total per video** | | | **~$0.012** |

### Free Tier Headroom

| Service | Free Tier | Usage at 30 videos/month | Utilization |
|---------|-----------|--------------------------|-------------|
| Google Cloud TTS (Neural2) | 1,000,000 chars/month | ~90,000 chars | **9.0%** |
| Pexels API | 20,000 requests/month | ~240 requests | **1.2%** |
| GitHub Actions | 2,000 minutes/month | ~90 minutes | **4.5%** |
| Claude Sonnet API | Pay-per-token (no free tier) | ~60,000 tokens | — |

### Monthly Cost at Scale

| Volume | Claude Sonnet API | TTS | Pexels | GitHub Actions | **Total** |
|--------|-------------------|-----|--------|----------------|-----------|
| 10 videos/month | $0.12 | $0.00 | $0.00 | $0.00 | **$0.12** |
| 30 videos/month | $0.36 | $0.00 | $0.00 | $0.00 | **$0.36** |
| 60 videos/month | $0.72 | $0.00 | $0.00 | $0.00 | **$0.72** |
| 150 videos/month | $1.80 | $0.00 | $0.00 | $0.00 | **$1.80** |

> **Note:** These costs assume free tiers are not exhausted. At 150 videos/month, all services remain well within free tier limits. The Claude API cost assumes Sonnet-tier pricing (~$3/1M input, ~$15/1M output tokens). Sonnet is used for script generation because the narration quality directly determines video engagement — the cost premium over Haiku is ~$0.008/video. Actual costs may vary slightly depending on the Bedrock pricing for your AWS account.

### One-Time Setup Costs

| Item | Cost |
|------|------|
| Google Cloud TTS API enablement | $0.00 (free to enable) |
| Development time | Your time + Claude Code assistance |
| **Total setup** | **$0.00** |

### Optional Upgrades (future, not MVP)

| Upgrade | Monthly Cost | Benefit |
|---------|-------------|---------|
| ElevenLabs Creator (premium voices) | $22/month | More natural-sounding narration |
| Background music license (Epidemic Sound) | $15/month | Professional ambient tracks |
| Claude Opus for scripts (highest quality) | +$0.05/video | Most creative/nuanced narration |
| Custom domain for video hosting | $0–10/month | Branded video portfolio page |

---

## 8. YouTube Monetization Path

### Requirements (YouTube Partner Program)

**Shorts-specific path:**
- 1,000 subscribers
- 10,000,000 qualified Shorts views in 90 days

**Revenue expectations (Shorts):**
- Shorts RPM: ~$0.03–$0.07 per 1,000 views
- At 100K views/month: ~$3–7/month revenue
- At 1M views/month: ~$30–70/month revenue

### Realistic Timeline

Shorts monetization is a long game. The **primary value proposition is traffic to gridthegrey.com**, not YouTube ad revenue. Each video includes a CTA driving viewers to the full article. Even modest view counts (1,000–5,000 per Short) represent new eyeballs on the brand.

**Phase 1 (Months 1–3):** Build library, establish posting cadence, optimize based on engagement data
**Phase 2 (Months 4–6):** Refine based on analytics — which threat levels, categories, and formats perform best
**Phase 3 (Months 6–12):** Evaluate monetization eligibility, consider long-form companion content

---

## 9. Constraints

- **GitHub Actions runner limits:** 2-core, 7GB RAM, 14GB disk. Playwright + Chromium + ffmpeg fit comfortably. Video rendering should complete in < 5 minutes per video.
- **Pexels ToS:** Free for commercial use with attribution. Videos should include Pexels attribution in the YouTube description (not on-screen). Automated bulk use is permitted under their API terms at current scale.
- **Google Cloud TTS:** Requires a GCP project with billing enabled (even for free tier). Credentials via service account key or workload identity federation (you already use WIF for Google Indexing API).
- **YouTube Data API:** Upload quota is 10,000 units/day; each upload costs ~1,600 units. Supports ~6 uploads/day. Manual upload bypasses this entirely.

---

## 10. What's Left to the Builder

The following decisions are deferred to implementation:

1. **Exact font choice** — match the site's primary font or select a high-legibility alternative for video
2. **Zoompan parameters** — exact zoom speed and direction per scene (subtle Ken Burns; will be tuned visually)
3. **Crossfade duration** — 0.3–0.5 seconds between scenes (will be tuned)
4. **Caption styling** — exact font size, shadow, positioning for burned-in subtitles
5. **Background ambient track selection** — optional; a royalty-free cyberpunk/electronic ambient loop
6. **TTS voice selection** — `en-US-Neural2-D` (default) vs other Neural2 voices; user can override per run
7. **Pexels video integration** — whether to overlay stock video clips on scene cards or keep pure card-based visuals (MVP: cards only; stock video overlay as enhancement)
8. **Error handling** — retry logic for API failures, fallback for missing Pexels results

---

## 11. Implementation Phases

### Phase 1 — MVP (Target: ~7–10 days)
- [ ] `video_pipeline.py` — core orchestrator
- [ ] 4 HTML scene templates with brand CSS
- [ ] Claude Sonnet script generation
- [ ] Google Cloud TTS audio generation
- [ ] ffmpeg assembly with audio-driven timing
- [ ] Sentence-level caption burning
- [ ] GitHub Action workflow (manual dispatch)
- [ ] Output: MP4 + metadata JSON as artifacts

### Phase 2 — Polish (After MVP validated)
- [ ] Zoompan/transition tuning based on real output review
- [ ] Background ambient audio track
- [ ] Pexels video b-roll overlay option
- [ ] LinkedIn square (1:1) variant output
- [ ] Batch processing (multiple slugs in one run)

### Phase 3 — Publish Automation (Next)

Automate publishing to LinkedIn and YouTube while keeping user approval as a gate.

#### Architecture

```
GitHub Action                              GitHub Action
"Generate Video Short"                     "Publish Video Short"
(existing — manual dispatch)               (new — manual dispatch)
        │                                          │
        ▼                                          ▼
   Generate MP4 + metadata              ┌─── platforms? ───┐
        │                               │                  │
        ▼                               ▼                  ▼
   Artifact: video-shorts-{N}      LinkedIn             YouTube
        │                          (Make.com             (YouTube
        ▼                           webhook)              Data API)
   USER REVIEWS VIDEO                   │                  │
   Downloads MP4, watches               ▼                  ▼
        │                          LinkedIn Post      YouTube Short
        ▼                          (auto-published)   (auto-uploaded)
   IF APPROVED → triggers
   "Publish Video Short"
   with run_number={N}
```

#### "Publish Video Short" Workflow

New file: `.github/workflows/video-publish.yml`

```yaml
name: Publish Video Short
on:
  workflow_dispatch:
    inputs:
      run_number:
        description: 'Run number from Generate workflow (e.g., 42)'
        required: true
        type: string
      platforms:
        description: 'Where to publish'
        required: true
        type: choice
        options:
          - linkedin
          - youtube
          - both
```

**Steps:**
1. Download the artifact from the generate workflow using `run_number`
2. Read `_metadata.json` for titles, descriptions, tags, LinkedIn post text
3. If `linkedin`: POST MP4 + metadata to Make.com webhook → auto-publishes to LinkedIn
4. If `youtube`: Upload MP4 via YouTube Data API v3 with metadata
5. If `both`: Do both sequentially

#### LinkedIn via Make.com

**Make.com scenario:**
1. **Trigger:** Custom Webhook (receives video file + metadata JSON)
2. **Action 1:** Parse JSON → extract `linkedin_post` text
3. **Action 2:** LinkedIn → Upload Video
4. **Action 3:** LinkedIn → Create User Post (text from metadata, attached video)

**GitHub secret:** `MAKE_LINKEDIN_WEBHOOK_URL` — the Make.com webhook URL

**GitHub Action step:**
```bash
curl -X POST "$MAKE_LINKEDIN_WEBHOOK_URL" \
  --form-string "metadata=$(cat ${slug}_metadata.json)" \
  --form "video=@${slug}.mp4"
```

#### YouTube via Data API v3

**One-time setup required:**
1. Enable YouTube Data API v3 in GCP project `fiery-tribute-493613-r1`
2. Create OAuth2 Desktop credentials → `client_id` + `client_secret`
3. Run local auth flow once → generates `refresh_token`
4. Store as GitHub secrets: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`

**Upload via Python:**
```python
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials(token=None, refresh_token=REFRESH_TOKEN,
                    client_id=CLIENT_ID, client_secret=CLIENT_SECRET,
                    token_uri="https://oauth2.googleapis.com/token")
youtube = build("youtube", "v3", credentials=creds)
youtube.videos().insert(
    part="snippet,status",
    body={"snippet": {"title": title, "description": desc, "tags": tags},
          "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}},
    media_body=MediaFileUpload(video_path, mimetype="video/mp4"),
).execute()
```

#### Open Decisions (to resolve before implementation)

1. **LinkedIn: post as yourself or as a company page?** — determines Make.com module
2. **LinkedIn: immediate or scheduled?** — Make.com can post immediately or delay
3. **Make.com file size limit** — videos are ~2-5MB, should be within limit (10MB on free plan)
4. **YouTube channel** — needs to be created first (one-time, manual)

#### Daily Workflow After Publish Automation

| Time | Action | Effort |
|------|--------|--------|
| Morning | Pick 1-2 articles, trigger "Generate Video Short" | 1 min |
| ~3 min later | Download artifact, watch on phone | 2 min |
| If approved | Trigger "Publish Video Short" with run number | 30 sec |
| Auto | Video publishes to LinkedIn + YouTube | 0 min |
| **Total** | | **~4 min/day** |

### Phase 4 — Scale (After channel established)
- [ ] Analytics feedback loop (which videos drive most traffic)
- [ ] A/B template variants for different categories
- [ ] ElevenLabs voice upgrade (if warranted)
- [ ] Category background patterns for all 10 categories
- [ ] Deep Signal weekly video digest (compilation format)
- [ ] Background ambient audio track (royalty-free)

---

*Phase 1 (generation) is deployed and operational. Phase 2 (polish) is in progress. Phase 3 (publish automation) is planned — awaiting implementation approval.*
