"""반복 내역 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...formatter import format_table


class RecurringCommand(BaseCommand):
    """반복 거래 관리 (등록/목록/삭제/자동생성)"""

    def execute_interactive(self) -> int:
        """대화형: 반복 거래 관리"""
        print("반복 내역 관리:")
        print("  1. 반복 내역 등록")
        print("  2. 반복 내역 목록")
        print("  3. 반복 내역 삭제")
        print("  4. 반복 내역 자동 생성")

        choice = self._input_choice("선택 (1-4): ", range(1, 5))

        if choice == 1:
            return self._add_recurring()
        elif choice == 2:
            return self._list_recurring()
        elif choice == 3:
            return self._delete_recurring()
        elif choice == 4:
            return self._generate_recurring()
        return 0

    def _add_recurring(self) -> int:
        """반복 거래 등록"""
        print("\n=== 반복 내역 등록 ===")
        type_ = self._input_type("타입 income(i)/expense(e): ", required=True)
        category = self._input_category("카테고리 (약자 가능): ", type_filter=type_, required=True)

        amount = self._input_int("금액 (양수): ", positive=True, required=True)

        while True:
            day_input = input("매월 발생 일자 (1~28): ").strip()
            if day_input.isdigit() and 1 <= int(day_input) <= 28:
                day = int(day_input)
                break
            print("[오류] 1~28 범위의 숫자를 입력하세요.")

        memo = input("메모 (엔터 스킵): ").strip() or None

        try:
            rec_id = self.service.add_recurring(type_, category, amount, day, memo)
            print(f"\n[등록 완료] id={rec_id}")
            print(f"  타입: {type_}, 카테고리: {category}")
            print(f"  금액: {amount:,}원, 매월 {day}일")
            return 0
        except ValueError as e:
            print(f"[오류] {str(e)}")
            return 1

    def _list_recurring(self) -> int:
        """반복 거래 목록"""
        recurring_list = self.service.get_recurring_list()
        if not recurring_list:
            print("\n[정보] 등록된 반복 내역이 없습니다.")
            return 0

        headers = ['ID', '타입', '카테고리', '금액', '매월', '메모']
        aligns = ['<', '<', '<', '>', '^', '<']
        min_widths = [10, 8, 12, 12, 4, 8]
        rows = []
        for rec in recurring_list:
            rows.append([
                rec.id, rec.type, rec.category,
                f"{rec.amount:,}", f"{rec.day}일",
                rec.memo or '',
            ])

        print(f"\n반복 내역 목록 ({len(recurring_list)}개):")
        print(format_table(headers, rows, aligns, min_widths))
        return 0

    def _delete_recurring(self) -> int:
        """반복 거래 삭제"""
        self._list_recurring()
        rec_id = input("\n삭제할 반복 내역 ID: ").strip()
        if not rec_id:
            print("[취소] 삭제가 취소되었습니다.")
            return 0

        if self.service.delete_recurring(rec_id):
            print(f"[삭제 완료] {rec_id}")
        else:
            print(f"[오류] 존재하지 않는 ID: {rec_id}")
            return 1
        return 0

    def _generate_recurring(self) -> int:
        """반복 거래 자동 생성"""
        month = self._input_month("자동 생성할 월 (YYYY-MM): ", required=True)

        try:
            count = self.service.generate_recurring(month)
            if count > 0:
                print(f"\n[생성 완료] {month}월에 {count}건의 반복 거래가 생성되었습니다.")
            else:
                print(f"\n[정보] 생성할 반복 거래가 없습니다. (이미 생성되었거나 미래 날짜)")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def execute(self, **kwargs) -> int:
        return self.execute_interactive()
