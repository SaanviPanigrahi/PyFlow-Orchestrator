
import pytest
from datetime import date

from app.services.backfill_service import generate_backfill_dates


def test_generate_backfill_dates():
    dates = generate_backfill_dates(
        date(2026, 12, 10),
        date(2026, 12, 15),
    )

    assert len(dates) == 6

    assert dates[0] == date(2026, 12, 10)
    assert dates[-1] == date(2026, 12, 15)


def test_single_day_backfill():
    dates = generate_backfill_dates(
        date(2026, 12, 10),
        date(2026, 12, 10),
    )

    assert dates == [date(2026, 12, 10)]


def test_invalid_date_range():
    with pytest.raises(ValueError):
        generate_backfill_dates(
            date(2026, 12, 15),
            date(2026, 12, 10),
        )


def test_backfill_dates_are_consecutive():
    dates = generate_backfill_dates(
        date(2026, 12, 10),
        date(2026, 12, 13),
    )

    assert dates == [
        date(2026, 12, 10),
        date(2026, 12, 11),
        date(2026, 12, 12),
        date(2026, 12, 13),
    ]
