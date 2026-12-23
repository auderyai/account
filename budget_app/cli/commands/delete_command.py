"""거래 삭제 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class DeleteCommand(BaseCommand):
    """거래 삭제"""

    def execute_interactive(self) -> int:
        """대화형: 거래 목록을 보여주고 삭제할 ID 입력 (각 단계에서 오류 검증)"""
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        else:
            print("  거래가 없습니다.")
            return 0
        print()

        tx_id = self._input_tx_id("삭제할 거래 ID (예: TX-000001): ")

        tx = self.service.repo.get_transaction(tx_id)
        print(f"\n삭제 대상: {tx.date} | {tx.type} | {tx.category} | {tx.amount:,}원 | {tx.memo or ''}")

        while True:
            confirm = input("정말 삭제하시겠습니까? (y/n): ").strip().lower()
            if confirm in ['y', 'yes']:
                return self.execute(id=tx_id)
            elif confirm in ['n', 'no']:
                print("[취소] 삭제가 취소되었습니다.")
                return 0
            print("[오류] 'y' 또는 'n'을 입력하세요.")

    def execute(self, id: Optional[str] = None, **kwargs) -> int:
        """거래 삭제"""
        try:
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            success = self.service.delete_transaction(id)

            if success:
                print(f"[삭제 완료] {id}")
                return 0
            else:
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
