from __future__ import annotations

from datetime import datetime
from pathlib import Path

from playwright.sync_api import BrowserContext, Error, Locator, Page, TimeoutError, sync_playwright

from app.browser.snapshot import build_page_snapshot
from app.config import settings
from app.logger import console
from app.schemas import PageSnapshot, PageState


class BrowserSession:
    REF_ATTR = "data-agent-ref"

    def __init__(self) -> None:
        self._playwright = None
        self.context: BrowserContext | None = None

    def start(self) -> Page:
        profile_dir: Path = settings.browser_profile_dir
        profile_dir.mkdir(parents=True, exist_ok=True)
        settings.screenshots_dir.mkdir(parents=True, exist_ok=True)

        self._playwright = sync_playwright().start()

        console.print(
            f"[bold cyan]Launching persistent browser[/bold cyan] "
            f"(profile={profile_dir}, headless={settings.headless})"
        )

        self.context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=settings.headless,
            slow_mo=settings.slow_mo_ms,
            viewport={
                "width": settings.viewport_width,
                "height": settings.viewport_height,
            },
        )

        page = self.context.pages[0] if self.context.pages else self.context.new_page()
        page.goto(settings.start_url, wait_until="domcontentloaded")
        return page

    def get_active_page(self) -> Page:
        if not self.context:
            raise RuntimeError("Browser context is not started")

        pages = [p for p in self.context.pages if not p.is_closed()]
        if not pages:
            return self.context.new_page()

        return pages[-1]

    def open_url(self, url: str) -> Page:
        page = self.get_active_page()
        console.print(f"[cyan]open_url[/cyan]: {url}")
        page.goto(url, wait_until="domcontentloaded")
        return page

    def current_state(self) -> PageState:
        page = self.get_active_page()
        return PageState(
            url=page.url,
            title=page.title(),
            is_closed=page.is_closed(),
        )

    def get_snapshot(self) -> PageSnapshot:
        page = self.get_active_page()
        snapshot = build_page_snapshot(page)
        console.print(
            f"[blue]snapshot[/blue]: title='{snapshot.title}', "
            f"elements={len(snapshot.elements)}"
        )
        return snapshot

    def _get_locator_by_ref(self, ref: str) -> Locator:
        page = self.get_active_page()
        locator = page.locator(f'[{self.REF_ATTR}="{ref}"]').first

        count = locator.count()
        if count == 0:
            raise ValueError(
                f"Element with ref='{ref}' not found. "
                f"Build a fresh snapshot before acting."
            )

        return locator

    def click(self, ref: str) -> None:
        locator = self._get_locator_by_ref(ref)
        console.print(f"[cyan]click[/cyan]: ref={ref}")
        locator.scroll_into_view_if_needed()
        locator.click(timeout=5000)

    def type(self, ref: str, text: str, clear_first: bool = True) -> None:
        locator = self._get_locator_by_ref(ref)
        console.print(f"[cyan]type[/cyan]: ref={ref}, text={text!r}")

        locator.scroll_into_view_if_needed()
        locator.click(timeout=5000)

        if clear_first:
            try:
                locator.fill("")
            except Error:
                pass

        try:
            locator.fill(text)
        except Error:
            locator.press("Control+A")
            locator.press("Backspace")
            locator.type(text, delay=20)

    def press_key(self, key: str) -> None:
        page = self.get_active_page()
        console.print(f"[cyan]press_key[/cyan]: {key}")
        page.keyboard.press(key)

    def scroll(self, direction: str = "down", amount: int = 800) -> None:
        page = self.get_active_page()

        if direction not in {"up", "down"}:
            raise ValueError("direction must be 'up' or 'down'")

        delta = amount if direction == "down" else -amount
        console.print(f"[cyan]scroll[/cyan]: direction={direction}, amount={amount}")
        page.mouse.wheel(0, delta)

    def screenshot(self, prefix: str = "step") -> str:
        page = self.get_active_page()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        path = settings.screenshots_dir / f"{prefix}_{timestamp}.png"
        page.screenshot(path=str(path), full_page=True)
        console.print(f"[magenta]screenshot saved[/magenta]: {path}")
        return str(path)

    def go_back(self) -> None:
        page = self.get_active_page()
        console.print("[cyan]back[/cyan]")
        page.go_back(wait_until="domcontentloaded")

    def wait(self, seconds: float) -> None:
        page = self.get_active_page()
        milliseconds = int(seconds * 1000)
        console.print(f"[cyan]wait[/cyan]: {seconds}s")
        page.wait_for_timeout(milliseconds)

    def close(self) -> None:
        if self.context:
            self.context.close()
            self.context = None

        if self._playwright:
            self._playwright.stop()
            self._playwright = None

        console.print("[bold green]Browser session closed[/bold green]")