#!/usr/bin/env python3
"""HTTP smoke for compose.portfolio.yaml (run on host while stack is up)."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from http.cookiejar import CookieJar

BASE = "http://127.0.0.1:8090/api"
UI = "http://127.0.0.1:8080"


def req(method: str, url: str, data: dict | None = None, opener=None) -> tuple[int, dict | str]:
    body = None if data is None else json.dumps(data).encode("utf-8")
    headers = {"Content-Type": "application/json"} if data else {}
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with opener.open(request, timeout=30) if opener else urllib.request.urlopen(request, timeout=30) as resp:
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


def main() -> int:
    results: list[str] = []
    ok = True

    code, body = req("GET", UI)
    results.append(f"frontend GET {UI} -> {code}")
    if code != 200 or (isinstance(body, str) and "<!doctype html" not in body.lower()):
        ok = False

    code, health = req("GET", f"{BASE}/health")
    ga = health.get("gigachat_agent") if isinstance(health, dict) else None
    results.append(f"health -> {code} gigachat_agent={ga} status={health.get('status') if isinstance(health, dict) else 'n/a'}")
    if code != 200 or ga != "demo":
        ok = False

    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    code, _ = req("POST", f"{BASE}/auth/login", {"username": "demo", "password": "portfolio-demo12"}, opener)
    results.append(f"auth demo -> {code}")
    if code != 200:
        ok = False

    code, veh = req("GET", f"{BASE}/vehicles", opener=opener)
    n = len(veh.get("vehicles", [])) if isinstance(veh, dict) else 0
    results.append(f"vehicles -> {code} count={n}")
    if code != 200 or n < 50:
        ok = False

    code, diag = req(
        "POST", f"{BASE}/diagnose", {"vehicle_id": "M333YK47", "session_id": "S-0006"}, opener
    )
    st = diag.get("status") if isinstance(diag, dict) else None
    results.append(f"diagnose normal pair -> {code} status={st}")
    if code != 200 or st != "normal":
        ok = False

    code, rag = req(
        "POST",
        f"{BASE}/manuals/search",
        {"engine_model": "ЯМЗ-236М2", "query": "зазор клапан"},
        opener,
    )
    hits = len(rag.get("results", [])) if isinstance(rag, dict) else 0
    results.append(f"manuals search -> {code} hits={hits}")
    if code != 200 or hits < 1:
        ok = False

    code, conv = req(
        "POST", f"{BASE}/conversations", {"vehicle_id": "B418HK98", "session_id": "S-0009"}, opener
    )
    cid = conv.get("conversation_id") if isinstance(conv, dict) else None
    results.append(f"conversation -> {code} id={cid}")
    if code != 200 or not cid:
        ok = False
        print("\n".join(results))
        return 1

    code, chat = req(
        "POST",
        f"{BASE}/conversations/{cid}/messages",
        {"message": "Объясни результат диагностики", "locale": "ru", "action": "explain"},
        opener,
    )
    reply = (chat.get("reply") or "")[:80] if isinstance(chat, dict) else ""
    trace = len(chat.get("tool_trace", [])) if isinstance(chat, dict) else 0
    results.append(f"demo chat -> {code} tools={trace} reply_prefix={reply!r}")
    if code != 200 or not reply or trace < 1:
        ok = False

    code, diag2 = req(
        "POST", f"{BASE}/diagnose", {"vehicle_id": "B418HK98", "session_id": "S-0009"}, opener
    )
    if isinstance(diag2, dict) and diag2.get("status") == "anomaly":
        code, chat2 = req(
            "POST",
            f"{BASE}/conversations/{cid}/messages",
            {"message": "Подготовь заявку", "locale": "ru", "action": "prepare_ticket"},
            opener,
        )
        draft = chat2.get("draft") if isinstance(chat2, dict) else None
        results.append(f"ticket draft path -> {code} draft_id={draft.get('draft_id') if isinstance(draft, dict) else None}")
    else:
        results.append(f"anomaly diagnose -> {code} (skip ticket)")
        ok = False

    print("\n".join(results))
    print("OVERALL", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())