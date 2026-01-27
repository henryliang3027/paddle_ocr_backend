import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.date_validator import DateValidator

EXPECTED_AD = {"count": 1, "date": {"year": 2026, "month": 5, "day": 2}}
EXPECTED_MINGUO = {
    "count": 1,
    "date": {"year": 2026, "month": 5, "day": 2},
}  # 115 + 1911 = 2026


class TestExtractDateAD_YMD:
    """西元年月日格式測試"""

    def test_dash_separator(self):
        assert DateValidator.extract_date("2026-05-02") == EXPECTED_AD

    def test_dot_separator(self):
        assert DateValidator.extract_date("2026.05.02") == EXPECTED_AD

    def test_slash_separator(self):
        assert DateValidator.extract_date("2026/05/02") == EXPECTED_AD

    def test_space_separator(self):
        assert DateValidator.extract_date("2026 05 02") == EXPECTED_AD

    def test_no_separator(self):
        assert DateValidator.extract_date("20260502") == EXPECTED_AD


class TestExtractDateAD_DMY:
    """西元日月年格式測試"""

    def test_dash_separator(self):
        assert DateValidator.extract_date("02-05-2026") == EXPECTED_AD

    def test_dot_separator(self):
        assert DateValidator.extract_date("02.05.2026") == EXPECTED_AD

    def test_slash_separator(self):
        assert DateValidator.extract_date("02/05/2026") == EXPECTED_AD

    def test_space_separator(self):
        assert DateValidator.extract_date("02 05 2026") == EXPECTED_AD

    def test_no_separator(self):
        assert DateValidator.extract_date("02052026") == EXPECTED_AD


class TestExtractDateAD_Partial:
    """西元年格式部分缺損測試"""

    def test_dash_separator(self):
        assert DateValidator.extract_date("2026-0502") == EXPECTED_AD


class TestExtractDateAD_Invalid:
    """西元年格式無效日期測試"""

    def test_invalid_month(self):
        result = DateValidator.extract_date("2026-13-01")
        assert result["count"] == 0

    def test_invalid_day(self):
        result = DateValidator.extract_date("2026-02-30")
        assert result["count"] == 0

    def test_invalid_day(self):
        result = DateValidator.extract_date("2026-02-29")
        assert result["count"] == 0


class TestExtractDateMinguo:
    """民國年格式測試"""

    def test_dash_separator(self):
        assert DateValidator.extract_date("115-05-02") == EXPECTED_MINGUO

    def test_dot_separator(self):
        assert DateValidator.extract_date("115.05.02") == EXPECTED_MINGUO

    def test_slash_separator(self):
        assert DateValidator.extract_date("115/05/02") == EXPECTED_MINGUO

    def test_space_separator(self):
        assert DateValidator.extract_date("115 05 02") == EXPECTED_MINGUO

    def test_no_separator(self):
        assert DateValidator.extract_date("1150502") == EXPECTED_MINGUO


class TestExtractDateInvalid:
    """無效日期測試"""

    def test_invalid_month(self):
        result = DateValidator.extract_date("2026-13-01")
        assert result["count"] == 0

    def test_invalid_day(self):
        result = DateValidator.extract_date("2026-02-30")
        assert result["count"] == 0

    def test_no_date(self):
        result = DateValidator.extract_date("hello world")
        assert result["count"] == 0
