"""CLI 명령어 핸들러 (10가지 기능)"""
import sys
from typing import Optional
from ..service import BudgetService
from .parser import parse_args


class CLIHandler:
    """CLI 명령어 처리"""

    # 타입 약자 매핑
    TYPE_ABBR_MAP = {'i': 'income', 'e': 'expense'}

    def __init__(self, service: BudgetService):
        self.service = service

    def handle_command(self, argv: list) -> int:
        """명령어 처리 (종료 코드 반환)"""
        if not argv:
            self.print_help()
            return 0

        parser = parse_args(argv)
        command = parser.command

        if command == 'add':
            return self.cmd_add()
        elif command == 'list':
            return self.cmd_list(parser)
        elif command == 'search':
            return self.cmd_search(parser)
        elif command == 'summary':
            return self.cmd_summary(parser)
        elif command == 'budget':
            return self.cmd_budget(parser)
        elif command == 'category':
            return self.cmd_category(parser)
        elif command == 'update':
            return self.cmd_update(parser)
        elif command == 'delete':
            return self.cmd_delete(parser)
        elif command == 'import':
            return self.cmd_import(parser)
        elif command == 'export':
            return self.cmd_export(parser)
        elif command in ['-help', '--help', 'help']:
            self.print_help()
            return 0
        else:
            print(f"[오류] 알 수 없는 명령어: {command}")
            print("[힌트] 'python -m budget_app -help' 로 도움말을 확인하세요.")
            return 1

    # ===== 10가지 명령어 =====

    def _get_category_abbr_map(self) -> dict:
        """카테고리 약자 매핑"""
        return {
            'bp': 'bond_profit', 'bo': 'bonus', 'bz': 'business_profit',
            'in': 'interest', 'sa': 'salary', 'st': 'stock_profit',
            'en': 'entertainment', 'fo': 'food', 'he': 'healthcare',
            'ot': 'other', 're': 'rent', 'tr': 'transport', 'ut': 'utilities'
        }

    def _format_categories_with_abbr(self, categories: list) -> str:
        """카테고리를 약자와 함께 표시"""
        abbr_map = self._get_category_abbr_map()
        reverse_abbr = {v: k for k, v in abbr_map.items()}
        formatted = []
        for cat in categories:
            abbr = reverse_abbr.get(cat, cat[:2])
            formatted.append(f"{cat}({abbr})")
        return ", ".join(formatted)

    def cmd_add(self) -> int:
        """거래 추가 (대화형, 단계별 검증)"""
        try:
            print("\n=== 거래 추가 ===")

            # 1. 날짜 입력 (년/월/일 각각, 반복하면서 검증)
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

            # 2. 타입 입력 (반복하면서 검증)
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

            # 3. 카테고리 입력 (반복하면서 검증)
            categories = self.service.get_categories(type_=type_)
            abbr_map = self._get_category_abbr_map()
            reverse_abbr = {v: k for k, v in abbr_map.items()}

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

            # 4. 금액 입력 (반복하면서 검증)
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

            # 5. 메모와 태그 입력
            memo = input("메모(선택, 엔터 스킵): ").strip() or None
            tags = input("태그(쉼표로 구분, 엔터 스킵): ").strip() or None

            # 6. 입력 내용 확인
            while True:
                print("\n=== 입력 내용 확인 ===")
                print(f"날짜: {date}")
                print(f"타입: {type_}")
                print(f"카테고리: {category}")
                print(f"금액: {amount:,}원")
                print(f"메모: {memo or '(없음)'}")
                print(f"태그: {tags or '(없음)'}")

                # 7. 사용자 확인
                confirm = input("\n저장하시겠습니까? (y:저장/n:취소/e:수정): ").strip().lower()
                if confirm in ['y', 'yes']:
                    # 저장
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
                    print("[오류] y, n, 또는 수정을 입력하세요.")

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def _validate_date(self, date_str: str) -> bool:
        """날짜 형식 검증"""
        try:
            from datetime import datetime
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def cmd_list(self, parser) -> int:
        """거래 목록 조회"""
        try:
            limit = int(parser.get('limit', 10))
            transactions = self.service.get_transactions(limit=limit)

            if not transactions:
                print("[정보] 거래가 없습니다.")
                return 0

            print(f"\n거래 목록 (최신순, 최대 {limit}개):")
            print("-" * 80)
            for tx in transactions:
                memo_str = f" | {tx.memo}" if tx.memo else ""
                tags_str = f" [{tx.tags}]" if tx.tags else ""
                print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}{tags_str}")
            print("-" * 80)
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_search(self, parser) -> int:
        """거래 검색"""
        try:
            from_date = parser.get('from')
            to_date = parser.get('to')
            category = parser.get('category')
            type_ = parser.get('type')
            query = parser.get('q')
            tag = parser.get('tag')

            # 카테고리 약자 변환
            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            # 타입 약자 변환
            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

            transactions = self.service.search_transactions(
                from_date=from_date,
                to_date=to_date,
                category=category,
                type_=type_,
                query=query,
                tag=tag,
            )

            if not transactions:
                print("[정보] 검색 결과가 없습니다.")
                return 0

            print(f"\n검색 결과 ({len(transactions)}개):")
            print("-" * 80)
            for tx in transactions:
                memo_str = f" | {tx.memo}" if tx.memo else ""
                print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}")
            print("-" * 80)
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_summary(self, parser) -> int:
        """월별 요약"""
        try:
            month = parser.get('month')
            if not month:
                print("[오류] -month YYYY-MM 옵션이 필수입니다.")
                return 1

            top_n = int(parser.get('top', 5))
            summary = self.service.get_month_summary(month, top_n=top_n)

            print(f"\n=== {summary['month']} 월별 요약 ===")
            print(f"총 수입: {summary['income']:,}원")
            print(f"총 지출: {summary['expense']:,}원")
            print(f"잔액: {summary['balance']:,}원")

            if summary['budget']:
                budget = summary['budget']
                rate = budget['rate']
                status = "초과" if budget['exceeded'] else "정상"
                print(f"\n예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]")
                if budget['exceeded']:
                    excess = budget['used'] - budget['amount']
                    print(f"[경고] 예산을 {excess:,}원 초과했습니다!")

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

    def cmd_budget(self, parser) -> int:
        """예산 설정/조회"""
        try:
            sub_cmd = parser.sub_command
            if sub_cmd == 'set':
                month = parser.get('month')
                amount = parser.get('amount')
                if not month or not amount:
                    print("[오류] -month YYYY-MM -amount <금액> 옵션이 필수입니다.")
                    return 1
                self.service.set_budget(month, int(amount))
                print(f"[저장 완료] {month} 예산 {int(amount):,}원")
                return 0
            else:
                print("[오류] 'budget set' 형식으로 사용하세요.")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_category(self, parser) -> int:
        """카테고리 관리"""
        try:
            sub_cmd = parser.sub_command
            if sub_cmd == 'add':
                name = input("카테고리명: ").strip()
                self.service.add_category(name)
                print(f"[저장 완료] category={name}")
                return 0
            elif sub_cmd == 'list':
                categories = self.service.get_categories()
                print("\n등록된 카테고리:")
                for cat in categories:
                    print(f"- {cat}")
                return 0
            elif sub_cmd == 'remove':
                name = input("삭제할 카테고리명: ").strip()
                self.service.delete_category(name)
                print(f"[삭제 완료] {name}")
                return 0
            else:
                print("[오류] 'category add/list/remove' 형식으로 사용하세요.")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_update(self, parser) -> int:
        """거래 수정 (옵션 기반)"""
        try:
            tx_id = parser.get('id')
            if not tx_id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            # 선택적 필드
            date = parser.get('date')
            type_ = parser.get('type')
            category = parser.get('category')
            amount = parser.get('amount')
            memo = parser.get('memo')
            tags = parser.get('tags')

            # 형식 변환
            if amount:
                amount = int(amount)

            # 카테고리 약자 변환
            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            # 타입 약자 변환
            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

            success = self.service.update_transaction(
                tx_id, date=date, type_=type_, category=category,
                amount=amount, memo=memo, tags=tags
            )

            if success:
                print(f"[수정 완료] {tx_id}")
                return 0
            else:
                print(f"[오류] 거래를 찾을 수 없습니다: {tx_id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_delete(self, parser) -> int:
        """거래 삭제"""
        try:
            tx_id = parser.get('id')
            if not tx_id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            success = self.service.delete_transaction(tx_id)
            if success:
                print(f"[삭제 완료] {tx_id}")
                return 0
            else:
                print(f"[오류] 거래를 찾을 수 없습니다: {tx_id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_import(self, parser) -> int:
        """거래 가져오기"""
        try:
            from_path = parser.get('from')
            if not from_path:
                print("[오류] -from <csv파일> 옵션이 필수입니다.")
                return 1

            imported, skipped = self.service.import_transactions(from_path)
            print(f"[완료] {from_path} (imported={imported}, skipped={skipped})")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    def cmd_export(self, parser) -> int:
        """거래 내보내기"""
        try:
            out_path = parser.get('out')
            if not out_path:
                print("[오류] -out <csv파일> 옵션이 필수입니다.")
                return 1

            month = parser.get('month')
            from_date = parser.get('from')
            to_date = parser.get('to')

            count = self.service.export_transactions(out_path, month=month, from_date=from_date, to_date=to_date)
            print(f"[완료] {out_path} ({count} records)")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1

    # ===== 헬퍼 메서드 =====

    def print_help(self) -> None:
        """도움말 출력"""
        help_text = """
=== 가계부 애플리케이션 ===

사용법: python -m budget_app <command> [options]

명령어:
  add                    거래 추가 (대화형)
  list [--limit N]       거래 목록 (기본: 10)
  search [옵션들]        거래 검색
    -from DATE           시작 날짜 (YYYY-MM-DD)
    -to DATE             종료 날짜 (YYYY-MM-DD)
    -category CAT        카테고리
    -type TYPE           income/expense
    -q QUERY             메모 검색
    -tag TAG             태그 검색
  summary -month YYYY-MM [-top N]
                         월별 요약 (기본 TOP 5)
  budget set -month YYYY-MM -amount 금액
                         예산 설정
  category               카테고리 관리
    add                  카테고리 추가
    list                 카테고리 목록
    remove               카테고리 삭제
  update -id ID [옵션]   거래 수정
  delete -id ID          거래 삭제
  import -from CSV       CSV 가져오기
  export -out CSV        CSV 내보내기
    [-month YYYY-MM]     월별 내보내기
    [-from DATE -to DATE] 기간별 내보내기

옵션:
  -help, --help          도움말 출력
  --gui                  GUI 모드 실행
  --hybrid               GUI + CLI 하이브리드 모드

예시:
  python -m budget_app add
  python -m budget_app list --limit 20
  python -m budget_app search -category food -from 2024-01-01
  python -m budget_app summary -month 2024-01 -top 3
  python -m budget_app delete -id TX-000001
"""
        print(help_text)
