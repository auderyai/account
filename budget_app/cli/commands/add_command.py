"""거래 추가 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class AddCommand(BaseCommand):
    """거래 추가 (대화형, 단계별 검증)"""

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 추가 (일체형 CLI 인자 또는 대화형 입력)"""
        # 일체형 모드: 필수 인자가 모두 있으면 대화 없이 바로 저장
        date = kwargs.get('date')
        type_ = kwargs.get('type')
        category = kwargs.get('category')
        amount_str = kwargs.get('amount')
        memo = kwargs.get('memo')
        tags = kwargs.get('tags')

        if date and type_ and category and amount_str:
            # 타입 약자 변환
            if type_ in self.TYPE_ABBR_MAP:
                type_ = self.TYPE_ABBR_MAP[type_]
            # 카테고리 약자 변환
            abbr_map = self._get_category_abbr_map()
            if category in abbr_map:
                category = abbr_map[category]

            amount = int(amount_str)
            tx_id = self.service.add_transaction(date, type_, category, amount, memo, tags)
            if tx_id:
                print(f"[저장 완료] id={tx_id}")
                if type_ == 'expense':
                    warning = self.service.check_budget_warning(date)
                    if warning:
                        print(warning)
                return 0
            return 1

        # 대화형 모드: 인자가 부족하면 단계별 입력
        try:
            print("\n=== 거래 추가 ===")

            # ===== STEP 1: 날짜 입력 (YYYY-MM-DD 형식, 유효성 검증) =====
            date = self._input_date("날짜 (YYYY-MM-DD): ", required=True)

            # ===== STEP 2: 타입 입력 (반복하면서 검증) =====
            type_ = self._input_type("타입 income(i)/expense(e): ", required=True)

            # ===== STEP 3: 카테고리 입력 (반복하면서 검증) =====
            category = self._input_category("카테고리 (약자로 입력): ", type_filter=type_, required=True)

            # ===== STEP 4: 금액 입력 (반복하면서 검증) =====
            amount = self._input_int("금액 (양수): ", positive=True, required=True)

            # ===== STEP 5: 메모와 태그 입력 (선택사항) =====
            memo = input("메모(선택, 엔터 스킵): ").strip() or None
            tags = input("태그(쉼표로 구분, 엔터 스킵): ").strip() or None

            # ===== STEP 6: 입력 내용 확인 =====
            while True:
                print("\n=== 입력 내용 확인 ===")
                print(f"날짜: {date}")
                print(f"타입: {type_}")
                print(f"카테고리: {category}")
                print(f"금액: {amount:,}원")
                print(f"메모: {memo or '(없음)'}")
                print(f"태그: {tags or '(없음)'}")

                # ===== STEP 7: 사용자 확인 =====
                confirm = input("\n저장하시겠습니까? (y:저장/n:취소/e:수정): ").strip().lower()
                if confirm in ['y', 'yes']:
                    # 저장 처리
                    tx_id = self.service.add_transaction(date, type_, category, amount, memo, tags)
                    if tx_id:
                        print(f"[저장 완료] id={tx_id}")
                        if type_ == 'expense':
                            warning = self.service.check_budget_warning(date)
                            if warning:
                                print(warning)
                        return 0
                    else:
                        return 1
                elif confirm in ['n', 'no']:
                    print("[취소] 거래 추가가 취소되었습니다.")
                    return 0
                elif confirm in ['e', 'edit']:
                    # 수정할 필드 선택
                    print("\n수정할 필드를 선택하세요:")
                    print("1. 날짜 (연/월/일)")
                    print("2. 타입 (income/expense)")
                    print("3. 카테고리")
                    print("4. 금액")
                    print("5. 메모")
                    print("6. 태그")

                    edit_choice = self._input_choice("선택 (1-6): ", range(1, 7))

                    if edit_choice == 1:
                        date = self._input_date("날짜 (YYYY-MM-DD): ", required=True)
                    elif edit_choice == 2:
                        type_ = self._input_type("타입 income(i)/expense(e): ", required=True)
                    elif edit_choice == 3:
                        category = self._input_category("카테고리 (약자로 입력): ", type_filter=type_, required=True)
                    elif edit_choice == 4:
                        amount = self._input_int("금액 (양수): ", positive=True, required=True)
                    elif edit_choice == 5:
                        memo = input("메모 (선택, 엔터 스킵): ").strip() or None
                    elif edit_choice == 6:
                        tags = input("태그 (쉼표로 구분, 엔터 스킵): ").strip() or None
                else:
                    print("[오류] y, n, 또는 e를 입력하세요.")

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
