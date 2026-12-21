"""거래 삭제 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class DeleteCommand(BaseCommand):
    """거래 삭제"""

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
