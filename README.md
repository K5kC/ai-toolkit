# ai-toolkit

Ready-to-use AI prompts, agents, and tools — by [@k5kc_](https://www.youtube.com/@k5kc_)

Grab copy-paste system prompts for ChatGPT, Claude, and Gemini. No setup, no fluff.

---

## What's Inside

| Folder | Description |
|---|---|
| [system-prompts/](system-prompts/) | Drop-in system prompts by use case, plus a template to write your own |
| [tools/](tools/) | Short, runnable code examples — one folder per topic |
| [claude-sutras/](claude-sutras/) | Code that goes with the Claude video series |
| [templates/](templates/) | Files to copy into your own project and fill in |

### All tools

**Language models**

| Tool | What you can do |
|---|---|
| [count-tokens](tools/count-tokens/) | Count the tokens in your text for Claude, ChatGPT and Gemini |
| [show-tokens](tools/show-tokens/) | See where a tokenizer cuts your text |
| [chat-history](tools/chat-history/) | See why a chat costs more with every turn |
| [sampling-playground](tools/sampling-playground/) | Turn temperature and top-p and watch the odds of the next word |
| [think-first](tools/think-first/) | Compare a quick answer, steps and thinking first |
| [check-finetune-data](tools/check-finetune-data/) | Find mistakes in your training file |
| [score-retrieval](tools/score-retrieval/) | Find the questions your RAG search gets wrong |
| [compare-chunking](tools/compare-chunking/) | See which way of cutting a document finds whole answers |
| [blind-test](tools/blind-test/) | Compare two models without knowing which answer is whose |
| [handle-refusals](tools/handle-refusals/) | Notice when Claude's API declines a request |
| [prompt-caching](claude-sutras/prompt-caching/) | Send a long text once and reuse it |
| [multimodality](claude-sutras/multimodality/) | Let Claude read a photo of a receipt |

**Agents**

| Tool | What you can do |
|---|---|
| [approve-tool-calls](tools/approve-tool-calls/) | Make your agent ask before it does something risky |
| [agent-memory](tools/agent-memory/) | Give your agent a memory that lasts longer than one chat |
| [score-agent](tools/score-agent/) | Run your agent many times and check what it really did |
| [mcp-starter](tools/mcp-starter/) | A small MCP server to copy and fill, an agent that uses it, and a sign-in example |
| [check-mcp-server](tools/check-mcp-server/) | See what an MCP server tells your model, and when it changes |
| [fake-claude-api](tools/fake-claude-api/) | Test an agent without a key or a bill |
| [use-a-screen](tools/use-a-screen/) | Watch a model fill in a form by looking and clicking |
| [protect-old-files](tools/protect-old-files/) | Stop Claude Code from changing old files |

**Speech, pictures and machine learning**

| Tool | What you can do |
|---|---|
| [speech-to-text](tools/speech-to-text/) | Turn speech into text, and see what noise does |
| [ask-a-picture](tools/ask-a-picture/) | Ask a small model about a picture |
| [first-model](tools/first-model/) | Train your first scikit-learn model, and see how much luck is in one score |
| [check-fairness](tools/check-fairness/) | See whether a model treats groups alike |
| [check-drift](tools/check-drift/) | See whether new data still looks like the training data |
| [explain-prediction](tools/explain-prediction/) | See why a model gave an answer, and what would change it |
| [gradient-descent](tools/gradient-descent/) | Change the learning rate and watch training |

**Deep learning** has its own repo:
[deep-learning-toolkit](https://github.com/K5kC/deep-learning-toolkit).

More coming: `agents/`, `workflows/`

---

## How to Use a System Prompt

1. Pick a prompt from [system-prompts/](system-prompts/)
2. Copy the text inside the code block
3. Paste it into your AI platform:
   - **ChatGPT** → Settings → Personalization → Custom Instructions
   - **Claude** → Project → Project Instructions
   - **Gemini** → Gems
4. Start chatting — the AI is already configured

---

## License

MIT — use freely, no credit required (but appreciated).

Follow for more: YouTube / TikTok / Instagram / X → **@k5kc_**
