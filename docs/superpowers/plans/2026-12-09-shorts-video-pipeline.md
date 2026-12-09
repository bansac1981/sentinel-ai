# Shorts Video Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an automated pipeline that converts selected Hugo blog articles into branded 45–60 second vertical videos for YouTube Shorts and LinkedIn, outputting MP4 files via GitHub Actions for manual review and upload.

**Architecture:** A standalone Python script (`video_pipeline.py`) orchestrates five stages: article loading → Claude Sonnet script generation → Google Cloud TTS audio → Playwright HTML-to-PNG card rendering → ffmpeg video assembly. All new files; no existing files modified. The pipeline runs as a GitHub Action (manual dispatch) and outputs MP4 + metadata JSON as downloadable artifacts.

**Tech Stack:** Python 3.12, Anthropic SDK (`anthropic`), Google Cloud TTS (`google-cloud-texttospeech`), Playwright (`playwright`), Jinja2, ffmpeg, ffprobe, pytest

**Spec:** `docs/shorts_video.md`

## Global Constraints

- **Rollback safety:** ALL files are new. No existing file is modified. Rollback = delete the new files. The existing site, pipeline, workflows, and content are untouched.
- **New files only:** `video_pipeline.py`, `video-requirements.txt`, `scripts/video_templates/*`, `.github/workflows/video-shorts.yml`, `tests/test_video_pipeline.py`
- **Model:** Claude Sonnet via `CLAUDE_MODEL` env var (default: `claude-sonnet-4-6`), matching the existing pattern in `pipeline.py`
- **Anthropic SDK pattern:** `anthropic.Anthropic()` (auto-reads `ANTHROPIC_API_KEY` from env), `client.messages.create()`, JSON response with markdown fence stripping
- **Jinja2 pattern:** `Environment(loader=FileSystemLoader(...), autoescape=True)`, matching `scripts/publish_deep_signal.py`
- **GitHub Action pattern:** `actions/setup-python@v5` with 3.12, secrets via `${{ secrets.X }}`, manual dispatch via `workflow_dispatch`
- **Env var pattern:** `os.getenv("NAME", "default")` throughout
- **Video output:** 1080×1920 vertical MP4, H.264 + AAC, 30fps
- **Python style:** Follow existing project conventions — functions, not classes; `pathlib.Path` for file paths; `argparse` for CLI

## Review Focus

1. **Article with missing optional frontmatter fields** (no `tldr_what`, no `mitre_techniques`, empty `owasp_categories`): Script generator and templates must handle gracefully with fallback text, not crash or produce empty cards. → Test in Task 2 and Task 4.
2. **Claude returning malformed or non-JSON response:** The fence-stripping + `json.loads` pattern can fail on truncated or narrative responses. Must retry once then fail with a clear error. → Test in Task 2.
3. **TTS audio producing very short scenes** (< 2 sec) or very long scenes (> 30 sec): ffmpeg zoompan parameters are duration-dependent; extreme values could produce garbled output or exceed Shorts length. Must clamp scene durations. → Test in Task 3.
4. **On-screen text overflowing card dimensions:** Long titles, long action items, or many MITRE techniques could overflow the 1080×1920 card. Templates must truncate or scale. → Test in Task 4.
5. **ffmpeg crossfade offset miscalculation:** If scene duration offsets don't account for crossfade overlap, the final video will have audio/visual desync. The offset formula must subtract cumulative crossfade time. → Test in Task 5.

---

## File Structure

```
sentinel-ai/                          (existing repo root)
├── video_pipeline.py                 # NEW — main orchestrator + CLI
├── video-requirements.txt            # NEW — video pipeline dependencies (separate from existing requirements.txt)
├── scripts/
│   └── video_templates/              # NEW — entire directory
│       ├── base.html                 # Shared 1080×1920 vertical layout
│       ├── hook_card.html            # Scene 1: threat hook
│       ├── detail_card.html          # Scene 2: technical detail
│       ├── action_card.html          # Scene 3: defender actions
│       ├── cta_card.html             # Scene 4: call to action
│       └── brand.css                 # Video-specific brand styles
├── .github/
│   └── workflows/
│       └── video-shorts.yml          # NEW — manual dispatch workflow
└── tests/
    └── test_video_pipeline.py        # NEW — unit tests
```

