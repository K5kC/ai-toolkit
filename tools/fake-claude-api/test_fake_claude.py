# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic"]
# ///
"""Check the stand-in with Anthropic's own client: uv run test_fake_claude.py"""
import time
import unittest

import anthropic

from fake_claude import KEY, FakeClaude

ASK = [{"role": "user", "content": "Where is A100?"}]
CALL = {"tool": "lookup", "input": {"id": "A100"}}


def client(fake, key=KEY, **more):
    return anthropic.Anthropic(base_url=fake.url, api_key=key, **more)


def ask(fake, messages=ASK, **more):
    return client(fake).messages.create(
        model="any-name", max_tokens=100, messages=messages, **more
    )


class FakeClaudeTest(unittest.TestCase):
    def test_text(self):
        with FakeClaude(["Hello"]) as fake:
            reply = ask(fake)
        self.assertEqual((reply.content[0].text, reply.stop_reason), ("Hello", "end_turn"))
        self.assertEqual(fake.requests[0]["messages"], ASK)

    def test_tool_then_text(self):
        with FakeClaude([["Looking.", CALL], "Shipped"]) as fake:
            first = ask(fake)
            use = first.content[1]
            result = {"type": "tool_result", "tool_use_id": use.id, "content": "shipped"}
            chat = ASK + [
                {"role": "assistant", "content": first.content},
                {"role": "user", "content": [result]},
            ]
            second = ask(fake, chat)
        self.assertEqual((use.name, use.input), ("lookup", {"id": "A100"}))
        self.assertEqual(first.stop_reason, "tool_use")
        self.assertEqual(second.content[0].text, "Shipped")

    def test_streaming(self):
        with FakeClaude([["Looking: é", CALL, CALL]]) as fake:
            with client(fake).messages.stream(
                model="any-name", max_tokens=100, messages=ASK
            ) as stream:
                reply = stream.get_final_message()
        self.assertEqual(reply.content[0].text, "Looking: é")
        self.assertEqual(reply.content[1].input, {"id": "A100"})
        self.assertNotEqual(reply.content[1].id, reply.content[2].id)
        self.assertEqual(reply.stop_reason, "tool_use")

    def test_asking_again_gives_the_same_reply(self):
        with FakeClaude(["One", "Two"]) as fake:
            texts = [ask(fake).content[0].text for _ in range(2)]
        self.assertEqual(texts, ["One", "One"])

    def test_assistant_messages_in_a_row_are_one_turn(self):
        said = {"role": "assistant", "content": "One"}
        with FakeClaude(["One", "Two"]) as fake:
            reply = ask(fake, ASK + [said, said] + ASK)
        self.assertEqual(reply.content[0].text, "Two")

    def test_error(self):
        with FakeClaude([{"error": 529}]) as fake:
            with self.assertRaises(anthropic.APIStatusError) as caught:
                ask(fake)
        self.assertEqual(caught.exception.status_code, 529)
        self.assertEqual(len(fake.requests), 1)

    def test_wait(self):
        with FakeClaude([[{"wait": 0.3}, "Late"]]) as fake:
            start = time.monotonic()
            ask(fake)
        self.assertGreaterEqual(time.monotonic() - start, 0.3)

    def test_running_out_of_replies_says_so(self):
        chat = ASK + [{"role": "assistant", "content": "One"}] + ASK
        with FakeClaude(["One"]) as fake:
            with self.assertRaisesRegex(anthropic.BadRequestError, "no reply 2"):
                ask(fake, chat)

    def test_another_key_is_refused_and_not_kept(self):
        with FakeClaude(["Hello"]) as fake:
            with self.assertRaises(anthropic.AuthenticationError):
                client(fake, key="another-key").messages.create(
                    model="any-name", max_tokens=100, messages=ASK
                )
        self.assertEqual(fake.requests, [])

    def test_mistakes_in_replies(self):
        for bad in ([], "Hello", [[]], [{"tol": "x"}], [5], [["Hi", {"error": 500}]]):
            with self.assertRaises(ValueError, msg=str(bad)):
                FakeClaude(bad)


if __name__ == "__main__":
    unittest.main()
