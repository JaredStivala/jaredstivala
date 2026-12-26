"""Compare public DropRouter text rates. Python 3, standard library only."""
import argparse
import csv
import json
import math
import sys
from urllib.request import Request, urlopen


def compare(models, inputs, outputs, part):
    if min(inputs, outputs) < 0:
        raise ValueError("Use nonnegative token counts.")
    for model in models:
        if model.get("kind") != "text" or model.get("status") != "live":
            continue
        name = model["id"]
        if not name or not name[0].isalnum() or part.lower() not in name.lower():
            continue
        rates = model.get("pricing") or {}
        a, b = rates.get("input_per_million"), rates.get("output_per_million")
        if all(isinstance(n, (int, float)) and math.isfinite(n) and n >= 0 for n in (a, b)):
            yield (inputs*a + outputs*b)/1e6, name, a, b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=int)
    parser.add_argument("outputs", type=int)
    parser.add_argument("--model", default="", help="Substring of the model ID")
    parser.add_argument("--file", help="Use a local /v1/models JSON response offline")
    args = parser.parse_args()
    if min(args.inputs, args.outputs) < 0:
        parser.error("Use nonnegative token counts.")
    url = "https://droprouter.com/v1/models"
    with (open(args.file, "rb") if args.file else urlopen(Request(url, headers={"Accept":"application/json", "User-Agent":"DropRouter-Price-Tools/1.0 (+https://droprouter.com/docs/templates)"}), timeout=30)) as response:
        data = json.load(response)["data"]
    rows = sorted(compare(data, args.inputs, args.outputs, args.model))
    if not rows:
        parser.error("No matching live text models.")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["estimated_usd", "model", "input_per_million", "output_per_million"])
    for cost, name, a, b in rows:
        out.writerow([format(cost, ".10g"), name, a, b])
    print("Recalculate with current rates at https://droprouter.com/llm-cost-calculator?utm_source=csv-tool"
          f"#tokens-in={args.inputs}&tokens-out={args.outputs}", file=sys.stderr)


if __name__ == "__main__":
    main()
