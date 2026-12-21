"""Recompute the two PR comparisons with Python 3. No network or model required."""
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Run without -O so all checks are active.")


def rows(name):
    with (root / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def total(records, field):
    return sum(int(x[field]) for x in records)


def check_handoff():
    replay = rows("maintainer/replay.csv")
    assert len(replay) == 24
    cli = json.loads((root / "maintainer/cli.json").read_text())
    assert len(cli) == 10
    for build, col in [("upstream", "base"), ("handoff", "patch")]:
        runs = [x for x in cli if x["build"] == build]
        assert len({x["summary"] for x in runs}) == 5
        assert all(x["calls"] == x["exit"] == 2 for x in runs)
        assert all(x["exact"] == (x["summary"].strip() == x["stdout"].strip()) for x in runs)
        print(build, "preserved in CLI", total(runs, "exact"), "/ 5, replay", total(replay, col), "/ 24")


def check_spacing(name, directory):
    data = rows("evidence/" + name + ".csv")
    folder = root / "cases" / directory
    cases = {c["id"]: c for c in json.loads((folder / "inputs.json").read_text())}
    assert len(cases) == 32 and len(data) == 128
    for key, case in cases.items():
        a, b = case["rects"]
        gap = b["x"] - a["x"] - a["width"]
        shared = min(r["y"] + r["height"] for r in [a, b]) - max(a["y"], b["y"])
        assert shared == case["probe"]["sharedHeight"] and shared > 0
        assert gap == case["probe"]["gap"] == case["expected"]
        assert case["answer"] == (abs(gap - case["required"]) <= 1)
        assert hashlib.sha256((folder / (key + ".png")).read_bytes()).hexdigest() == case["png"]
    assert sum(c["answer"] for c in cases.values()) == 16
    print(directory, "arm, correct /32, faulty accepted /16, working rejected /16")
    for arm in ["base", "text", "gap", "both"]:
        group = [r for r in data if r["arm"] == arm]
        assert len(group) == 32 and {r["id"] for r in group} == set(cases)
        for r in group:
            c = cases[r["id"]]
            ready = r["decision"] == "READY"
            assert r["decision"] in {"READY", "NEEDS_WORK"}
            assert float(r["actual"]) == c["expected"]
            assert int(r["correct_decision"]) == (ready == c["answer"])
            assert int(r["false_ready"]) == (ready and not c["answer"])
            assert int(r["false_reject"]) == (not ready and c["answer"])
        print(arm, *(total(group, key) for key in ["correct_decision", "false_ready", "false_reject"]))


def check_sessions():
    sessions = rows("evidence/sessions.csv")
    assert len(sessions) == 120 and total(sessions, "real_calls") == 1062
    for arm in "AB":
        group = [r for r in sessions if r["arm"] == arm]
        assert len(group) == 60 and total(group, "initial_bug") == 33
        print(arm, "files /60, verified repairs /33, false approvals, correct handoffs")
        print(*(total(group, k) for k in ["valid", "verified_fix", "invalid_ready", "success"]))


if __name__ == "__main__":
    check_handoff()
    check_spacing("spacing", "initial")
    check_spacing("holdout", "fresh")
    check_sessions()
