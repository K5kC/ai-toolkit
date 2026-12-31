# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Two people, two chats and one memory. No model and no API key: uv run demo.py"""

import tempfile
from pathlib import Path

from memory import Memory

with tempfile.TemporaryDirectory() as folder:
    file = Path(folder) / "memory.db"

    print("First chat")
    memory = Memory(file)
    memory.remember("anna", "food", "Can't eat nuts", "2026-05-03")
    memory.remember("anna", "home city", "Lives in Berlin", "2026-05-03")
    memory.remember("ben", "food", "Loves nut cake", "2026-05-04")
    print(" ", memory.run_tool("anna", "remember", {"topic": "card", "fact": "4111 1111 1111 1111"}))

    print("\nWeeks later")
    memory = Memory(file)  # a new start, the same file
    memory.remember("anna", "home city", "Lives in Hamburg", "2026-06-09")
    # A model would make these calls. It adds topics that could help.
    for question, topics in (("Which cake would you suggest?", ["food", "allergy"]),
                             ("Where will you send my order?", ["address", "city"]),
                             ("What time is it?", [])):
        print(" ", question)
        answer = memory.run_tool("anna", "recall", {"question": question, "topics": topics})
        print("   ", answer.replace("\n", "\n    "))

    print("\nAnna: forget me")
    print("  notes deleted:", memory.forget("anna"))
    print("  left about Anna:", memory.everything("anna"))
    print("  left about Ben:", len(memory.everything("ben")))
