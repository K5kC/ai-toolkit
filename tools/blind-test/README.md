# Blind Test

Compare the answers of two models without knowing which is whose.

## Works With

Any two models. Paste their answers into a file, so you need no API key. Python 3.10 or
later, no packages.

## Run

```bash
cd tools/blind-test
python blind_test.py answers.example.json
```

The three example answers are invented. For a real test, collect 20 or more questions
from your own work and ask both models each one, with the same prompt.

```json
[{"question": "...", "claude": "...", "gpt": "..."}]
```

The script mixes the order, asks you to choose, and shows the names at the end. It also
says how easily luck alone could give your result. With 20 questions and no ties, 12 to 8
means very little. 15 to 5 is hard to explain by luck.

## Best For

- Choosing between two models, two prompts or two settings
- Checking whether "the new one is better" is true for your own work

If you can guess the model from its style, let somebody else choose.
