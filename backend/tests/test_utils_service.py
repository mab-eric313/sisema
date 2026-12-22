from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

from modules.utils import utils_service


def test_get_time_wib_uses_jakarta_time(monkeypatch) -> None:
    class FrozenDateTime:
        @staticmethod
        def now(tz: ZoneInfo) -> datetime:
            return datetime(2026, 12, 21, 23, 30, tzinfo=UTC).astimezone(tz)

    monkeypatch.setattr(utils_service, "datetime", FrozenDateTime)

    assert utils_service.get_time_wib() == time(6, 30)
