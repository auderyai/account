"""거래 수정 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class UpdateCommand(BaseCommand):
    """거래 수정 (옵션 기반)"""

    def execute_interactive(self) -> int:
        """대화형: 거래 ID와 수정할 필드를 단계별로 입력"""
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        print()

        tx_id = input("수정할 거래 ID (예: TX-000001): ").strip()
        if not tx_id:
            print("[오류] 거래 ID는 필수입니다.")
            return 1

        print("\n수정할 필드를 입력하세요 (엔터로 스킵하면 기존 값 유지):")
        date = input("  날짜 (YYYY-MM-DD): ").strip() or None
        print("  타입: income(i) / expense(e)")
        type_ = input("  타입: ").strip() or None

        categories = self.service.get_categories()
        print(f"  등록된 카테고리: {self._format_categories_with_abbr(categories)}")
        category = input("  카테고리 (약자 가능): ").strip() or None

        amount = input("  금액: ").strip() or None
        memo = input("  메모: ").strip() or None
        tags = input("  태그 (쉼표 구분): ").strip() or None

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
