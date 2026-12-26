# Estimate a Crawl4AI extraction budget

After a representative crawl, use the token counts reported by [Crawl4AI’s LLMExtractionStrategy](https://docs.crawl4ai.com/extraction/llm-strategies/) to project the cost of a larger batch. This example reads two counters locally. Opening the resulting [DropRouter calculator](https://droprouter.com/llm-cost-calculator?utm_source=crawl4ai) link lets you compare listed text rates without sending page URLs, extracted content or keys. The original extraction can incur charges with your model provider.

## Project the next batch

Use a fresh strategy for your sample. Wait for the sample to finish before reading its cumulative totals. Count the pages that contributed usage, including any retries in the token totals. Check that your provider reports both token counts. Missing or partial usage can skew the result.

```python
def extraction_budget(usage, sample_pages, target_pages):
    """Scale a representative sample to the target page count."""
    counts = (usage.prompt_tokens, usage.completion_tokens)
    if any(type(n) is not int or n < 1 for n in (sample_pages, target_pages)):
        raise ValueError("Page counts must be positive integers.")
    if any(type(n) is not int or n < 0 for n in counts) or not sum(counts):
        raise ValueError("Check the provider's token usage before estimating.")

    # Round each projected token count up to a whole token.
    inputs, outputs = (
        (n * target_pages + sample_pages - 1) // sample_pages for n in counts
    )
    url = ("https://droprouter.com/llm-cost-calculator?utm_source=crawl4ai"
           f"#tokens-in={inputs}&tokens-out={outputs}")
    return inputs, outputs, url
```

After the crawl, replace `llm_strategy` with the name of your strategy and adjust both page counts.

```python
inputs, outputs, url = extraction_budget(
    llm_strategy.total_usage, sample_pages=20, target_pages=1000
)
print(f"{inputs:,} input tokens and {outputs:,} output tokens")
print(url)
```

## Try it without crawling

```python
from types import SimpleNamespace

sample = SimpleNamespace(prompt_tokens=16000, completion_tokens=2400)
inputs, outputs, url = extraction_budget(sample, 20, 1000)
assert (inputs, outputs) == (800000, 120000)
print(url)
```

For that [1,000-page example](https://droprouter.com/llm-cost-calculator?utm_source=crawl4ai#tokens-in=800000&tokens-out=120000), hypothetical rates of $2 per million input tokens and $8 per million output tokens give **$2.56**. To export current estimates as CSV, download [compare.py](compare.py) and run:

```sh
python3 compare.py 800000 120000 > crawl-estimates.csv
```

Repeat the calculation for short pages and long documents separately when the mix varies. Tokenizers, chunk overlap, output lengths, caching and retries can change real costs. The model comparison holds token counts fixed and excludes browser and proxy charges.
