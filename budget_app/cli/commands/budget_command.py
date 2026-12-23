"""예산 설정 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class BudgetCommand(BaseCommand):
    """예산 설정 (월별 예산액 저장)"""

    def execute_interactive(self) -> int:
        """대화형: 월과 금액을 입력받아 예산 설정 (각 단계에서 오류 검증)"""
        month = self._input_month("예산 설정 월 (YYYY-MM): ", required=True)
        amount = self._input_int("예산 금액 (원): ", positive=True, required=True)
        return self.execute(sub_command='set', month=month, amount=str(amount))

    @handle_exceptions
    def execute(self, sub_command: Optional[str] = None, month: Optional[str] = None, amount: Optional[str] = None, **kwargs) -> int:
        """예산 설정 (월별 예산액 저장)"""
        try:
            # 서브 명령어 확인 (현재는 'set'만 지원)
            if sub_command != 'set':
                print("[오류] 'budget set' 형식으로 사용하세요.")
                return 1

            # -month YYYY-MM 옵션 (필수)
            # -amount <금액> 옵션 (필수)
            if not month or not amount:
                print("[오류] -month YYYY-MM -amount <금액> 옵션이 필수입니다.")
                return 1

            # Service 계층에서 예산 저장
            self.service.set_budget(month, int(amount))

            # 저장 완료 메시지
            print(f"[저장 완료] {month} 예산 {int(amount):,}원")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
