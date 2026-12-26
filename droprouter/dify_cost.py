import json

def main(body: str, model_id: str, input_tokens: int, output_tokens: int) -> dict:
    if min(input_tokens, output_tokens) < 0:
        raise ValueError("Token totals must be nonnegative")
    rows = json.loads(body)["data"]
    for row in rows:
        if row["id"] == model_id and row["kind"] == "text" and row["status"] == "live":
            rates = row["pricing"]
            cost = (input_tokens * rates["input_per_million"] +
                    output_tokens * rates["output_per_million"]) / 1_000_000
            return {"estimated_usd": round(cost, 8)}
    raise ValueError("Choose a live text model ID")