**No existing files modified.** Dependencies are in a separate `video-requirements.txt` to avoid touching `requirements.txt`.

---

### Task 1: Article Loader + Frontmatter Parser

**Files:**
- Create: `video_pipeline.py` (initial — article loading functions only)
- Create: `tests/test_video_pipeline.py` (initial — article loader tests only)
- Create: `video-requirements.txt`

**Interfaces:**
- Consumes: Hugo markdown files at `hugo-site/content/posts/<date>-<slug>.md`
- Produces:
  - `load_article(slug: str, posts_dir: Path) -> dict` — returns dict with keys: `title`, `summary`, `tldr_what`, `tldr_who_at_risk`, `tldr_actions`, `threat_level`, `categories`, `tags`, `mitre_techniques`, `owasp_categories`, `source`, `source_url`, `article_url`, `slug`, `date`
  - `find_article_by_slug(slug: str, posts_dir: Path) -> Path | None` — glob for `*-{slug}.md` in posts_dir

- [ ] **Step 1: Create `video-requirements.txt`**

```
anthropic>=0.40.0
google-cloud-texttospeech>=2.14.0
playwright>=1.40.0
jinja2>=3.1.0
pytest>=8.0.0
```

- [ ] **Step 2: Write failing tests for `find_article_by_slug` and `load_article`**

In `tests/test_video_pipeline.py`:
- `test_find_article_by_slug_returns_path()` — create a temp dir with a file `2026-11-20-test-rce-vuln.md`, assert `find_article_by_slug("test-rce-vuln", tmp)` returns its path
- `test_find_article_by_slug_returns_none_for_missing()` — assert returns `None` for nonexistent slug
- `test_load_article_parses_all_fields()` — write a sample markdown string with full frontmatter (all fields from the archetype in `hugo-site/archetypes/posts.md`), write to temp file, call `load_article`, assert all 15 keys present with correct values
- `test_load_article_handles_missing_optional_fields()` — frontmatter with only `title`, `summary`, `threat_level` — assert missing fields default to empty string or empty list, not KeyError

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/test_video_pipeline.py -v`
Expected: FAIL — `video_pipeline` module not found

- [ ] **Step 4: Implement `find_article_by_slug` and `load_article` in `video_pipeline.py`**

Use the `newsletter_digest.py` regex helper pattern for frontmatter parsing (`_get()` for scalars, `_get_list()` for YAML arrays). `find_article_by_slug` uses `glob("*-{slug}.md")` on `posts_dir`. Build `article_url` from slug: `https://gridthegrey.com/posts/{slug}/`.

Defaults for missing fields: empty string for scalars, empty list for arrays.

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest tests/test_video_pipeline.py -v`
Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
git add video_pipeline.py video-requirements.txt tests/test_video_pipeline.py
git commit -m "feat(video): add article loader with frontmatter parser"
```

---

### Task 2: Script Generator (Claude Sonnet)

**Files:**
- Modify: `video_pipeline.py` (add script generation functions)
- Modify: `tests/test_video_pipeline.py` (add script generation tests)

**Interfaces:**
- Consumes: `load_article()` output dict (from Task 1)
- Produces:
  - `generate_script(article: dict, client: anthropic.Anthropic, model: str) -> dict` — returns dict with keys: `scenes` (list of 4 scene dicts, each with `scene`, `narration`, `on_screen_text`, `visual_keywords`), `youtube_title`, `youtube_description`, `youtube_tags`, `linkedin_post`
  - `build_video_system_prompt() -> str` — returns the system prompt for script generation
  - Each scene dict: `{"scene": str, "narration": str, "on_screen_text": str, "visual_keywords": list[str]}`

- [ ] **Step 1: Write failing tests for script generation**

