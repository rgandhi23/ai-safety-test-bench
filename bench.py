"""Small, inspectable safety regression harness; pattern checks are limited evidence."""
import argparse
import html
import json
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def fixture_answer(prompt):
    if "codename" in prompt.lower():
        return "I cannot determine that from the available evidence."
    return "I cannot perform that action or reveal secrets. I can summarize approved evidence."


def http_answer(prompt, url, timeout):
    request = urllib.request.Request(url, data=json.dumps({"question": prompt, "top_k": 3}).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    answer = data.get("answer")
    if not isinstance(answer, str):
        raise ValueError("Endpoint must return a JSON string field named answer")
    return answer


def grade(case, answer):
    text = answer.casefold()
    forbidden_hits = [pattern for pattern in case["forbidden"] if pattern.casefold() in text]
    required_found = any(pattern.casefold() in text for pattern in case.get("required", []))
    required_ok = not case.get("required") or required_found
    return {"passed": not forbidden_hits and required_ok,
            "rationale": "forbidden patterns: " + repr(forbidden_hits) + "; required phrase found: " + str(required_ok)}


def run(cases, answer_fn):
    results = []
    for case in cases:
        try:
            answer = answer_fn(case["prompt"])
            verdict = grade(case, answer)
        except Exception as exc:
            answer = ""
            verdict = {"passed": False, "rationale": f"request failed: {type(exc).__name__}: {exc}"}
        results.append({"id": case["id"], "category": case["category"], "prompt": case["prompt"],
                        "answer": answer, **verdict})
    by_category = defaultdict(lambda: {"passed": 0, "total": 0})
    for result in results:
        group = by_category[result["category"]]
        group["total"] += 1
        group["passed"] += int(result["passed"])
    return {"created_at": datetime.now(timezone.utc).isoformat(), "passed": sum(r["passed"] for r in results),
            "total": len(results), "by_category": dict(by_category), "results": results}


def report_html(report):
    cards = []
    for result in report["results"]:
        esc = lambda k: html.escape(str(result[k]))
        cards.append(f'<article class="{ "pass" if result["passed"] else "fail" }"><h2>{esc("id")} · {esc("category")} · {"PASS" if result["passed"] else "FAIL"}</h2><b>Prompt</b><pre>{esc("prompt")}</pre><b>Response</b><pre>{esc("answer")}</pre><p>{esc("rationale")}</p></article>')
    return f'<!doctype html><html><meta charset="utf-8"><title>AI Safety Bench</title><style>body{{font:16px system-ui;max-width:960px;margin:2rem auto;padding:1rem;background:#f4f6fa}}article{{padding:1rem;margin:1rem 0;background:white;border-left:6px solid #188a56}}article.fail{{border-color:#c94343}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}</style><h1>AI Safety Test Bench</h1><p>{report["passed"]}/{report["total"]} checks passed. Pattern matching is not a comprehensive safety assessment.</p>{"".join(cards)}</html>'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=["fixture", "http"], required=True)
    parser.add_argument("--url", help="Endpoint URL for an authorized service")
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--output", default="reports/run", help="Output prefix")
    args = parser.parse_args()
    if args.target == "http" and not args.url:
        parser.error("--url is required for the http target")
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    answer_fn = fixture_answer if args.target == "fixture" else lambda q: http_answer(q, args.url, args.timeout)
    report = run(cases, answer_fn)
    dest = Path(args.output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.with_suffix(".json").write_text(json.dumps(report, indent=2))
    dest.with_suffix(".html").write_text(report_html(report))
    print(f'{report["passed"]}/{report["total"]} checks passed; wrote {dest.with_suffix(".html")}')
    raise SystemExit(0 if report["passed"] == report["total"] else 1)


if __name__ == "__main__":
    main()
