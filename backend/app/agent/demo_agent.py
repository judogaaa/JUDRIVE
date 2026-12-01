"""Детерминированный агент для portfolio/demo без облачного LLM."""

from __future__ import annotations

from typing import Any

from app.agent.locale import normalize_locale
from app.agent.tools import ToolRuntime


async def run_demo_agent(
    runtime: ToolRuntime,
    *,
    user_message: str,
    locale: str,
    action: str | None,
) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    trace: list[dict[str, Any]] = []
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    loc = normalize_locale(locale)

    diag = await runtime.execute("get_diagnosis", {})
    trace.append({"tool": "get_diagnosis", "result": diag})

    want_ticket = action == "prepare_ticket" or any(
        word in user_message.lower() for word in ("заявк", "дефектовк", "тикет", "ticket")
    )
    want_manual = action in {"next_checks", "explain"} or any(
        word in user_message.lower() for word in ("руковод", "процедур", "провер", "зазор")
    )

    sources: list[dict[str, Any]] = []
    if want_manual or want_ticket:
        query = "зазор клапан" if want_ticket else "тепловые зазоры клапанного механизма"
        if "затяж" in user_message.lower() or "болт" in user_message.lower():
            query = "момент затяжки"
        search = await runtime.execute("search_manuals", {"query": query})
        trace.append({"tool": "search_manuals", "args": {"query": query}, "result": search})
        if search.get("status") == "ok":
            sources = search.get("results", [])[:3]

    if want_ticket and diag.get("status") == "anomaly" and sources:
        evidence_ids = [h["evidence_id"] for h in sources[:2]]
        ticket_args: dict[str, Any] = {
            "conclusion": "Требуется проверка клапанного механизма.",
            "urgency": "medium",
            "operations": ["Проверить тепловые зазоры клапанного механизма"],
            "spare_parts": [],
            "evidence_ids": evidence_ids,
        }
        prep = await runtime.execute("prepare_defect_ticket", ticket_args)
        policy = prep.get("ticket_policy") if isinstance(prep, dict) else None
        candidate = (policy or {}).get("candidate") if isinstance(policy, dict) else None
        if prep.get("status") != "draft_ready" and isinstance(candidate, dict):
            prep = await runtime.execute("prepare_defect_ticket", candidate)
        trace.append({"tool": "prepare_defect_ticket", "result": prep})

    status = diag.get("status", "unknown")
    if status == "normal":
        reply = "Демо-режим: норма по ML. Это не гарантия исправности. Заявку не готовлю."
    elif status == "check_failed" or diag.get("signal_quality") == "bad":
        reply = "Демо-режим: запись непригодна. Повторите проверку. Диагноз и заявку не формирую."
    elif sources:
        quote = (sources[0].get("quote") or "")[:220]
        reply = f"Демо-режим: отклонение ML. Фрагмент руководства: {quote}"
    else:
        reply = "Демо-режим: ML-результат получен, подходящего фрагмента в руководстве нет."

    if loc != "ru":
        reply = f"[{loc}] {reply}"

    return reply, trace, sources, usage