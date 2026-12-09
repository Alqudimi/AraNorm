"""Tests for the Arabic calendar-date analyzer and Hijri↔Gregorian conversion (1.19.0)."""

from __future__ import annotations

import datetime as dt
import json
import sys
from typing import Any

import pytest

from aranorm.analysis.date_analyzer import (
    DateAnalyzer,
    DateResult,
    analyze_dates,
    gregorian_to_hijri,
    hijri_to_gregorian,
)

# ── conversion layer ──────────────────────────────────────────────────────────


class TestConversionFormulas:
    """The tabular (Kuwaiti) civil calendar conversions are exact and stable."""

    def test_jdn_gregorian_sanity(self) -> None:
        from aranorm.analysis.date_analyzer import _gregorian_to_jdn, _jdn_to_gregorian

        assert _gregorian_to_jdn(2000, 1, 1) == 2451545
        assert _jdn_to_gregorian(2451545) == (2000, 1, 1)

    def test_hijri_epoch_outside_window_returns_none(self) -> None:
        # 1 Muharram 1 AH (622 CE) is intentionally outside the 1300–1500 AH window.
        assert hijri_to_gregorian(1, 1, 1) is None

    def test_gregorian_round_trip_exact(self) -> None:
        for year in (1900, 1950, 2000, 2025, 2026, 2030, 2050):
            for month in range(1, 13):
                for day in (1, 15, 28):
                    hijri = gregorian_to_hijri(year, month, day)
                    assert hijri is not None
                    back = hijri_to_gregorian(*hijri)
                    # Round trip must be exact unless the Hijri year leaves the window.
                    if hijri[0] <= 1500:
                        assert back == dt.date(year, month, day), (year, month, day, hijri, back)
                    else:
                        assert back is None

    def test_hijri_round_trip_exact(self) -> None:
        for year in (1400, 1435, 1440, 1446, 1447, 1448, 1450):
            for month in range(1, 13):
                for day in (1, 15, 29):
                    greg = hijri_to_gregorian(year, month, day)
                    assert greg is not None
                    assert gregorian_to_hijri(greg.year, greg.month, greg.day) == (year, month, day)

    def test_umm_al_qura_anchors_within_one_day(self) -> None:
        """Tabular civil calendar vs Umm al-Qura published dates: ±1 day."""
        anchors = [
            ((1447, 1, 1), dt.date(2025, 6, 26)),  # 1 Muharram 1447
            ((1447, 9, 1), dt.date(2026, 2, 18)),  # 1 Ramadan 1447
            ((1447, 10, 1), dt.date(2026, 3, 20)),  # 1 Shawwal 1447 (Eid al-Fitr)
            ((1447, 12, 10), dt.date(2026, 5, 27)),  # 10 Dhu al-Hijja 1447 (Eid al-Adha)
            ((1448, 9, 1), dt.date(2027, 2, 8)),  # 1 Ramadan 1448
        ]
        for parts, expected in anchors:
            got = hijri_to_gregorian(*parts)
            assert got is not None
            assert abs((got - expected).days) <= 1, (parts, got, expected)

    def test_today_known_hijri_date(self) -> None:
        # 9 December 2026 is 28 Jumada al-Thani 1448 (tabular civil).
        assert gregorian_to_hijri(2026, 12, 9) == (1448, 6, 28)

    def test_invalid_inputs_return_none(self) -> None:
        assert hijri_to_gregorian(1447, 13, 1) is None
        assert hijri_to_gregorian(1447, 9, 31) is None
        assert gregorian_to_hijri(2026, 2, 30) is None
        assert gregorian_to_hijri(1800, 1, 1) is None  # outside 1900–2100
        assert gregorian_to_hijri(2150, 1, 1) is None


# ── extraction: hijri ─────────────────────────────────────────────────────────