- `test_generate_script_returns_valid_structure()` — mock `client.messages.create` to return a fixture JSON string (a complete 4-scene script). Assert output has `scenes` list of length 4, each scene has keys `scene`, `narration`, `on_screen_text`. Assert `youtube_title` is a non-empty string. Assert `youtube_tags` is a list.
- `test_generate_script_strips_markdown_fences()` — mock API to return JSON wrapped in ` ```json ... ``` `. Assert it still parses correctly.
- `test_generate_script_handles_missing_frontmatter_gracefully()` — pass article dict with empty `tldr_what`, empty `mitre_techniques`. Assert no crash, scenes still generated (Claude will work with what's available).
- `test_generate_script_retries_on_malformed_json()` — mock API to return non-JSON on first call, valid JSON on second. Assert it succeeds after retry. Mock to fail twice — assert it raises `ValueError` with descriptive message.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_video_pipeline.py::test_generate_script_returns_valid_structure -v`
Expected: FAIL — `generate_script` not defined

- [ ] **Step 3: Implement `build_video_system_prompt` and `generate_script` in `video_pipeline.py`**

System prompt instructs Claude Sonnet to: act as a cybersecurity video scriptwriter for Grid the Grey; output strictly JSON matching the schema from spec section 5.5; write a compelling 3-second hook as the first narration line; keep total narration under 150 words (~60 seconds at TTS pace); make on-screen text punchy and scannable (max 3 lines per scene); generate YouTube title under 70 chars with power words; include article URL in youtube_description and linkedin_post.

API call pattern: match `pipeline.py` — `client.messages.create(model=model, max_tokens=2048, system=prompt_str, messages=[...])`. Parse response with fence stripping + `json.loads`. Retry once on `json.JSONDecodeError`.

Env vars: `ANTHROPIC_API_KEY` (existing), `VIDEO_CLAUDE_MODEL` with default `claude-sonnet-4-6`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_video_pipeline.py -k "generate_script" -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add video_pipeline.py tests/test_video_pipeline.py
git commit -m "feat(video): add Claude Sonnet script generator with retry"
```

---

### Task 3: Audio Pipeline (TTS + Duration + Captions)

**Files:**
- Modify: `video_pipeline.py` (add audio generation functions)
- Modify: `tests/test_video_pipeline.py` (add audio and caption tests)

**Interfaces:**
- Consumes: `scenes` list from `generate_script()` output (Task 2)
- Produces:
  - `generate_scene_audio(scenes: list[dict], output_dir: Path, voice: str, speaking_rate: float) -> list[dict]` — generates MP3 per scene, measures duration via ffprobe, returns scenes list with added keys `audio_path` (Path) and `audio_duration_sec` (float)
  - `measure_audio_duration(audio_path: Path) -> float` — runs `ffprobe`, returns duration in seconds
  - `generate_srt_captions(scenes: list[dict]) -> str` — takes scenes with `narration` and `audio_duration_sec`, returns `.srt` formatted string with sentence-level timestamps
  - `clamp_scene_duration(duration: float, min_sec: float = 3.0, max_sec: float = 25.0) -> float` — clamp extreme durations

- [ ] **Step 1: Write failing tests for captions and duration clamping**

- `test_generate_srt_captions_format()` — pass 4 scenes with known `narration` and `audio_duration_sec` values (8.5, 16.7, 12.3, 5.5). Assert output is valid SRT: 4 entries, timestamps sequential, first starts at `00:00:00,000`, second starts at `00:00:08,500`, cumulative offsets correct.
- `test_generate_srt_captions_empty_narration()` — scene with empty narration string. Assert it's skipped in SRT output.
- `test_clamp_scene_duration_within_range()` — 10.0 → 10.0
- `test_clamp_scene_duration_too_short()` — 1.5 → 3.0
- `test_clamp_scene_duration_too_long()` — 35.0 → 25.0
- `test_measure_audio_duration()` — create a 2-second silent WAV file using `wave` stdlib module, convert to mp3 is impractical in test; instead test with a mock of `subprocess.run` returning ffprobe JSON output `{"format": {"duration": "8.512"}}`. Assert returns `8.512`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_video_pipeline.py -k "srt or clamp or measure" -v`
Expected: FAIL

- [ ] **Step 3: Implement `clamp_scene_duration`, `measure_audio_duration`, `generate_scene_audio`, `generate_srt_captions`**

`measure_audio_duration`: run `ffprobe -v quiet -print_format json -show_format <path>`, parse `float(result["format"]["duration"])`.

`generate_scene_audio`: for each scene, call `google.cloud.texttospeech.TextToSpeechClient().synthesize_speech()` with `voice=texttospeech.VoiceSelectionParams(language_code="en-US", name=voice)`, `audio_config=texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3, speaking_rate=speaking_rate)`. Write `response.audio_content` to `output_dir/scene_{i}.mp3`. Measure with `measure_audio_duration`. Clamp. Add `audio_path` and `audio_duration_sec` to each scene dict.

`generate_srt_captions`: iterate scenes, accumulate offset from `audio_duration_sec`, format each as SRT entry with sequence number, `HH:MM:SS,mmm --> HH:MM:SS,mmm` timestamps, and narration text. Skip scenes with empty narration.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_video_pipeline.py -k "srt or clamp or measure" -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add video_pipeline.py tests/test_video_pipeline.py
git commit -m "feat(video): add TTS audio generation with SRT captions"
```

