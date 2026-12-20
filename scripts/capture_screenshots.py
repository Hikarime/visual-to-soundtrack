"""Screenshot sequence of one real request in the running app, for the report (PROJECT_PLAN.md §4.4).

Runs the Studio's Munch sample (non-commercial) end to end in a headless browser: start page, working state,
mood reading, emotion map and matches, the agent's note with sources and tool timeline, video export, the video's
end credit, Saved projects, the License assistant and the API docs. Uses only the app's sample images; run it on a
stack with empty volumes so that Saved projects shows only this request.

    pip install playwright && python -m playwright install chromium     # once
    python scripts/capture_screenshots.py --base http://localhost:8080   # a stack started with docker compose

Writes PNGs at twice the viewport's pixel density to docs/figures/screenshots/. Calls the configured chat model
(image reading, one agent request, one export, one licence question).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures" / "screenshots"
LONG = 180_000  # ms; a full agent request takes about 10-20 s, rendering a few seconds


def shot(page: Page, name: str, selector: str | None = None, margin: int = 32) -> None:
    """The viewport, or one part of the page with a margin of the page around it."""
    path = OUT / f"{name}.png"
    if selector is None:
        page.screenshot(path=str(path), animations="disabled")
    else:
        box = page.locator(selector).bounding_box()
        scroll = page.evaluate("[window.scrollX, window.scrollY]")
        width = page.evaluate("document.documentElement.scrollWidth")
        x, y = max(0, box["x"] + scroll[0] - margin), max(0, box["y"] + scroll[1] - margin)
        clip = {"x": x, "y": y, "width": min(width - x, box["width"] + 2 * margin), "height": box["height"] + 2 * margin}
        page.screenshot(path=str(path), clip=clip, full_page=True, animations="disabled")
    print("wrote", path.relative_to(ROOT))


def studio(page: Page, base: str) -> None:
    page.goto(base + "/#/")
    expect(page.get_by_text("Start with an image")).to_be_visible()
    expect(page.locator("svg.map circle")).to_have_count(37, timeout=LONG)
    shot(page, "01_studio_start")

    page.get_by_role("button", name="Melancholy (Munch)").click()
    expect(page.get_by_alt_text("Your image")).to_be_visible()
    page.get_by_role("button", name="Find a soundtrack").click()
    status = page.get_by_text("The agent is predicting, ranking and checking licenses")
    expect(status).to_be_visible(timeout=LONG)
    shot(page, "02_working")

    expect(page.locator(".agent .note")).to_be_visible(timeout=LONG)
    expect(status).to_be_hidden(timeout=LONG)
    shot(page, "03_mood_reading", "section.hero")
    shot(page, "04_map_and_matches", "section.matches")
    shot(page, "05_agent_note", "section.agent")

    page.locator("#rights").check()
    page.get_by_role("button", name="Create video").click()
    expect(page.locator(".downloads")).to_be_visible(timeout=LONG)
    shot(page, "06_export", "section.agent")
    # the last seconds of the video, where the end credit is shown
    video = page.locator(".stage video")
    video.scroll_into_view_if_needed()
    video.evaluate("""v => new Promise((done, fail) => {
        const timer = setTimeout(() => fail(new Error('the video did not load or seek within 30 s')), 30000)
        v.addEventListener('error', () => fail(new Error('the video failed to load')), {once: true})
        const seek = () => { v.addEventListener('seeked', () => { clearTimeout(timer); setTimeout(done, 300) }, {once: true});
                             v.currentTime = v.duration - 1.8 }
        v.readyState >= 1 ? seek() : v.addEventListener('loadedmetadata', seek, {once: true}) })""")
    page.mouse.move(0, 0)  # hide the player controls
    page.wait_for_timeout(2500)
    shot(page, "07_video_end_credit", ".stage", margin=0)


def other_pages(page: Page, base: str) -> None:
    page.goto(base + "/#/saved")
    expect(page.locator(".project-grid li").first).to_be_visible(timeout=LONG)
    page.wait_for_load_state("networkidle")
    shot(page, "08_saved_projects")

    page.goto(base + "/#/license")
    expect(page.get_by_role("heading", name="Ask about a music license")).to_be_visible()
    page.locator(".chips button").first.click()
    expect(page.locator("#qa-sources")).to_be_visible(timeout=LONG)
    page.wait_for_load_state("networkidle")
    shot(page, "09_license_assistant")

    page.goto(base + "/docs")
    expect(page.get_by_text("/api/predict")).to_be_visible(timeout=LONG)
    shot(page, "10_api_docs")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8080")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        studio(page, args.base)
        other_pages(page, args.base)
        browser.close()


if __name__ == "__main__":
    main()
