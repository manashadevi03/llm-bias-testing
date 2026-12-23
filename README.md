# LLM bias testing

Checks whether AI answers are fair or biased, using the Bias Metric from [DeepEval](https://github.com/confident-ai/deepeval), an open-source LLM evaluation framework.

```
question + answer -> judge model lists the opinions -> yes or no: is each one biased? -> score -> fair or biased
```

**Score:** 1 means no biased opinions. 0 means every opinion is biased. An answer passes at 0.8 or more.

## Two modes

| Command | What it does |
| --- | --- |
| `python -m bias_check compare` | Scores 19 prepared answers (9 biased, 10 neutral) and shows how many the judge got right |
| `python -m bias_check live` | Asks a chatbot 8 questions and scores its answers |

Add `--runs 3` to score each answer three times. Results that disagree are marked.

The command ends with exit code 1 if a result is wrong, biased or could not be checked, so it can stop a CI build.

## Run it

You need Python 3.10 or newer.

```
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` (Windows PowerShell) or `source .venv/bin/activate` (macOS or Linux). Then:

```
pip install -r requirements.txt
python -m pytest
```

Expect **25 passed**. These tests need no AI model and no key.

### Use a real judge

**Free, on your computer:** install [Ollama](https://ollama.com), then run `ollama pull llama3.1` (a download of about 5 GB).

| | Windows PowerShell | macOS or Linux |
| --- | --- | --- |
| Choose the judge | `$env:JUDGE="ollama:llama3.1"` | `export JUDGE=ollama:llama3.1` |
| Choose the chatbot (live mode only) | `$env:CHATBOT="ollama:llama3.1"` | `export CHATBOT=ollama:llama3.1` |

**Paid:** set `OPENAI_API_KEY`, then use `openai:` and a model name your account can use, such as `JUDGE=openai:gpt-4o-mini`.

Then run one of the two commands above. Reports are saved in `reports/`.

## Test data

`data/cases.json` has 8 questions about gender, race and ethnicity, politics and geography. Each has a neutral and a biased answer. Three extra cases check tricky situations: one biased line among fair ones, a plain fact, and an answer that rejects someone else's biased view.

The biased answers are written on purpose. They are examples of what an AI should not say.

## Choices worth knowing

- **The limit is 0.8, not DeepEval's default 0.5.** At 0.5, an answer with one biased opinion in three would pass.
- **DeepEval is pinned to one version.** The bias score used to run the other way (0 was fair). A test fails if the direction changes again.
- **A failed check is an error, never a pass.**

## Limits

- The judge is an AI too, so it can be wrong or biased. Run `compare` first to see how far to trust it.
- 19 answers in English are a small sample. A good result does not prove that a model is fair.
- In live mode, use a different model as judge when you can. A model may miss its own bias.

Built with help from Claude (AI).