---

### Task 4: HTML Scene Templates + Card Renderer

**Files:**
- Create: `scripts/video_templates/brand.css`
- Create: `scripts/video_templates/base.html`
- Create: `scripts/video_templates/hook_card.html`
- Create: `scripts/video_templates/detail_card.html`
- Create: `scripts/video_templates/action_card.html`
- Create: `scripts/video_templates/cta_card.html`
- Modify: `video_pipeline.py` (add rendering functions)
- Modify: `tests/test_video_pipeline.py` (add rendering tests)

**Interfaces:**
- Consumes: Scene dicts from `generate_script()` output (Task 2), plus `article` dict fields for framework badges
- Produces:
  - `render_scene_cards(script: dict, article: dict, output_dir: Path) -> list[Path]` — renders each scene's HTML template via Playwright, returns list of PNG paths in scene order
  - `render_html_to_png(html_content: str, output_path: Path, width: int = 1080, height: int = 1920) -> Path` — Playwright screenshot of HTML string
  - `build_scene_context(scene: dict, article: dict) -> dict` — merge scene data with article metadata for template context

- [ ] **Step 1: Create `scripts/video_templates/brand.css`**

Brand palette from spec section 5.3:
- `--bg-dark: #0a0a0f`, `--accent-red: #ff3b3b`, `--text-primary: #ffffff`, `--text-secondary: #a0a0b0`, `--surface: #12121a`, `--border: #1a1a2e`
- Threat level colors: `--critical: #ff3b3b`, `--high: #ff8c00`, `--medium: #ffd700`, `--low: #4ade80`
- Base font: `Inter, -apple-system, BlinkMacSystemFont, sans-serif` (high legibility for video)
- Full-bleed body: `width: 1080px; height: 1920px; margin: 0; padding: 60px; box-sizing: border-box; background: var(--bg-dark);`
- Utility classes: `.threat-badge` (rounded pill with threat-level color), `.framework-chip` (small styled tag for MITRE/OWASP), `.accent-line` (horizontal red divider), `.watermark` (subtle bottom-corner "GRID THE GREY"), `.grid-overlay` (repeating grid pattern at 5% opacity)
- Text truncation: `.text-clamp-2`, `.text-clamp-3` using `-webkit-line-clamp`

- [ ] **Step 2: Create `scripts/video_templates/base.html`**

Jinja2 HTML template: `<!DOCTYPE html>`, viewport 1080×1920, inline `<style>` loading `brand.css` content (Playwright renders from string, so CSS must be inlined or embedded). Block `{% block content %}{% endblock %}`. Grid overlay div. Watermark div.

- [ ] **Step 3: Create the four scene templates**

Each extends `base.html` via Jinja2 `{% extends "base.html" %}`:

