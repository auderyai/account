"""거래 검색 명령어"""
from typing import Optional
from .base_command import BaseCommand


class SearchCommand(BaseCommand):
    """거래 검색 (다양한 조건으로 필터링)"""

    def execute_interactive(self) -> int:
        """대화형: 검색 조건을 단계별로 입력 (각 단계에서 오류 검증)"""
        print("검색 조건을 입력하세요 (엔터로 스킵하면 해당 조건 무시):\n")

        from_date = self._input_date("  시작 날짜 (YYYY-MM-DD, 엔터 스킵): ", required=False)
        to_date = self._input_date("  종료 날짜 (YYYY-MM-DD, 엔터 스킵): ", required=False)

        if from_date and to_date and from_date > to_date:
            print("[경고] 시작 날짜가 종료 날짜보다 늦습니다. 자동으로 교환합니다.")
            from_date, to_date = to_date, from_date

        category = self._input_category("  카테고리 (약자 가능, 엔터 스킵): ", required=False)

        type_ = self._input_type("  타입 income(i)/expense(e) (엔터 스킵): ", required=False)

        q = input("  메모 키워드 (엔터 스킵): ").strip() or None
        tag = input("  태그 (엔터 스킵): ").strip() or None

        return self.execute(
            from_date=from_date, to_date=to_date,
            category=category, type_=type_, q=q, tag=tag
        )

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
