"""거래 수정 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class UpdateCommand(BaseCommand):
    """거래 수정 (옵션 기반)"""

    def execute_interactive(self) -> int:
        """대화형: 거래 ID와 수정할 필드를 단계별로 입력 (각 단계에서 오류 검증)"""
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        else:
            print("  거래가 없습니다.")
            return 0
        print()

        tx_id = self._input_tx_id("수정할 거래 ID (예: TX-000001): ")

        current_tx = self.service.repo.get_transaction(tx_id)
        print(f"\n현재 값: {current_tx.date} | {current_tx.type} | {current_tx.category} | {current_tx.amount:,}원")
        print("수정할 필드를 입력하세요 (엔터로 스킵하면 기존 값 유지):\n")

        date = self._input_date("  날짜 (YYYY-MM-DD, 엔터 스킵): ", required=False)
        type_ = self._input_type("  타입 income(i)/expense(e) (엔터 스킵): ", required=False)
        category = self._input_category("  카테고리 (약자 가능, 엔터 스킵): ", type_filter=type_ or current_tx.type, required=False)

        amount_val = self._input_int("  금액 (엔터 스킵): ", positive=True, required=False)
        amount = str(amount_val) if amount_val else None

        memo = input("  메모 (엔터 스킵): ").strip() or None
        tags = input("  태그 (쉼표 구분, 엔터 스킵): ").strip() or None

        if not any([date, type_, category, amount, memo, tags]):
            print("[정보] 수정할 내용이 없습니다.")
            return 0

        return self.execute(
            id=tx_id, date=date, type_=type_,
            category=category, amount=amount, memo=memo, tags=tags
        )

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
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            if amount:
                amount = int(amount)

            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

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
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
