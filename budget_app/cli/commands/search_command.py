"""거래 검색 명령어"""
from typing import Optional
from .base_command import BaseCommand


class SearchCommand(BaseCommand):
    """거래 검색 (다양한 조건으로 필터링)"""

    def execute(self,
                from_date: Optional[str] = None,
                to_date: Optional[str] = None,
                category: Optional[str] = None,
                type_: Optional[str] = None,
                q: Optional[str] = None,
                tag: Optional[str] = None,
                **kwargs) -> int:
        """거래 검색 (다양한 조건으로 필터링)"""
        try:
            # ===== 카테고리 약자 변환 (fo → food, tr → transport) =====
            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            # ===== 타입 약자 변환 (i → income, e → expense) =====
            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

            # ===== Service 계층으로 검색 요청 =====
            transactions = self.service.search_transactions(
                from_date=from_date,
                to_date=to_date,
                category=category,
                type_=type_,
                query=q,
                tag=tag,
            )

            # ===== 검색 결과가 없는 경우 처리 =====
            if not transactions:
                print("[정보] 검색 결과가 없습니다.")
                return 0

            # ===== 검색 결과 출력 =====
            print(f"\n검색 결과 ({len(transactions)}개):")
            print("-" * 80)

            # 각 거래를 반복하면서 출력
            for tx in transactions:
                memo_str = f" | {tx.memo}" if tx.memo else ""
                print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}")

            # 테이블 푸터 출력
            print("-" * 80)
            return 0

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
