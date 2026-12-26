# Compare model costs before running a workload

[Open the notebook in Colab](https://colab.research.google.com/github/JaredStivala/jaredstivala/blob/droprouter-tools/droprouter/DropRouter.ipynb) · [Try the calculator](https://droprouter.com/llm-cost-calculator?utm_source=github-tools#tokens-in=800000&tokens-out=120000) · [Check model capabilities](https://droprouter.com/models?utm_source=github-tools)

These examples use [DropRouter’s price feed](https://droprouter.com/v1/models). All comparisons are free. Only the optional second request in the Postman collection uses a key and spends credit.

## Compare OpenRouter or your own rates

[See the agent skill](llm-cost-comparison/SKILL.md) or use its Python 3 script directly. This example prices 10,000 requests averaging 800 input and 120 output tokens. The two public catalogs use different units. The script converts both to USD per million tokens and calculates the difference locally.

```sh
python3 llm-cost-comparison/scripts/quote.py gpt-5-mini 8000000 1200000 --openrouter openai/gpt-5-mini
```

For a contracted rate, replace the last two arguments with `--rates 0.25 2.00` and substitute your USD rates per million input and output tokens. Check versions and capabilities separately. [Reprice the example](https://droprouter.com/llm-cost-calculator?utm_source=github-comparison#tokens-in=8000000&tokens-out=1200000).

To use this in a compatible agent, review the [source](llm-cost-comparison/scripts/quote.py), then install the comparison skill from this directory.

```sh
npx skills add https://github.com/JaredStivala/jaredstivala/tree/droprouter-tools/droprouter/llm-cost-comparison
```

Ask “Compare gpt-5-mini on DropRouter and openai/gpt-5-mini on OpenRouter for 8 million input and 1.2 million output tokens.” The skill needs no API key and leaves the active provider unchanged.

## Check the budget in your editor

[Connect Codex or VS Code](price-client.md) to the read-only price tool. Compare models by family, then open the same workload in the browser.

## Compare models in Google Sheets

1. Open **Extensions → Apps Script**. Paste [Prices.gs](Prices.gs) into a new script and save.
2. In an empty part of the sheet, enter `=DROPROUTER_COST(800000,120000,"gpt")`. Omit the last argument to compare all listed text models.
3. Leave four columns and enough rows free. The function fetches the public catalog and sorts the results by total USD. Refer to token-count cells to recalculate when they change. Sheets can cache results.

## Export prices from the terminal

Download [compare.py](compare.py) and use Python 3. A CSV goes to standard output and a calculator link goes to standard error.

```sh
python3 compare.py 800000 120000 --model gpt > estimates.csv
```

To reproduce a comparison later, save the JSON response from the price feed. Pass `--file prices.json` for offline use.

## Use a workflow or API client

- **[n8n](DropRouter.n8n.json)** · Import the workflow JSON from a file. Adjust the two token totals in Compare token costs and execute manually.
- **[Node-RED](DropRouter.Node-RED.json)** · Import as a new flow, deploy and open Debug. Edit the monthly token counts and budget in the Inject node and click Inject. The ten cheapest matching rates appear in Debug. The flow was tested in Node-RED 5.0.12 with the live price catalog.
- **[Postman price comparison](DropRouter-cost.postman_collection.json)** · Set the collection variables `inputTokens` and `outputTokens`, send the public GET request and open Visualize for ten low-cost options. Newman prints the results in its console.
- **[Postman](DropRouter.postman_collection.json)** · Import the collection. Use the first GET request to browse prices. For paid chat, store DROPROUTER_API_KEY in a private environment. Never put it in a shared collection.
- **[Crawl4AI](Crawl4AI.md)** · Scale token counts from a sample extraction to a full crawl and compare estimated costs. The worked example uses mock counters and makes no model calls.
- **[Dify](dify_cost.py)** · Add an HTTP Request node for the public catalog, then a Python Code node. Map the response string to body, pass model_id and integer input_tokens and output_tokens, and declare estimated_usd as a Number.
- **[MCP](https://droprouter.com/docs/templates?utm_source=github-tools#mcp)** · Connect a remote Streamable HTTP client to `https://droprouter.com/mcp` without a key. Ask compare_model_costs to price a workload using input_tokens and output_tokens. Run [check-mcp.mjs](check-mcp.mjs) with Node.js 22 or newer to test the public connection, list tools and check the math on a sample workload.

## Read the estimate

For 800,000 input and 120,000 output tokens, multiply the input rate by 0.8 and the output rate by 0.12, then add. The estimates use ordinary uncached text rates. Long prompts, caching, tools and fallback routes can change the bill. Check the model’s context window and tool support before choosing it.

Published by the DropRouter operator with AI assistance. Prices are for requests routed through DropRouter, a prepaid commercial service that forwards model requests to third-party suppliers. The comparisons fetch only public price data. Keep prompts and credentials out of them.
