from __future__ import annotations

from app.browser.session import BrowserSession
from app.logger import console


def print_elements(browser: BrowserSession) -> None:
    snapshot = browser.get_snapshot()

    console.print("\n[bold yellow]Current snapshot[/bold yellow]")
    console.print(f"Title: {snapshot.title}")
    console.print(f"URL:   {snapshot.url}")
    console.print(f"Interactive elements found: {len(snapshot.elements)}")

    for element in snapshot.elements[:20]:
        console.print(
            f"- ref={element.ref} "
            f"tag={element.tag} "
            f"role={element.role} "
            f"type={element.type} "
            f"text={element.text!r} "
            f"placeholder={element.placeholder!r} "
            f"href={element.href!r}"
        )


def main() -> None:
    browser = BrowserSession()

    try:
        browser.start()
        browser.open_url("https://www.python.org")

        print_elements(browser)
        browser.screenshot("before_manual_ref_actions")

        console.print(
            "\n[bold cyan]Manual ref test[/bold cyan]\n"
            "1. Посмотри список элементов выше\n"
            "2. Если видишь поле ввода, введи его ref\n"
            "3. Если хочешь просто проверить клик — введи ref кнопки/ссылки\n"
        )

        action = input("Введите действие (click/type/skip): ").strip().lower()

        if action == "click":
            ref = input("Введите ref для click: ").strip()
            browser.click(ref)
            browser.wait(1)
            browser.screenshot("after_click")

        elif action == "type":
            ref = input("Введите ref для type: ").strip()
            text = input("Введите текст: ").strip()
            browser.type(ref, text)
            browser.wait(0.5)

            press_enter = input("Нажать Enter после ввода? (y/n): ").strip().lower()
            if press_enter == "y":
                browser.press_key("Enter")
                browser.wait(1)

            browser.screenshot("after_type")

        else:
            console.print("[yellow]Skipping manual action test[/yellow]")

        console.print("\n[bold green]Final state[/bold green]")
        state = browser.current_state()
        console.print(f"Title: {state.title}")
        console.print(f"URL:   {state.url}")

        input("\nPress Enter to close browser...\n")
    finally:
        browser.close()


if __name__ == "__main__":
    main()