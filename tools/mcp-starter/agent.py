# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1", "transformers==5.27.1", "torch==2.16.0", "jinja2"]
# ///
"""A small AI agent: a local model that uses the tools of two MCP servers.

    uv run agent.py "Has order B200 been sent yet?"
"""

import asyncio
import json
import re
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import Client, StdioServerParameters

HERE = Path(__file__).parent
SERVERS = ["server.py", "parcels.py"]
SAFE = {"get_order_status"}  # may run without asking you
MAX_ROUNDS = 5
RULES = (
    "You help customers of a shop. Look things up with the tools. "
    "Never guess about an order."
)


def load_model():
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = "Qwen/Qwen3-0.6B"
    tokenizer = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name)

    def ask(messages, tools):
        prompt = tokenizer.apply_chat_template(
            messages, tools=tools, add_generation_prompt=True,
            enable_thinking=False, return_tensors="pt", return_dict=True,
        )
        out = model.generate(**prompt, max_new_tokens=200, do_sample=False)
        new = out[0][prompt["input_ids"].shape[1]:]
        return tokenizer.decode(new, skip_special_tokens=True).strip()

    return ask


def wanted_calls(reply):
    """Qwen writes each tool call as JSON between two tags."""
    found = re.findall(r"<tool_call>(.*?)</tool_call>", reply, re.S)
    return [json.loads(call) for call in found]


def allowed(name, arguments):
    if name in SAFE:
        return True
    return input(f"  Run {name} {arguments}? [y/N] ").strip().lower() == "y"


async def main(question):
    ask = load_model()
    async with AsyncExitStack() as stack:
        # 1. One client per server. Remember which client has which tool.
        owner, tools = {}, []
        for file in SERVERS:
            server = StdioServerParameters(
                command="uv", args=["run", "--quiet", str(HERE / file)]
            )
            client = await stack.enter_async_context(Client(server))
            for tool in (await client.list_tools()).tools:
                if tool.name in owner:
                    sys.exit(f"Two servers have a tool called {tool.name}.")
                owner[tool.name] = client
                # 2. Rewrite the tool in the form the model expects.
                tools.append({"type": "function", "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                }})
        print("tools:", ", ".join(owner))

        # 3. Ask, run what the model wants, show it the result, ask again.
        messages = [
            {"role": "system", "content": RULES},
            {"role": "user", "content": question},
        ]
        for _ in range(MAX_ROUNDS):
            reply = ask(messages, tools)
            calls = wanted_calls(reply)
            if not calls:
                print("answer:", reply)
                return
            messages.append({"role": "assistant", "content": reply})
            for call in calls:
                name, arguments = call["name"], call["arguments"]
                print("model wants:", name, arguments)
                if name not in owner:
                    text = f"There is no tool called {name}."
                elif not allowed(name, arguments):
                    text = "The person said no. Nothing was changed."
                else:
                    result = await owner[name].call_tool(name, arguments)
                    text = "\n".join(
                        part.text for part in result.content if part.type == "text"
                    )
                print("  result:", text)
                messages.append({"role": "tool", "content": text})
        print("Stopped: too many rounds.")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Has order B200 been sent yet?"))
