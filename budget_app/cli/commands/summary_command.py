"""월별 요약 명령어"""
from typing import Optional
from .base_command import BaseCommand


class SummaryCommand(BaseCommand):
    """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""

    def execute_interactive(self) -> int:
        """대화형: 월과 TOP N을 입력받아 요약 조회"""
        month = None
        while not month:
            month = input("조회할 월 (YYYY-MM): ").strip()
            if not month:
                print("[오류] 월은 필수입니다.")

        top_input = input("카테고리 TOP 순위 (기본 5, 엔터 스킵): ").strip()
        top = int(top_input) if top_input.isdigit() else 5
        return self.execute(month=month, top=top)

    def execute(self, month: Optional[str] = None, top: int = 5, **kwargs) -> int:
        """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""
        try:
            # -month YYYY-MM 옵션 (필수)
            if not month:
                print("[오류] -month YYYY-MM 옵션이 필수입니다.")
                return 1

            top_n = int(top)

            # Service 계층으로부터 월별 요약 데이터 조회
            summary = self.service.get_month_summary(month, top_n=top_n)

            # ===== 출력: 헤더 =====
            print(f"\n=== {summary['month']} 월별 요약 ===")

            # ===== 출력: 수입/지출/잔액 =====
            print(f"총 수입: {summary['income']:,}원")
            print(f"총 지출: {summary['expense']:,}원")
            print(f"잔액: {summary['balance']:,}원")

            # ===== 출력: 예산 정보 (있으면 표시) =====
            if summary['budget']:
                budget = summary['budget']
                rate = budget['rate']
                status = "초과" if budget['exceeded'] else "정상"

                print(f"\n예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]")

                if budget['exceeded']:
                    excess = budget['used'] - budget['amount']
                    print(f"[경고] 예산을 {excess:,}원 초과했습니다!")

            # ===== 출력: 카테고리별 지출 TOP N =====
            if summary['category_top']:
                print(f"\n지출 TOP {len(summary['category_top'])}")

                for i, (cat, amount) in enumerate(summary['category_top'], 1):
                    print(f"{i}) {cat:12} {amount:>10,}원")
            else:
                print("\n[정보] 해당 월의 거래가 없습니다.")

            return 0

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
