# Score Retrieval

Find out which questions your RAG search gets wrong, before you blame the model.

If the right passage never reaches the prompt, no prompt change will fix the
answer. This compares what your search returned with what it should have found
and shows the passages it missed.

## Works With

Any search: vector, keyword or hybrid, from any provider. You export the
results, it does the scoring. No model and no API key, and nothing leaves your
machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/score-retrieval

uv run score.py sample.jsonl            # an invented shop with five questions
uv run score.py your-results.jsonl -k 5 # look at the top 5 results
```

Put one question on each line, with passage ids of your choice. List
`retrieved` in rank order, best first:

```json
{"question": "When is my money paid back?", "relevant": ["refunds"], "retrieved": ["returns", "refunds", "delivery"]}
```

Output for `sample.jsonl`:

```text
recall  precision  rr    question
1.00    0.33       1.00  How long do I have to return something?
1.00    0.33       0.50  When is my money paid back?
0.50    0.33       0.50  Can I get a refund on a sale kettle?  (missing: refunds)
0.00    0.00       0.00  Which filter fits the KT-410?  (missing: product code)

recall@3 0.62  precision@3 0.25  MRR@3 0.50
4 questions scored, 1 skipped (no relevant passage)
```

- **recall:** the share of the relevant passages that were found
- **precision:** the share of the top k that is relevant. With one relevant
  passage and k = 3, the best possible is 0.33
- **rr:** 1 divided by the position of the first relevant passage. MRR is its average

A question with an empty `relevant` list is skipped, because recall has no
meaning there. Test separately that your system says it does not know.

It scores the search, not the answers.

## Best For

- Comparing two chunk sizes, embedding models or search settings on the same questions
- Finding the questions to fix first
- Checking that a change did not make the search worse
