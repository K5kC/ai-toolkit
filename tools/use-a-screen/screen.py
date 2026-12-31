"""A practice screen: one local page in a throwaway browser, with no internet.

It runs the actions a model asks for, and asks a person before a risky one.
The action names are the ones Claude's computer use tool has.
"""

import io
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).parent / "shop.html"
KEYS = {"Return": "Enter", "ctrl": "Control", "alt": "Alt", "shift": "Shift",
        "super": "Meta", "Page_Down": "PageDown", "Page_Up": "PageUp", "BackSpace": "Backspace", "space": "Space"}


def ask_person(what):
    return input(f"The model wants to {what}. Allow? [y/N] ").strip().lower() == "y"


class Screen:
    def __init__(self, approve=ask_person, shrink=1.0, show=False, page=PAGE):
        self.approve, self.shrink = approve, shrink
        self.play = sync_playwright().start()
        self.browser = self.play.chromium.launch(channel="chrome", headless=not show)
        self.page = self.browser.new_page(viewport={"width": 1100, "height": 760})
        # Only the practice page may load.
        self.page.route("**/*", lambda r: r.continue_() if r.request.url == page.as_uri() else r.abort())
        self.page.goto(page.as_uri())

    def close(self):
        self.browser.close()
        self.play.stop()

    def picture(self):
        image = Image.open(io.BytesIO(self.page.screenshot())).convert("RGB")
        return image.resize([round(side * self.shrink) for side in image.size])

    def real(self, point):
        """The model points at the picture. The screen may be larger."""
        return [value / self.shrink for value in point]

    def check(self, script, *args):
        """Ask a person if this part of the page is marked as risky."""
        what = self.page.evaluate(script + "?.closest('[data-ask]')?.dataset.ask", *args)
        if what and not self.approve(what):
            raise PermissionError(f"The person said no: do not {what}.")

    def run(self, action, values):
        """Do one action. Returns a picture for a screenshot, otherwise text."""
        if action == "screenshot":
            return self.picture()
        if action == "left_click":
            x, y = self.real(values["coordinate"])
            self.check("([x, y]) => document.elementFromPoint(x, y)", [x, y])
            self.page.mouse.click(x, y)
        elif action in ("type", "key"):
            # Enter or a space also presses the button that has the focus.
            self.check("() => document.activeElement")
            if action == "type":
                self.page.keyboard.type(values["text"])
            else:
                keys = "+".join(KEYS.get(key, key) for key in values["text"].split("+"))
                for _ in range(values.get("repeat", 1)):
                    self.page.keyboard.press(keys)
        elif action == "scroll":
            step = 100 * values["scroll_amount"]
            dx, dy = {"up": (0, -step), "down": (0, step), "left": (-step, 0), "right": (step, 0)}[values["scroll_direction"]]
            if "coordinate" in values:
                self.page.mouse.move(*self.real(values["coordinate"]))
            self.page.mouse.wheel(dx, dy)
        elif action == "wait":
            time.sleep(min(values["duration"], 5))
        else:
            raise ValueError(f"This screen has no action called {action}.")
        return "done"
