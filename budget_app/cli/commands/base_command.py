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
