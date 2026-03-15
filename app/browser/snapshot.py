from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Page

from app.schemas import PageSnapshot

DOM_SCRIPT_PATH = Path(__file__).with_name("dom.js")


def build_page_snapshot(page: Page) -> PageSnapshot:
    script = DOM_SCRIPT_PATH.read_text(encoding="utf-8")
    raw = page.evaluate(script)
    return PageSnapshot.model_validate(raw)