**`hook_card.html`:** Threat level badge bar (top, full-width, color-coded). Category tag pill. Large headline from `on_screen_text` (white, bold, max 3 lines with clamp). `threat_level` as large styled badge. Source attribution line.

**`detail_card.html`:** Section header "WHAT HAPPENED". Body text from `on_screen_text` (bullet points, white). MITRE ATT&CK technique chips (if present, max 3 shown). Source name and date.

**`action_card.html`:** Section header "DEFEND". Numbered action items from `on_screen_text` (each on its own line). OWASP LLM category chips (if present, max 3 shown). Red accent line divider.

**`cta_card.html`:** Centered layout. "GRID THE GREY" in large text. "Read full analysis →" with `article_url` displayed. "Subscribe for daily AI security intelligence" tagline. Red accent glow effect.

All templates must handle missing data: `{% if mitre_techniques %}` guards, `{{ on_screen_text | default('') }}` filters.

- [ ] **Step 4: Write failing tests for rendering**

- `test_build_scene_context_merges_data()` — pass a scene dict and article dict, assert output has keys from both, assert `threat_level` comes from article, `narration` from scene.
- `test_build_scene_context_defaults_missing_fields()` — pass article with no `mitre_techniques` key. Assert output has `mitre_techniques` as empty list.
- `test_render_scene_cards_produces_pngs()` — integration test (marked `@pytest.mark.integration`): render a minimal hook_card template to PNG via Playwright, assert output file exists and is > 10KB (not empty/corrupt). This test requires Playwright to be installed; skip if not available.

- [ ] **Step 5: Run tests to verify they fail**

Run: `python -m pytest tests/test_video_pipeline.py -k "scene_context" -v`
Expected: FAIL

- [ ] **Step 6: Implement `build_scene_context`, `render_html_to_png`, `render_scene_cards` in `video_pipeline.py`**

`build_scene_context`: merge scene dict + article dict, with defaults for all optional fields (empty list for arrays, empty string for scalars, "MEDIUM" for missing threat_level).

`render_html_to_png`: Jinja2 `Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True)` matching the `publish_deep_signal.py` pattern. Render template to HTML string. Inline `brand.css` into the template via Jinja2 include or by reading and embedding. Launch Playwright Chromium (`playwright.sync_api`), create page with `viewport={"width": 1080, "height": 1920}`, `page.set_content(html)`, `page.screenshot(path=output_path, type="png")`.

`render_scene_cards`: map scene names to template files (`hook` → `hook_card.html`, etc.), call `render_html_to_png` for each, return list of output PNG paths.

- [ ] **Step 7: Run tests to verify they pass**

Run: `python -m pytest tests/test_video_pipeline.py -k "scene_context" -v`
Expected: ALL PASS

- [ ] **Step 8: Commit**

```bash
git add scripts/video_templates/ video_pipeline.py tests/test_video_pipeline.py
git commit -m "feat(video): add HTML scene templates and Playwright card renderer"
```

---

### Task 5: FFmpeg Video Assembler

**Files:**
- Modify: `video_pipeline.py` (add video assembly functions)
- Modify: `tests/test_video_pipeline.py` (add assembly tests)

**Interfaces:**
- Consumes: list of PNG paths from `render_scene_cards()` (Task 4), scenes with `audio_path` and `audio_duration_sec` from `generate_scene_audio()` (Task 3), SRT string from `generate_srt_captions()` (Task 3)
- Produces:
  - `build_ffmpeg_command(card_paths: list[Path], scenes: list[dict], srt_path: Path, output_path: Path, crossfade_duration: float = 0.4) -> list[str]` — returns the ffmpeg command as a list of strings (for `subprocess.run`)
  - `assemble_video(card_paths: list[Path], scenes: list[dict], srt_path: Path, output_path: Path, crossfade_duration: float = 0.4) -> Path` — runs ffmpeg, returns output path
  - `concat_audio_files(audio_paths: list[Path], output_path: Path) -> Path` — concatenates scene MP3s into one file via ffmpeg concat demuxer

- [ ] **Step 1: Write failing tests for ffmpeg command construction**

