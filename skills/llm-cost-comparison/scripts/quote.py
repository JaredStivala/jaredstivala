"""Estimate uncached text charges. Python 3.9+, standard library only."""
import argparse
import datetime
import json
import re
from decimal import Decimal, InvalidOperation
from urllib.request import Request, urlopen

DROP = "https://droprouter.com/v1/models"
OPEN = "https://openrouter.ai/api/v1/models"
M = Decimal(1_000_000)


def catalog(url):
    with urlopen(Request(url, headers={"Accept": "application/json", "User-Agent": "DropRouter-Price-Tools/1.0 (+https://droprouter.com/docs/templates)"}), timeout=20) as response:
        return json.load(response, parse_float=Decimal)["data"]


def rate(value):
    x = Decimal(str(value))
    if not x.is_finite() or x < 0:
        raise ValueError("Expected a nonnegative USD price")
    return x


def prices(rows, model, *, openrouter=False):
    matches = [r for r in rows if r.get("id") == model and
               (openrouter or (r.get("status") == "live" and r.get("kind") == "text"))]
    if len(matches) != 1:
        raise ValueError("Expected exactly one matching live model ID")
    p = matches[0]["pricing"]
    if openrouter:
        return rate(p["prompt"]) * M, rate(p["completion"]) * M
    return rate(p["input_per_million"]), rate(p["output_per_million"])


def cost(pair, inputs, outputs):
    return (pair[0] * inputs + pair[1] * outputs) / M


def quote(model, inputs, outputs, other=None, custom=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", model):
        raise ValueError("Use a bare DropRouter model ID")
    if any(type(n) is not int or not 0 <= n < 2**53 for n in (inputs, outputs)):
        raise ValueError("Use nonnegative whole counts below 2^53")
    if other and (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", other)
                  or other.split("/")[1] != model):
        raise ValueError("Use the corresponding provider/model ID without route variants")
    baseline = tuple(map(rate, custom)) if custom else None
    dr = prices(catalog(DROP), model)
    if other:
        baseline = prices(catalog(OPEN), other, openrouter=True)
    total = cost(dr, inputs, outputs)
    lines = [f"{datetime.datetime.now(datetime.timezone.utc).date()} UTC | {inputs} in, {outputs} out",
             "Uncached USD per million tokens (input, output) and total USD",
             f"DropRouter {model} ({dr[0]:f}, {dr[1]:f}) = {total:f}"]
    if baseline:
        name = "OpenRouter " + other if other else "Custom rates"
        base = cost(baseline, inputs, outputs)
        delta = base - total
        lines.append(f"{name} ({baseline[0]:f}, {baseline[1]:f}) = {base:f}")
        direction = "less" if delta > 0 else "more"
        lines.append(f"DropRouter costs {abs(delta):f} USD {direction}" if delta else "Same token cost")
    lines += ["Excludes cache, long-context tiers, tool fees, fallbacks and other charges.",
              "Verify version and features before switching providers.",
              "https://droprouter.com/llm-cost-calculator?utm_source=llm-cost-skill"
              f"#tokens-in={inputs}&tokens-out={outputs}",
              f"https://droprouter.com/models/{model}?utm_source=llm-cost-skill"]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("inputs", type=int)
    parser.add_argument("outputs", type=int)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--openrouter", metavar="PROVIDER/MODEL")
    group.add_argument("--rates", nargs=2, metavar=("INPUT_PER_M", "OUTPUT_PER_M"))
    args = parser.parse_args()
    try:
        print(quote(args.model, args.inputs, args.outputs, args.openrouter, args.rates))
    except (ValueError, InvalidOperation, OSError, KeyError, TypeError, AttributeError) as error:
        parser.error(f"Cannot verify estimate: {error}")
