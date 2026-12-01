#!/usr/bin/env python3
"""Генерация компактных демонстрационных PDF (без авторских РЭ заказчика)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "materials" / "portfolio_manuals"

PAGES: dict[str, list[str]] = {
    "ЯМЗ_236_руководство по эксплуатации.pdf": [
        "ДЕМО РЭ ЯМЗ-236М2. Тепловые зазоры клапанного механизма проверяются на прогретом двигателе.",
        "Момент затяжки крышек коренных подшипников — только по таблице для данной модификации.",
    ],
    "ЯМЗ_236_руководство по РЕМОНТУ.pdf": [
        "ДЕМО РК ЯМЗ-236М2. Порядок разборки головки цилиндра и контроль износа направляющих.",
    ],
    "yamz-536_re_2016.pdf": [
        "ДЕМО РЭ ЯМЗ-536. Контроль давления масла и герметичности уплотнений.",
    ],
    "yamz-536_rk_2013.pdf": ["ДЕМО РК ЯМЗ-536. Регламент осмотра турбокомпрессора."],
    "zmz-5234_rk_2025.pdf": [
        "ДЕМО РК ЗМЗ-5234.10. Общий осмотр и проверка приводов навесного оборудования.",
    ],
    "zmz-40904-40905_rk_2025.pdf": [
        "ДЕМО РК ЗМЗ-40904/40905. Проверка системы охлаждения и крепления.",
    ],
}

FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


def _font_path() -> Path:
    for path in FONT_CANDIDATES:
        if path.is_file():
            return path
    raise SystemExit(
        "Не найден Unicode-шрифт (arial/DejaVu). Установите fpdf2: pip install fpdf2"
    )


def main() -> None:
    try:
        from fpdf import FPDF
    except ImportError:
        raise SystemExit("pip install fpdf2") from None

    font = _font_path()
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, pages in PAGES.items():
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_font("Portfolio", "", str(font))
        for text in pages:
            pdf.add_page()
            pdf.set_font("Portfolio", size=11)
            pdf.multi_cell(0, 7, text)
        pdf.output(str(OUT / filename))
        print(f"wrote {filename} ({len(pages)} pages)")
    print(f"Done -> {OUT}")


if __name__ == "__main__":
    main()