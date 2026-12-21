"""거래 삭제 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class DeleteCommand(BaseCommand):
    """거래 삭제"""

    def execute_interactive(self) -> int:
        """대화형: 거래 목록을 보여주고 삭제할 ID 입력"""
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        print()

        tx_id = input("삭제할 거래 ID (예: TX-000001): ").strip()
        if not tx_id:
            print("[오류] 거래 ID는 필수입니다.")
            return 1

        confirm = input(f"'{tx_id}'를 삭제하시겠습니까? (y/n): ").strip().lower()
        if confirm not in ['y', 'yes']:
            print("[취소] 삭제가 취소되었습니다.")
            return 0
        return self.execute(id=tx_id)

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
