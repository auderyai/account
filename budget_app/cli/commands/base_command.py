"""모든 CLI 명령어의 기본 클래스"""
from abc import ABC, abstractmethod
from typing import Optional
from ...service import BudgetService
from ...decorators import handle_exceptions


class BaseCommand(ABC):
    """모든 명령어가 상속하는 기본 클래스"""

    # 카테고리 약자 매핑 (공통)
    CATEGORY_ABBR_MAP = {
        'bp': 'bond_profit', 'bo': 'bonus', 'bz': 'business_profit',
        'in': 'interest', 'sa': 'salary', 'st': 'stock_profit',
        'en': 'entertainment', 'fo': 'food', 'he': 'healthcare',
        'ot': 'other', 're': 'rent', 'tr': 'transport', 'ut': 'utilities'
    }

    # 타입 약자 매핑 (공통)
    TYPE_ABBR_MAP = {'i': 'income', 'e': 'expense'}

    def __init__(self, service: BudgetService):
        """모든 명령어가 Service 계층 접근 가능"""
        self.service = service

    @abstractmethod
    def execute(self, **kwargs) -> int:
        """명령어 실행 (서브클래스에서 구현)

        Returns:
            int: 종료 코드 (0=성공, 1=오류)
        """
        pass

    def execute_interactive(self) -> int:
        """대화형 모드 실행 (기본: execute() 호출)"""
        return self.execute()

    def _get_category_abbr_map(self) -> dict:
        """카테고리 약자 매핑 반환"""
        return self.CATEGORY_ABBR_MAP

    def _format_categories_with_abbr(self, categories: list) -> str:
        """카테고리를 약자와 함께 표시 (예: food(fo), transport(tr))"""
        abbr_map = self._get_category_abbr_map()
        reverse_abbr = {v: k for k, v in abbr_map.items()}
        formatted = []
        for cat in categories:
            abbr = reverse_abbr.get(cat, cat[:2])
            formatted.append(f"{cat}({abbr})")
        return ", ".join(formatted)

    def _validate_date(self, date_str: str) -> bool:
        """날짜 형식 검증 (YYYY-MM-DD)"""
        try:
            from datetime import datetime
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def _validate_month(self, month_str: str) -> bool:
        """월 형식 검증 (YYYY-MM, 정확히 7자리)"""
        import re
        if not re.match(r'^\d{4}-\d{2}$', month_str):
            return False
        try:
            from datetime import datetime
            datetime.strptime(month_str, '%Y-%m')
            return True
        except ValueError:
            return False

    def _input_date(self, prompt: str, required: bool = True) -> Optional[str]:
        """날짜 입력 (년/월/일 단계별 입력, '-' 자동 생성, 미래 날짜 차단)"""
        import calendar
        from datetime import date as date_cls, datetime as dt_cls
        print(prompt.rstrip())
        while True:
            # 년도 입력
            year = input("  년(YYYY): ").strip()
            if not year:
                if required:
                    print("[오류] 필수 입력입니다. 년도를 입력하세요.")
                    continue
                return None
            if not year.isdigit() or len(year) != 4:
                print("[오류] 년도는 4자리 숫자여야 합니다. (예: 2026)")
                continue

            # 월 입력
            while True:
                month = input(f"  월(MM)  [{year}-]: ").strip()
                if not month:
                    if not required:
                        return None
                    print("[오류] 월을 입력하세요. (01~12)")
                    continue
                if not month.isdigit():
                    print("[오류] 월은 숫자여야 합니다. (01~12)")
                    continue
                month_num = int(month)
                if month_num < 1 or month_num > 12:
                    print(f"[오류] 월은 01~12 범위여야 합니다. (입력값: {month})")
                    continue
                month = month.zfill(2)
                break

            # 일 입력
            max_day = calendar.monthrange(int(year), int(month))[1]
            while True:
                day = input(f"  일(DD)  [{year}-{month}-]: ").strip()
                if not day:
                    if not required:
                        return None
                    print(f"[오류] 일을 입력하세요. (01~{max_day})")
                    continue
                if not day.isdigit():
                    print(f"[오류] 일은 숫자여야 합니다. (01~{max_day})")
                    continue
                day_num = int(day)
                if day_num < 1 or day_num > max_day:
                    print(f"[오류] {year}-{month}월은 01~{max_day}일까지입니다. (입력값: {day})")
                    continue
                day = day.zfill(2)
                break

            date_str = f"{year}-{month}-{day}"

            # 미래 날짜 차단
            today = dt_cls.now().date()
            input_date = date_cls(int(year), int(month), int(day))
            if input_date > today:
                print(f"[오류] 미래 날짜는 입력할 수 없습니다: {date_str} (오늘: {today.strftime('%Y-%m-%d')})")
                print("[힌트] 오늘 또는 과거 날짜를 입력하세요.")
                continue

            print(f"  → {date_str}")
            return date_str

    def _input_month(self, prompt: str, required: bool = True) -> Optional[str]:
        """월 입력 (년/월 단계별 입력, '-' 자동 생성)"""
        print(prompt.rstrip())
        while True:
            # 년도 입력
            year = input("  년(YYYY): ").strip()
            if not year:
                if required:
                    print("[오류] 필수 입력입니다. 년도를 입력하세요.")
                    continue
                return None
            if not year.isdigit() or len(year) != 4:
                print("[오류] 년도는 4자리 숫자여야 합니다. (예: 2026)")
                continue

            # 월 입력
            while True:
                month = input(f"  월(MM)  [{year}-]: ").strip()
                if not month:
                    if not required:
                        return None
                    print("[오류] 월을 입력하세요. (01~12)")
                    continue
                if not month.isdigit():
                    print("[오류] 월은 숫자여야 합니다. (01~12)")
                    continue
                month_num = int(month)
                if month_num < 1 or month_num > 12:
                    print(f"[오류] 월은 01~12 범위여야 합니다. (입력값: {month})")
                    continue
                month = month.zfill(2)
                break

            month_str = f"{year}-{month}"
            print(f"  → {month_str}")
            return month_str

    def _input_int(self, prompt: str, positive: bool = True, required: bool = True) -> Optional[int]:
        """정수 입력 (검증 포함)"""
        while True:
            value = input(prompt).strip()
            if not value:
                if required:
                    print("[오류] 필수 입력입니다. 숫자를 입력하세요.")
                    continue
                return None
            try:
                num = int(value)
                if positive and num <= 0:
                    print("[오류] 양수를 입력하세요.")
                    continue
                return num
            except ValueError:
                print("[오류] 숫자만 입력 가능합니다.")

    def _input_type(self, prompt: str, required: bool = True) -> Optional[str]:
        """타입 입력 (income/expense 검증 포함)"""
        while True:
            value = input(prompt).strip().lower()
            if not value:
                if required:
                    print("[오류] 필수 입력입니다. income(i) 또는 expense(e)를 입력하세요.")
                    continue
                return None
            if value in self.TYPE_ABBR_MAP:
                return self.TYPE_ABBR_MAP[value]
            if value in ['income', 'expense']:
                return value
            print("[오류] 'income'(i) 또는 'expense'(e)만 입력 가능합니다.")

    def _input_category(self, prompt: str, type_filter: Optional[str] = None, required: bool = True) -> Optional[str]:
        """카테고리 입력 (존재 여부 검증 포함)"""
        categories = self.service.get_categories(type_=type_filter) if type_filter else self.service.get_categories()
        print(f"  등록된 카테고리: {self._format_categories_with_abbr(categories)}")
        abbr_map = self._get_category_abbr_map()
        while True:
            value = input(prompt).strip().lower()
            if not value:
                if required:
                    print("[오류] 필수 입력입니다. 위 카테고리 중 하나를 입력하세요.")
                    continue
                return None
            if value in abbr_map:
                value = abbr_map[value]
            if self.service.repo.category_exists(value):
                return value
            print(f"[오류] 등록되지 않은 카테고리입니다: {value}")
            print(f"  사용 가능: {self._format_categories_with_abbr(categories)}")

    def _input_choice(self, prompt: str, valid_range: range) -> int:
        """번호 선택 입력 (범위 검증 포함)"""
        while True:
            value = input(prompt).strip()
            if value.isdigit() and int(value) in valid_range:
                return int(value)
            print(f"[오류] {valid_range.start}~{valid_range.stop - 1} 사이의 번호를 입력하세요.")

    def _input_file_path(self, prompt: str, must_exist: bool = False) -> str:
        """파일 경로 입력 (존재 여부 검증 포함)"""
        import os
        while True:
            value = input(prompt).strip()
            if not value:
                print("[오류] 필수 입력입니다. 파일 경로를 입력하세요.")
                continue
            if must_exist and not os.path.isfile(value):
                print(f"[오류] 파일을 찾을 수 없습니다: {value}")
                print("  경로를 다시 확인하세요.")
                continue
            return value

    def _input_tx_id(self, prompt: str) -> str:
        """거래 ID 입력 (존재 여부 검증 포함)"""
        while True:
            value = input(prompt).strip()
            if not value:
                print("[오류] 필수 입력입니다. 거래 ID를 입력하세요. (예: TX-000001)")
                continue
            tx = self.service.repo.get_transaction(value)
            if tx:
                return value
            print(f"[오류] 존재하지 않는 거래 ID입니다: {value}")
            print("  위 거래 목록에서 ID를 확인하세요.")
