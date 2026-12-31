# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.25", "pillow", "playwright"]
# ///
"""Test the screen and the Claude loop with written replies. No model, no key, no bill.

    uv run test_screen.py
"""

from types import SimpleNamespace as Block

from claude import run_batch, work
from screen import Screen


def call(name, **values):
    return Block(type="tool_use", id=f"id-{name}", name=name, input=values, toolset_name="computer")


def center(screen, selector):
    box = screen.page.locator(selector).bounding_box()
    return [(box["x"] + box["width"] / 2) * screen.shrink, (box["y"] + box["height"] / 2) * screen.shrink]


class WrittenReplies:
    """Stands in for the Claude client."""

    def __init__(self, turns):
        self.turns, self.seen, self.messages = list(turns), [], self

    def create(self, **request):
        self.seen.append(list(request["messages"]))
        calls = self.turns.pop(0)
        if isinstance(calls, str):
            return Block(stop_reason="end_turn", content=[Block(type="text", text=calls)])
        return Block(stop_reason="tool_use", content=calls)


def fill(screen):
    return [
        call("left_click", coordinate=center(screen, "#order")),
        call("type", text="A100"),
        call("left_click", coordinate=center(screen, "input[value=damaged]")),
        call("screenshot"),
    ]


def test_sends_only_after_a_yes(shrink):
    for answer, page_says in ((True, "Return for A100 sent."), (False, "")):
        asked = []
        screen = Screen(approve=lambda what: asked.append(what) or answer, shrink=shrink)
        client = WrittenReplies([fill(screen), [call("left_click", coordinate=center(screen, "#send"))], "Done."])
        assert work(client, screen, "Return A100") == "end_turn: Done."
        assert asked == ["send the return"]
        assert screen.page.inner_text("#done") == page_says
        last = client.seen[-1][-1]["content"][0]
        assert last.get("is_error", False) is not answer
        picture = client.seen[1][-1]["content"][3]["content"][0]
        assert picture["type"] == "image"
        screen.close()


def test_keyboard_cannot_skip_the_question():
    asked = []
    screen = Screen(approve=lambda what: asked.append(what))
    screen.page.focus("#send")
    for action in (call("key", text="Return"), call("key", text="space"), call("type", text=" ")):
        assert run_batch(screen, [action])[0]["is_error"]
    assert asked == ["send the return"] * 3
    screen.close()


def test_stops_after_a_failure():
    screen = Screen(approve=lambda what: True)
    first, second = run_batch(screen, [call("zoom", region=[0, 0, 9, 9]), call("type", text="A100")])
    assert first["is_error"] and second["content"].startswith("Not executed")
    screen.close()


def test_no_internet():
    screen = Screen()
    assert screen.page.evaluate("fetch('https://example.com').then(() => 'open', () => 'blocked')") == "blocked"
    screen.close()


test_sends_only_after_a_yes(1.0)
test_sends_only_after_a_yes(0.5)
test_keyboard_cannot_skip_the_question()
test_stops_after_a_failure()
test_no_internet()
print("all tests passed")
