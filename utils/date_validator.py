import re
from datetime import datetime


class DateValidator:
    """台灣超市常見有效日期格式的驗證與提取工具"""

    # 民國年起始年份
    MINGUO_BASE_YEAR = 1911

    @staticmethod
    def validate_date(year: int, month: int, day: int) -> bool:
        """簡單驗證日期的有效性"""
        if month < 1 or month > 12:
            return False
        if day < 1:
            return False

        # 每月天數
        month_days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

        # 閏年處理
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
            month_days[1] = 29

        # 檢查'日'是否超過該月最大天數
        if day > month_days[month - 1]:
            return False

        return True

    @staticmethod
    def validate_expiry_date(year: int, month: int, day: int) -> bool:
        """驗證日期是否為未來日期（未過期）"""
        try:
            exp_date = datetime(year, month, day)
            current_date = datetime.now()
            return exp_date >= current_date
        except ValueError:
            return False

    @classmethod
    def _build_result(cls, year: int, month: int, day: int) -> dict:
        """建立成功的回傳結果"""
        return {
            "count": 1,
            "date": {
                "year": year,
                "month": month,
                "day": day,
            },
        }

    @staticmethod
    def _no_match_result() -> dict:
        """建立無匹配的回傳結果"""
        return {"count": 0, "date": None}

    @classmethod
    def extract_date(cls, text: str) -> dict:
        """
        從文字中提取日期資訊，支援台灣超市常見的有效日期格式。

        支援格式:
        - 民國年格式: YYY/MM/DD, YYY-MM-DD, YYY.MM.DD, YYY MM DD
        - 民國年無分隔符: YYYMMDD
        - 西元年月日順序: YYYY/MM/DD, YYYY-MM-DD, YYYY.MM.DD, YYYY MM DD
        - 西元日月年順序: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY, DD MM YYYY
        - 無分隔符: YYYYMMDD

        Returns:
            dict with count (1 if found, 0 if not) and date (year, month, day or None)
        """
        text = text.strip()

        # 民國年格式 (2-3位數年份): YYY-MM-DD, YYY/MM/DD, YYY.MM.DD, YYY MM DD
        pattern_minguo = r"^(\d{2,3})\s*[/\-\.\s]\s*(\d{1,2})\s*[/\-\.\s]\s*(\d{1,2})$"
        match = re.search(pattern_minguo, text)
        if match:
            minguo_year = int(match.group(1))
            if 1 <= minguo_year <= 200:
                year = minguo_year + cls.MINGUO_BASE_YEAR
                month = int(match.group(2))
                day = int(match.group(3))
                if cls.validate_date(year, month, day):
                    return cls._build_result(year, month, day)
                return cls._no_match_result()

        # 西元年格式:
        # YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD, YYYY MM DD 或
        # DD-MM-YYYY, DD/MM/YYYY, DD.MM.YYYY, DD MM YYYY
        pattern_separated = r"(\d{1,4})\s*[/\-\.\s]\s*(\d{1,2})\s*[/\-\.\s]\s*(\d{1,4})"
        match = re.search(pattern_separated, text)
        if match:
            part1 = int(match.group(1))
            part2 = int(match.group(2))
            part3 = int(match.group(3))

            if part1 > 31:  # YYYY/MM/DD
                year, month, day = part1, part2, part3
            elif part3 > 31:  # DD/MM/YYYY
                year, month, day = part3, part2, part1
            else:  # 預設為年月日順序
                year, month, day = part1, part2, part3

            if cls.validate_date(year, month, day):
                return cls._build_result(year, month, day)
            return cls._no_match_result()

        # 無分隔符格式: YYYYMMDD, DDMMYYYY, 或 YYYMMDD (民國年)
        pattern_no_sep = r"(\d{7,8})"
        match = re.search(pattern_no_sep, text)
        if match:
            date_str = match.group(1)

            if len(date_str) == 8:
                first_four = int(date_str[:4])

                # 判斷是 YYYYMMDD 還是 DDMMYYYY
                if first_four > 1231:  # 前四位 > 1231，必定是 YYYYMMDD
                    year = first_four
                    month = int(date_str[4:6])
                    day = int(date_str[6:8])
                else:
                    # 嘗試 DDMMYYYY 格式
                    day = int(date_str[:2])
                    month = int(date_str[2:4])
                    year = int(date_str[4:8])

            else:  # YYYMMDD (民國年)
                year = int(date_str[:3]) + cls.MINGUO_BASE_YEAR
                month = int(date_str[3:5])
                day = int(date_str[5:7])

            print("Extracting date from date_str:", year, month, day)

            if cls.validate_date(year, month, day):
                return cls._build_result(year, month, day)
            return cls._no_match_result()

        # 西元日期格式有部分缺損: YYYY-MMDD
        pattern_partial = r"(\d{4})\s*[/\-\.:\s]?\s*(\d{1,2})\s*[/\-\.:\s]?\s*(\d{1,2})"
        match = re.search(pattern_partial, text)
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            day = int(match.group(3))
            if cls.validate_date(year, month, day):
                return cls._build_result(year, month, day)
            return cls._no_match_result()

        return cls._no_match_result()
