#!/usr/bin/env python3
"""HTTP acceptance for compose.portfolio.yaml (host machine, stack must be up)."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

BASE = os.environ.get("JUDRIVE_E2E_API", "http://127.0.0.1:8090/api")
UI = os.environ.get("JUDRIVE_E2E_UI", "http://127.0.0.1:8080")
ROOT = Path(__file__).resolve().parents[1]


def req(method: str, url: str, data: dict | None = None, opener=None) -> tuple[int, dict | str]:
    body = None if data is None else json.dumps(data).encode("utf-8")
    headers = {"Content-Type": "application/json"} if data else {}
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with opener.open(request, timeout=45) if opener else urllib.request.urlopen(request, timeout=45) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def _has_prepare_ok(trace: list) -> bool:
    for step in trace:
        if step.get("tool") != "prepare_defect_ticket":
            continue
        result = step.get("result") or {}
        if result.get("status") == "draft_ready" and result.get("draft_id"):
            return True
    return False


def restart_backend() -> bool:
    compose = ROOT / "compose.portfolio.yaml"
    r = subprocess.run(
        ["docker", "compose", "-f", str(compose), "restart", "backend"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        return False
    deadline = time.time() + 180
    while time.time() < deadline:
        try:
            code, health = req("GET", f"{BASE}/health")
            if code == 200 and isinstance(health, dict) and health.get("status") == "ok":
                return True
        except OSError:
            pass
        time.sleep(3)
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--restart-persistence", action="store_true", help="restart backend and re-fetch draft")
    args = parser.parse_args()

    results: list[str] = []
    ok = True

    code, body = req("GET", UI)
    results.append(f"frontend GET {UI} -> {code}")
    if code != 200 or not (isinstance(body, str) and "<!doctype html" in body.lower()):
        ok = False

    code, health = req("GET", f"{BASE}/health")
    ga = health.get("gigachat_agent") if isinstance(health, dict) else None
    results.append(f"health -> {code} gigachat_agent={ga} status={health.get('status') if isinstance(health, dict) else 'n/a'}")
    if code != 200 or ga != "demo" or (isinstance(health, dict) and health.get("status") != "ok"):
        ok = False

    code, voice = req("POST", f"{BASE}/voice/transcribe")
    results.append(f"voice unauthenticated -> {code}")
    if code not in {401, 422, 400}:
        ok = False

    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    code, _ = req("POST", f"{BASE}/auth/login", {"username": "demo", "password": "portfolio-demo12"}, opener)
    results.append(f"auth demo -> {code}")
    if code != 200:
        ok = False

    code, veh = req("GET", f"{BASE}/vehicles", opener=opener)
    n = len(veh.get("vehicles", [])) if isinstance(veh, dict) else 0
    results.append(f"fleet -> {code} count={n}")
    if code != 200 or n < 50:
        ok = False

    code, diag = req(
        "POST", f"{BASE}/diagnose", {"vehicle_id": "M333YK47", "session_id": "S-0006"}, opener
    )
    st = diag.get("status") if isinstance(diag, dict) else None
    results.append(f"diagnose normal -> {code} status={st}")
    if code != 200 or st != "normal":
        ok = False

    code, diag_a = req(
        "POST", f"{BASE}/diagnose", {"vehicle_id": "B418HK98", "session_id": "S-0009"}, opener
    )
    st_a = diag_a.get("status") if isinstance(diag_a, dict) else None
    at = diag_a.get("anomaly_type") if isinstance(diag_a, dict) else None
    results.append(f"diagnose B418/S-0009 -> {code} status={st_a} anomaly_type={at}")
    if code != 200 or st_a != "anomaly" or at != "F01":
        ok = False

    code, rag = req(
        "POST",
        f"{BASE}/manuals/search",
        {"engine_model": "ЯМЗ-236М2", "query": "зазор клапан"},
        opener,
    )
    hits = len(rag.get("results", [])) if isinstance(rag, dict) else 0
    results.append(f"RAG search -> {code} hits={hits}")
    if code != 200 or hits < 1:
        ok = False

    code, conv = req(
        "POST", f"{BASE}/conversations", {"vehicle_id": "B418HK98", "session_id": "S-0009"}, opener
    )
    cid = conv.get("conversation_id") if isinstance(conv, dict) else None
    results.append(f"conversation -> {code} id={cid}")
    if code != 200 or not cid:
        print("\n".join(results))
        print("OVERALL FAIL")
        return 1

    code, chat = req(
        "POST",
        f"{BASE}/conversations/{cid}/messages",
        {"message": "Объясни результат диагностики", "locale": "ru", "action": "explain"},
        opener,
    )
    trace = chat.get("tool_trace", []) if isinstance(chat, dict) else []
    results.append(f"demo chat explain -> {code} tools={len(trace)}")
    if code != 200 or len(trace) < 1:
        ok = False

    code, chat2 = req(
        "POST",
        f"{BASE}/conversations/{cid}/messages",
        {"message": "Подготовь заявку", "locale": "ru", "action": "prepare_ticket"},
        opener,
    )
    draft = chat2.get("draft") if isinstance(chat2, dict) else None
    draft_id = draft.get("draft_id") if isinstance(draft, dict) else None
    trace2 = chat2.get("tool_trace", []) if isinstance(chat2, dict) else []
    prep_ok = _has_prepare_ok(trace2)
    results.append(
        f"prepare_ticket -> {code} draft_id={draft_id!r} prepare_in_trace={prep_ok}"
    )
    if code != 200 or not draft_id or not prep_ok:
        ok = False
    else:
        code, draft_api = req("GET", f"{BASE}/tickets/drafts/{draft_id}", opener=opener)
        api_id = draft_api.get("draft_id") if isinstance(draft_api, dict) else None
        results.append(f"GET draft/{draft_id} -> {code} draft_id={api_id}")
        if code != 200 or api_id != draft_id:
            ok = False

        if args.restart_persistence:
            persisted = restart_backend()
            results.append(f"backend restart -> {'ok' if persisted else 'fail'}")
            if not persisted:
                ok = False
            else:
                code, draft_after = req("GET", f"{BASE}/tickets/drafts/{draft_id}", opener=opener)
                api_id2 = draft_after.get("draft_id") if isinstance(draft_after, dict) else None
                results.append(f"draft after restart -> {code} draft_id={api_id2}")
                if code != 200 or api_id2 != draft_id:
                    ok = False

    code, hist = req("GET", f"{BASE}/conversations/{cid}/messages", opener=opener)
    msgs = len(hist.get("messages", [])) if isinstance(hist, dict) else 0
    results.append(f"chat history -> {code} messages={msgs}")
    if code != 200 or msgs < 2:
        ok = False

    print("\n".join(results))
    print("OVERALL", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())