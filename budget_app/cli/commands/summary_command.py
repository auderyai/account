"""월별 요약 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...formatter import print_summary


class SummaryCommand(BaseCommand):
    """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""

    def execute_interactive(self) -> int:
        """대화형: 월과 TOP N을 입력받아 요약 조회 (각 단계에서 오류 검증)"""
        month = self._input_month("조회할 월 (YYYY-MM): ", required=True)
        top = self._input_int("카테고리 TOP 순위 (기본 5, 엔터 스킵): ", positive=True, required=False) or 5
        return self.execute(month=month, top=top)

    def execute(self, month: Optional[str] = None, top: int = 5, **kwargs) -> int:
        """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""
        try:
            if not month:
                print("[오류] -month YYYY-MM 옵션이 필수입니다.")
                return 1

            top_n = int(top)
            summary = self.service.get_month_summary(month, top_n=top_n)
            print_summary(summary)
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
