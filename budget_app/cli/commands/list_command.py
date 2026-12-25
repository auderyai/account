"""거래 목록 조회 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...formatter import print_transactions


class ListCommand(BaseCommand):
    """거래 목록 조회 (스트리밍 처리)"""

    def execute_interactive(self) -> int:
        """대화형: 조회 건수를 입력받아 목록 조회 (오류 검증)"""
        limit = self._input_int("조회할 건수 (기본 10, 엔터 스킵): ", positive=True, required=False) or 10
        return self.execute(limit=limit)

    def execute(self, limit: int = 10, **kwargs) -> int:
        """거래 목록 조회 (스트리밍 처리로 메모리 효율)"""
        try:
            limit = int(limit)
            transactions = self.service.get_transactions(limit=limit)
            print_transactions(transactions, "거래 목록", f"최신순, 최대 {limit}개")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