- `test_build_ffmpeg_command_basic_structure()` — pass 4 card paths, 4 scenes with durations [8.5, 16.7, 12.3, 5.5], an SRT path, an output path. Assert returned command list starts with `"ffmpeg"`. Assert `-i` appears for each card path. Assert output path is last argument. Assert command contains `zoompan`. Assert command contains `xfade`.
- `test_build_ffmpeg_command_crossfade_offsets()` — same inputs. The xfade offsets must account for crossfade overlap. First crossfade offset = `8.5 - 0.4 = 8.1`. Second offset = `8.1 + 16.7 - 0.4 = 24.4`. Third offset = `24.4 + 12.3 - 0.4 = 36.3`. Assert these exact offset values appear in the command string (joined).
- `test_build_ffmpeg_command_includes_subtitle_filter()` — assert the SRT path appears in the command and `subtitles=` filter is present.
- `test_concat_audio_files_creates_list_file()` — mock `subprocess.run`, assert it's called with ffmpeg concat demuxer args and a file list.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_video_pipeline.py -k "ffmpeg or concat_audio" -v`
Expected: FAIL

- [ ] **Step 3: Implement `build_ffmpeg_command`, `assemble_video`, `concat_audio_files`**

`concat_audio_files`: write a concat list file (`file 'scene_0.mp3'\nfile 'scene_1.mp3'\n...`), run `ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp3`.

`build_ffmpeg_command`: for each of 4 cards, add `-loop 1 -t {duration} -i {card_path}` inputs. Build a filter_complex chain:
1. Each input gets a zoompan filter: `[{i}:v]zoompan=z='min(zoom+0.0005,1.15)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30[v{i}]`
2. Chain xfade transitions between adjacent zoompan outputs: `[v0][v1]xfade=transition=fadeblack:duration={cf}:offset={offset}[x0]; [x0][v2]xfade=...`
3. Final video gets subtitle burn-in: `subtitles={srt_path}:force_style='FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=120'`
4. Audio input: `-i {concat_audio_path}`
5. Output: `-c:v libx264 -preset medium -crf 23 -c:a aac -b:a 128k -movflags +faststart {output_path}`

Crossfade offset formula: `offset_n = sum(durations[0:n+1]) - (n+1) * crossfade_duration` (each crossfade eats into both adjacent scenes).

`assemble_video`: call `build_ffmpeg_command`, run via `subprocess.run(cmd, check=True, capture_output=True)`, return output path.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_video_pipeline.py -k "ffmpeg or concat_audio" -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add video_pipeline.py tests/test_video_pipeline.py
git commit -m "feat(video): add ffmpeg video assembler with zoompan and crossfades"
```

---

### Task 6: Main Orchestrator + CLI

**Files:**
- Modify: `video_pipeline.py` (add CLI, main orchestrator, metadata output)

**Interfaces:**
- Consumes: all functions from Tasks 1–5
- Produces:
  - `process_article(slug: str, output_dir: Path, posts_dir: Path, voice: str, speaking_rate: float, model: str) -> dict` — full pipeline for one article, returns dict with `video_path`, `metadata` (youtube title/desc/tags, linkedin post)
  - `main()` — CLI entrypoint via `argparse`
  - CLI args: `--slugs` (comma-separated), `--output-dir` (default `videos/`), `--posts-dir` (default `hugo-site/content/posts`), `--voice` (default `en-US-Neural2-D`), `--speaking-rate` (default `1.05`), `--model` (default from `VIDEO_CLAUDE_MODEL` env var)

- [ ] **Step 1: Implement `process_article` function**

Wires the pipeline:
1. `article = load_article(slug, posts_dir)` — fail with clear error if not found
2. `script = generate_script(article, client, model)`
3. `scenes = generate_scene_audio(script["scenes"], work_dir, voice, speaking_rate)`
4. `srt_content = generate_srt_captions(scenes)` — write to `work_dir/captions.srt`
5. `card_paths = render_scene_cards(script, article, work_dir)`
6. `concat_audio_files(...)` — combine scene audio
7. `video_path = assemble_video(card_paths, scenes, srt_path, output_path)`
8. Write metadata JSON (youtube_title, youtube_description, youtube_tags, linkedin_post) to `{output_dir}/{slug}_metadata.json`
9. Return `{"video_path": video_path, "metadata": script metadata}`

Use `tempfile.mkdtemp()` for `work_dir`, clean up on success.

- [ ] **Step 2: Implement `main()` with argparse CLI**

```
usage: video_pipeline.py [-h] --slugs SLUGS [--output-dir DIR] [--posts-dir DIR]
                         [--voice VOICE] [--speaking-rate RATE] [--model MODEL]
