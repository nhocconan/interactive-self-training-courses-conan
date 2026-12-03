#!/usr/bin/env python3
"""Bounded Agent Loop with Crash Injection, Resume & Idempotency Receipts (stdlib only)."""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).parent
STATE_FILE = ROOT / "state.json"
TICKETS_FILE = ROOT / "tickets.json"

TASKS = [
    {"id": "job-101", "title": "Fix timezone offset in export"},
    {"id": "job-102", "title": "Add tenant_id filter to search"},
    {"id": "job-103", "title": "Rotate expired webhook secret"},
    {"id": "job-104", "title": "Pin lockfile hashes in CI"},
    {"id": "job-105", "title": "Add retry backoff on HTTP 429"},
]
STEP_COST_USD = 0.04


def load_json(path: pathlib.Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save_json(path: pathlib.Path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def create_ticket_idempotent(op_key: str, title: str) -> dict:
    """Simulated external API that enforces idempotency_key."""
    tickets = load_json(TICKETS_FILE, [])
    for t in tickets:
        if t["idempotency_key"] == op_key:
            return {"status": "replayed", "ticket_id": t["ticket_id"]}
    ticket_id = f"TKT-{len(tickets) + 1:03d}"
    tickets.append({"ticket_id": ticket_id, "idempotency_key": op_key, "title": title})
    save_json(TICKETS_FILE, tickets)
    return {"status": "created", "ticket_id": ticket_id}


def run_loop(max_steps: int, max_cost: float, crash_at: int | None):
    state = load_json(STATE_FILE, {"step": 0, "cost_usd": 0.0, "receipts": {}, "done": False})
    for task in TASKS:
        op_key = f"run-v1:{task['id']}"
        if op_key in state["receipts"]:
            print(f"[skip] {task['id']} already has receipt {state['receipts'][op_key]}")
            continue
        if state["step"] >= max_steps or state["cost_usd"] + STEP_COST_USD > max_cost + 1e-9:
            print(f"[stop] Budget/step cap hit (step={state['step']}, cost=${state['cost_usd']:.2f})")
            save_json(STATE_FILE, state)
            sys.exit(2)

        state["step"] += 1
        state["cost_usd"] = round(state["cost_usd"] + STEP_COST_USD, 4)

        # Side effect happens FIRST
        res = create_ticket_idempotent(op_key, task["title"])
        print(f"[step {state['step']}] {task['id']} -> {res['status']} ({res['ticket_id']})")

        # Simulate crash AFTER external write, BEFORE saving local receipt!
        if crash_at is not None and state["step"] == crash_at:
            print(f"[CRASH] Process killed at step {crash_at} BEFORE local receipt persisted!")
            sys.exit(81)

        state["receipts"][op_key] = res["ticket_id"]
        save_json(STATE_FILE, state)

    state["done"] = True
    save_json(STATE_FILE, state)
    print(f"[done] Completed {len(state['receipts'])}/{len(TASKS)} tasks, cost=${state['cost_usd']:.2f}")


def verify():
    state = load_json(STATE_FILE, {})
    tickets = load_json(TICKETS_FILE, [])
    keys = [t["idempotency_key"] for t in tickets]
    assert state.get("done") is True, "Loop not marked done"
    assert len(tickets) == len(TASKS), f"Expected {len(TASKS)} tickets, got {len(tickets)}"
    assert len(keys) == len(set(keys)), "Duplicate tickets detected!"
    print(f"VERIFY OK: {len(tickets)}/{len(TASKS)} unique tickets, 0 duplicates, cost=${state['cost_usd']:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-steps", type=int, default=10)
    ap.add_argument("--max-cost", type=float, default=1.00)
    ap.add_argument("--crash-at", type=int, default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        verify()
    else:
        run_loop(args.max_steps, args.max_cost, args.crash_at)


if __name__ == "__main__":
    main()
