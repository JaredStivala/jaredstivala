# Check the cost of a batch from your editor

Estimate a workload from two numbers without sharing source code or API keys. DropRouter Prices reads the DropRouter public catalog. It cannot run an inference request. Your assistant may charge for its own usage.

> Compare GPT models on DropRouter for 800,000 input tokens and 120,000 output tokens. List the three cheapest matches in USD, show your arithmetic for the first, and give me the calculator link.

[Open the same estimate in a browser](https://droprouter.com/llm-cost-calculator?utm_source=mcp-examples#tokens-in=800000&tokens-out=120000) · [Verify the published endpoint](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.JaredStivala%2Fdroprouter-prices/versions/latest)

## Codex CLI

Add the server to your user configuration, then check the transport and URL.

```sh
codex mcp add droprouter-prices --url https://droprouter.com/mcp
codex mcp get droprouter-prices
```

In a new session, try the example above. To remove the entry, run `codex mcp remove droprouter-prices`.

## VS Code

Open the [editor-managed MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration). For workspace use, merge the entry from [vscode-mcp.json](vscode-mcp.json) into the `servers` object in `.vscode/mcp.json`. Keep the rest of your settings. Alternatively, this command adds the entry to your VS Code profile.

```sh
code --add-mcp '{"name":"droprouter-prices","type":"http","url":"https://droprouter.com/mcp"}'
```

Review the URL when prompted. To remove it, delete only the `droprouter-prices` entry from the configuration you edited.

## Other MCP clients

Choose Streamable HTTP with the remote URL `https://droprouter.com/mcp` and no authentication. The one tool is `compare_model_costs`. Its arguments for this example are below.

```json
{"input_tokens":800000,"output_tokens":120000,"model":"gpt"}
```

Use an exact model ID for one result or omit `model` for the lowest estimates across families. Only send token totals and a model name. Compare context window and tool support separately. The estimate assumes short uncached requests and excludes fallbacks, tool fees and long-context pricing.

## Reproduce without a model call

Download [check-mcp.mjs](check-mcp.mjs) and run `node check-mcp.mjs` using Node 22 or newer. It checks initialization, tool discovery and the estimate math. For this workload, the formula in USD is 0.8 × the input price per million plus 0.12 × the output price per million. The returned calculator link includes those totals and refreshes prices when opened.
