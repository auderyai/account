"""거래 삭제 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class DeleteCommand(BaseCommand):
    """거래 삭제"""

    @handle_exceptions
    def execute(self, id: Optional[str] = None, **kwargs) -> int:
        """거래 삭제"""
        try:
            # -id TX-ID 옵션 (필수)
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            # Service 계층에서 거래 삭제
            success = self.service.delete_transaction(id)

            if success:
                print(f"[삭제 완료] {id}")
                return 0
            else:
                # 거래 ID가 없는 경우
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