class TestHijriExtraction:
    def test_basic_hijri_date_with_suffix(self) -> None:
        result = analyze_dates("تقام المنصة يوم ٢٧ رمضان ١٤٤٧هـ بحضور الجميع.")
        assert result.date_count == 1
        span = result.dates[0]
        assert span.kind == "hijri"
        assert span.day == 27
        assert span.month == 9
        assert span.year == 1447
        assert span.month_name == "رمضان"
        assert span.hijri_iso == "1447-09-27"
        assert span.gregorian_iso == "2026-03-16"

    def test_hijri_without_tatweel_suffix(self) -> None:
        result = analyze_dates("بدأ الصيام في 1 رمضان 1447 هجرياً.")
        assert result.date_count == 1
        span = result.dates[0]
        assert span.kind == "hijri"
        assert span.hijri_iso == "1447-09-01"

    def test_hijri_month_variants(self) -> None:
        text = "في 5 ذو الحجة وفي 10 ذوالحجة وفي 20 ذي الحجة ١٤٤٧هـ"
        result = analyze_dates(text)
        assert result.hijri_count == 3
        assert all(span.month == 12 for span in result.dates)

    def test_hijri_levantine_order_names(self) -> None:
        result = analyze_dates("حدد الموعد في 5 ربيع الآخر ١٤٤٨هـ.")
        assert result.hijri_count == 1
        assert result.dates[0].month == 4

    def test_hijri_year_unspecified(self) -> None:
        result = analyze_dates("التخطيط يبدأ من 3 شعبان.")
        span = result.dates[0]
        assert span.year is None
        assert span.hijri_iso is None
        assert span.gregorian_iso is None
        assert "year unspecified" in span.note

    def test_hijri_day30_rolls_to_next_month(self) -> None:
        # Sha'ban has 29 days in the tabular civil calendar.
        result = analyze_dates("النهاية عند ٣٠ شعبان ١٤٤٧هـ.")
        span = result.dates[0]
        assert span.hijri_iso == "1447-08-30"
        assert span.gregorian_iso == "2026-02-18"
        assert "day 30 not present" in span.note

    def test_hijri_implausible_year_not_captured(self) -> None:
        # "2026" after رمضان is implausible as a Hijri year → kept out of the span.
        result = analyze_dates("ذكرنا 15 رمضان 2026 مراراً.")
        span = result.dates[0]
        assert span.year is None
        assert span.raw == "15 رمضان"
        assert "year unspecified" in span.note


# ── extraction: gregorian ─────────────────────────────────────────────────────


class TestGregorianExtraction:
    def test_basic_gregorian_date(self) -> None:
        result = analyze_dates("اجتمع الفريق يوم 15 مارس 2024 لمناقشة الخطة.")
        span = result.dates[0]
        assert span.kind == "gregorian"
        assert span.day == 15
        assert span.month == 3
        assert span.year == 2024
        assert span.month_name == "مارس"
        assert span.gregorian_iso == "2024-03-15"
        assert span.hijri_iso == "1445-09-05"

    def test_levantine_month_name(self) -> None:
        result = analyze_dates("نُشر البيان في ٩ كانون الأول ٢٠٢٦.")
        span = result.dates[0]
        assert span.month == 12
        assert span.month_name == "كانون الأول"
        assert span.gregorian_iso == "2026-12-09"
        assert span.hijri_iso == "1448-06-28"

    def test_both_names_for_same_month(self) -> None:
        result = analyze_dates("مرة في 10 يناير ومرة في 10 كانون الثاني 2027.")
        assert result.gregorian_count == 2
        assert all(span.month == 1 for span in result.dates)

    def test_year_unspecified_gregorian(self) -> None:
        result = analyze_dates("المؤتمر في 10 نوفمبر هذه السنة.")
        span = result.dates[0]
        assert span.year is None
        assert span.gregorian_iso is None
        assert "year unspecified" in span.note

    def test_invalid_gregorian_day_flagged(self) -> None:
        result = analyze_dates("الموعد 31 فبراير 2026 وهمي.")
        span = result.dates[0]
        assert span.kind == "gregorian"
        assert span.gregorian_iso is None
        assert span.hijri_iso is None
        assert "invalid Gregorian day" in span.note

    def test_february_29_leap_year(self) -> None:
        result = analyze_dates("حدث نادر في 29 فبراير 2028.")
        span = result.dates[0]
        assert span.gregorian_iso == "2028-02-29"


# ── extraction: numeric ───────────────────────────────────────────────────────


