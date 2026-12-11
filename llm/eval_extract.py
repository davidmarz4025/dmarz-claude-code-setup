"""Field-level evaluation harness for the extractor.

Engineering hygiene for AI work: a repeatable check that scores extraction against
expected output so prompt/model changes can be regression-tested, not eyeballed.
"""
import json

from extract_workorder import extract


def _norm(items):
    return sorted(
        (str(i.get("part_number", "")).replace("-", "").replace(" ", "").lower(),
         float(i.get("quantity", 0)))
        for i in items
    )


def main():
    with open("cases.json") as fh:
        cases = json.load(fh)
    passed = 0
    for case in cases:
        got = extract(case["document"])
        exp = case["expected"]
        ok = (
            got.get("car_number") == exp["car_number"]
            and _norm(got.get("line_items", [])) == _norm(exp["line_items"])
        )
        passed += ok
        print(("PASS" if ok else "FAIL"), "-", case["name"])
    print(f"\n{passed}/{len(cases)} cases passed")


if __name__ == "__main__":
    main()
