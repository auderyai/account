"""거래 수정 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class UpdateCommand(BaseCommand):
    """거래 수정 (옵션 기반)"""

    @handle_exceptions
    def execute(self,
                id: Optional[str] = None,
                date: Optional[str] = None,
                type_: Optional[str] = None,
                category: Optional[str] = None,
                amount: Optional[str] = None,
                memo: Optional[str] = None,
                tags: Optional[str] = None,
                **kwargs) -> int:
        """거래 수정 (옵션 기반)"""
        try:
            # -id TX-ID 옵션 (필수)
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            # ===== 금액 형식 변환 (문자열 → 정수) =====
            if amount:
                amount = int(amount)

            # ===== 카테고리 약자 변환 (fo → food) =====
            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            # ===== 타입 약자 변환 (i → income, e → expense) =====
            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

            # ===== Service 계층에서 거래 수정 =====
            success = self.service.update_transaction(
                id,
                date=date,
                type_=type_,
                category=category,
                amount=amount,
                memo=memo,
                tags=tags
            )

            if success:
                print(f"[수정 완료] {id}")
                return 0
            else:
                # 거래 ID가 없는 경우
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