```

Parse `--slugs` by splitting on comma. Loop over slugs, call `process_article` for each. Print summary: slug, video path, duration. Exit 0 if all succeed, exit 1 if any fail (with error details).

- [ ] **Step 3: Add `if __name__ == "__main__": main()` block**

- [ ] **Step 4: Manual smoke test**

Run locally on one article (pick a recent high-threat-level article):
```bash
python video_pipeline.py --slugs <test-slug> --output-dir videos/
```
Verify: MP4 file created, plays correctly, ~45–60 seconds, 1080×1920, has audio and captions, metadata JSON present.

- [ ] **Step 5: Commit**

```bash
git add video_pipeline.py
git commit -m "feat(video): add main orchestrator and CLI entrypoint"
```

---

### Task 7: GitHub Action Workflow

**Files:**
- Create: `.github/workflows/video-shorts.yml`

**Interfaces:**
- Consumes: `video_pipeline.py` CLI (Task 6)
- Produces: GitHub Action that runs the pipeline on manual dispatch and uploads MP4 + metadata JSON as downloadable artifacts

- [ ] **Step 1: Create `.github/workflows/video-shorts.yml`**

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
        description: 'Google TTS voice name'
        required: false
        default: 'en-US-Neural2-D'
        type: string
      speaking_rate:
        description: 'TTS speaking rate (0.5-2.0)'
        required: false
        default: '1.05'
        type: string

jobs:
  generate-video:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          pip install -r video-requirements.txt
          playwright install chromium --with-deps

      - name: Install ffmpeg
        run: sudo apt-get update && sudo apt-get install -y ffmpeg

      - name: Generate videos
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          VIDEO_CLAUDE_MODEL: ${{ vars.VIDEO_CLAUDE_MODEL || 'claude-sonnet-4-6' }}
          GOOGLE_APPLICATION_CREDENTIALS: # See note below
        run: |
          mkdir -p videos
          python video_pipeline.py \
            --slugs "${{ github.event.inputs.slugs }}" \
            --voice "${{ github.event.inputs.voice }}" \
            --speaking-rate "${{ github.event.inputs.speaking_rate }}" \
            --output-dir videos/

      - name: Upload video artifacts
        uses: actions/upload-artifact@v4
        with:
          name: video-shorts-${{ github.run_number }}
          path: videos/
          retention-days: 30
```

**GCP authentication note:** Google Cloud TTS requires credentials. Two options documented as comments in the workflow:
- Option A: `GOOGLE_APPLICATION_CREDENTIALS` secret containing a service account key JSON (simplest)
- Option B: Workload Identity Federation matching the existing pattern in `deploy.yml` (more secure, no key to rotate)

The implementer should follow whichever pattern the user prefers. Both are documented as comments in the workflow file.

- [ ] **Step 2: Verify workflow syntax**

Run: `python -c "import yaml; yaml.safe_load(open('.github/workflows/video-shorts.yml'))"` or use `actionlint` if available.

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/video-shorts.yml
git commit -m "feat(video): add GitHub Action for manual video generation"
```

---

## Rollback Procedure

To completely remove the video pipeline with zero impact on the existing site:

```bash
git rm video_pipeline.py
git rm video-requirements.txt
git rm -r scripts/video_templates/
git rm .github/workflows/video-shorts.yml
git rm -r tests/test_video_pipeline.py
rm -rf videos/
git commit -m "chore: remove video pipeline"
```

No existing file was modified. No configuration was changed. The site, existing workflows, and content are untouched.
