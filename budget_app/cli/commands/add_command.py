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
                warning = self.service.check_budget_warning(date)
                if warning:
                    print(warning)
                return 0
            return 1

        # 대화형 모드: 인자가 부족하면 단계별 입력
        try:
            print("\n=== 거래 추가 ===")

            # ===== STEP 1: 날짜 입력 (년/월/일 각각, 반복하면서 검증) =====
            year = None
            while not year:
                year_input = input("연(YYYY): ").strip()
                if year_input.isdigit() and len(year_input) == 4:
                    year = year_input
                else:
                    print("[오류] 연은 4자리 숫자여야 합니다.")

            month = None
            while not month:
                month_input = input("월(MM): ").strip()
                if month_input.isdigit() and len(month_input) == 2:
                    month = month_input
                else:
                    print("[오류] 월은 2자리 숫자여야 합니다.")

            day = None
            while not day:
                day_input = input("일(DD): ").strip()
                if day_input.isdigit() and len(day_input) == 2:
                    day = day_input
                else:
                    print("[오류] 일은 2자리 숫자여야 합니다.")

            date = f"{year}-{month}-{day}"

            # ===== STEP 2: 타입 입력 (반복하면서 검증) =====
            type_ = None
            while not type_:
                type_input = input("타입(income(i)/expense(e)): ").strip().lower()
                # 약자로 입력받은 경우 전체 이름으로 변환
                if type_input in self.TYPE_ABBR_MAP:
                    type_input = self.TYPE_ABBR_MAP[type_input]

                if type_input in ['income', 'expense']:
                    type_ = type_input
                else:
                    print("[오류] 타입은 'income'(i) 또는 'expense'(e)여야 합니다.")

            # ===== STEP 3: 카테고리 입력 (반복하면서 검증) =====
            categories = self.service.get_categories(type_=type_)
            abbr_map = self._get_category_abbr_map()

            print(f"등록된 카테고리: {self._format_categories_with_abbr(categories)}")
            category = None
            while not category:
                category_input = input("카테고리 (약자로 입력): ").strip().lower()
                # 약자로 입력받은 경우 전체 이름으로 변환
                if category_input in abbr_map:
                    category_input = abbr_map[category_input]

                if self.service.repo.category_exists(category_input):
                    category = category_input
                else:
                    print(f"[오류] 등록되지 않은 카테고리입니다: {category_input}")

            # ===== STEP 4: 금액 입력 (반복하면서 검증) =====
            amount = None
            while not amount:
                try:
                    amount_input = input("금액(양수): ").strip()
                    amount_val = int(amount_input)
                    if amount_val <= 0:
                        print("[오류] 금액은 양수여야 합니다.")
                    else:
                        amount = amount_val
                except ValueError:
                    print("[오류] 금액은 숫자여야 합니다.")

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
                        # 예산 초과 경고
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

                    choice = input("선택 (1-6): ").strip()

                    if choice == '1':
                        date = None
                        while not date:
                            date_input = input("날짜(YYYY-MM-DD): ").strip()
                            if self._validate_date(date_input):
                                date = date_input
                            else:
                                print("[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
                    elif choice == '2':
                        type_ = None
                        while not type_:
                            type_input = input("타입(income/expense): ").strip().lower()
                            if type_input in ['income', 'expense']:
                                type_ = type_input
                            else:
                                print("[오류] 타입은 'income' 또는 'expense'여야 합니다.")
                        # 타입이 변경되면 카테고리도 갱신
                        categories = self.service.get_categories(type_=type_)
                        print(f"등록된 카테고리: {', '.join(categories)}")
                    elif choice == '3':
                        category = None
                        while not category:
                            category_input = input("카테고리: ").strip()
                            if self.service.repo.category_exists(category_input):
                                category = category_input
                            else:
                                print(f"[오류] 등록되지 않은 카테고리입니다: {category_input}")
                    elif choice == '4':
                        amount = None
                        while not amount:
                            try:
                                amount_input = input("금액(양수): ").strip()
                                amount_val = int(amount_input)
                                if amount_val <= 0:
                                    print("[오류] 금액은 양수여야 합니다.")
                                else:
                                    amount = amount_val
                            except ValueError:
                                print("[오류] 금액은 숫자여야 합니다.")
                    elif choice == '5':
                        memo = input("메모(선택, 엔터 스킵): ").strip() or None
                    elif choice == '6':
                        tags = input("태그(쉼표로 구분, 엔터 스킵): ").strip() or None
                    else:
                        print("[오류] 1-6 사이의 숫자를 입력하세요.")
                else:
                    print("[오류] y, n, 또는 e를 입력하세요.")

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
