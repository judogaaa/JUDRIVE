#!/usr/bin/env python3
"""Санитизация демо-парка: те же synthetic-статусы ML, обезличенные подписи гаража."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "vendor" / "neurodvs_mock" / "data" / "vehicles.json"
DST = ROOT / "data" / "portfolio" / "vehicles.json"


def main() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    for idx, vehicle in enumerate(data["vehicles"], start=1):
        vehicle["garage_no"] = f"PORT-{idx:03d}"
        if "make" in vehicle:
            vehicle["make"] = "DEMO"
        if vehicle.get("model"):
            vehicle["model"] = (
                str(vehicle["model"]).replace("МАЗ", "DEMO").replace("КАМАЗ", "DEMO")
            )
        for s in vehicle.get("sessions", []):
            s["description"] = (
                "Синтетическое описание для портфолио. Данные не отражают реальный ТС."
            )
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(data['vehicles'])} vehicles -> {DST}")


if __name__ == "__main__":
    main()