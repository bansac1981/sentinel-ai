#!/usr/bin/env python3
"""Render a category background animation HTML to a looping MP4.

Usage:
    python render_bg.py --category supply-chain --output scripts/video_templates/bg_supply-chain.mp4
    python render_bg.py --category supply-chain --output scripts/video_templates/bg_supply-chain.mp4 --duration 5 --fps 30

Requires: playwright, ffmpeg
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent / "scripts" / "video_templates"
WIDTH = 1080
HEIGHT = 1920


def render_bg_video(category: str, output: Path, duration: float = 5.0, fps: int = 30):
    """Render an HTML animation to MP4 by capturing frames via Playwright."""
    from playwright.sync_api import sync_playwright

    html_path = TEMPLATES_DIR / f"bg_{category}.html"
    if not html_path.exists():
        print(f"ERROR: {html_path} not found", file=sys.stderr)
        sys.exit(1)

    total_frames = int(duration * fps)
    frame_interval_ms = 1000.0 / fps

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        print(f"Rendering {total_frames} frames from {html_path.name}...")

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})

            # Load the HTML file
            page.goto(f"file:///{html_path.resolve().as_posix()}")
            page.wait_for_timeout(500)  # let initial animations start

            # Capture frames
            for frame in range(total_frames):
                frame_path = tmp / f"frame_{frame:05d}.png"
                page.screenshot(path=str(frame_path), type="png")
                # Advance time by waiting for the next frame interval
                page.wait_for_timeout(int(frame_interval_ms))

                if (frame + 1) % 30 == 0:
                    print(f"  Frame {frame + 1}/{total_frames}")

            browser.close()

        # Stitch frames into MP4 with ffmpeg
        print("Stitching frames into MP4...")
        output.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(tmp / "frame_%05d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "medium",
            "-crf", "23",
            "-movflags", "+faststart",
            str(output),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        size_kb = output.stat().st_size / 1024
        print(f"Done: {output} ({size_kb:.0f} KB)")


def main():
    parser = argparse.ArgumentParser(description="Render category background animation to MP4")
    parser.add_argument("--category", required=True, help="Category slug (e.g. supply-chain)")
    parser.add_argument("--output", required=True, type=Path, help="Output MP4 path")
    parser.add_argument("--duration", type=float, default=5.0, help="Loop duration in seconds")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second")
    args = parser.parse_args()

    render_bg_video(args.category, args.output, args.duration, args.fps)


if __name__ == "__main__":
    main()