class TestNumericExtraction:
    def test_iso_ymd(self) -> None:
        result = analyze_dates("صدر القرار في 2026-12-09.")
        span = result.dates[0]
        assert span.kind == "numeric"
        assert span.day == 9
        assert span.month == 12
        assert span.year == 2026
        assert span.gregorian_iso == "2026-12-09"
        assert span.hijri_iso == "1448-06-28"
        assert span.month_name == ""

    def test_slash_ymd_arabic_indic(self) -> None:
        result = analyze_dates("التسليم في ٢٠٢٦/٠١/٠٥ بحسب العقد.")
        span = result.dates[0]
        assert span.kind == "numeric"
        assert span.year == 2026
        assert span.month == 1
        assert span.day == 5
        assert span.gregorian_iso == "2026-01-05"

    def test_dmy_western(self) -> None:
        result = analyze_dates("الموعد النهائي 05/01/2027.")
        span = result.dates[0]
        assert span.kind == "numeric"
        assert span.day == 5
        assert span.month == 1
        assert span.year == 2027

    def test_dmy_dayfirst_note(self) -> None:
        # All parts ≤ 99 → day-first assumed and flagged.
        result = analyze_dates("التاريخ 15/3/26 في السجل.")
        span = result.dates[0]
        assert span.day == 15
        assert span.month == 3
        assert span.year == 2026
        assert "day-first assumed" in span.note

    def test_version_numbers_not_dates(self) -> None:
        result = analyze_dates("نسخة 1.2.0 رقم 192.168.1.1 ليست تواريخ.")
        assert result.date_count == 0

    def test_ip_like_triplet_rejected(self) -> None:
        # 192.168.10 → month 168 invalid → rejected.
        assert analyze_dates("الخادم 192.168.10 واجهة.").date_count == 0

    def test_invalid_month_rejected(self) -> None:
        assert analyze_dates("القيمة 15/13/2027 خارج الشهور.").date_count == 0


# ── result API ────────────────────────────────────────────────────────────────


class TestResultAPI:
    def test_mixed_text_counts_and_sorting(self) -> None:
        text = "بدأ العمل في 15 مارس 2024، وأُعيد الاجتماع في ٢٧ رمضان ١٤٤٧هـ، والموعد النهائي 2027-01-05."
        result = analyze_dates(text)
        assert result.date_count == 3
        assert result.hijri_count == 1
        assert result.gregorian_count == 1
        assert result.numeric_count == 1
        assert result.calendars == ["gregorian", "hijri", "numeric"]
        assert result.years == [1447, 2024, 2027]
        starts = [span.start for span in result.dates]
        assert starts == sorted(starts)

    def test_iso_dates_list(self) -> None:
        result = analyze_dates("أ ب 2026-01-05 ج 15 مارس 2024.")
        assert result.iso_dates == ["2026-01-05", "2024-03-15"]

    def test_offsets_and_raw_match(self) -> None:
        text = "بدأت الدراسة في 1 رمضان ١٤٤٧هـ كما هو معروف."
        result = analyze_dates(text)
        span = result.dates[0]
        assert text[span.start : span.end] == span.raw

    def test_to_dict_and_json(self) -> None:
        result = analyze_dates("الموعد 2026-12-09.")
        payload: dict[str, Any] = result.to_dict()
        assert payload["date_count"] == 1
        assert payload["dates"][0]["raw"] == "2026-12-09"
        parsed = json.loads(result.to_json())
        assert parsed == payload
        assert json.loads(result.to_json(ensure_ascii=True))["date_count"] == 1

    def test_empty_and_no_date_texts(self) -> None:
        empty: DateResult = analyze_dates("")
        assert empty.date_count == 0
        assert empty.word_count == 0
        assert empty.to_dict()["dates"] == []
        plain: DateResult = analyze_dates("نص عربي بلا تواريخ إطلاقاً.")
        assert plain.date_count == 0
        assert plain.word_count == 5

    def test_analyzer_class_and_batch(self) -> None:
        analyzer = DateAnalyzer()
        assert isinstance(analyzer, DateAnalyzer)
        results = analyzer.analyze_batch(["الموعد 2026-12-09.", "لا تواريخ هنا."])
        assert len(results) == 2
        assert results[0].date_count == 1
        assert results[1].date_count == 0

    def test_module_exports(self) -> None:
        import aranorm.analysis as analysis

        assert hasattr(analysis, "analyze_dates")
        assert hasattr(analysis, "DateAnalyzer")
        assert hasattr(analysis, "DateResult")
        assert hasattr(analysis, "DateSpan")
        assert "analyze_dates" in analysis.__all__
        assert "DateAnalyzer" in analysis.__all__


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
