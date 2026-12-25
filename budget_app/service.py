"""비즈니스 로직 계층 (CLI + GUI 공유)"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from .models import Transaction, Category, Budget, RecurringTransaction
from .repository.abstract import AbstractRepository
from .decorators import handle_exceptions, measure_time


class BudgetService:
    """가계부 비즈니스 로직"""

    def __init__(self, repository: AbstractRepository):
        self.repo = repository
        self._init_default_categories()

    def _init_default_categories(self) -> None:
        """기본 카테고리 초기화"""
        # income 카테고리
        income_categories = ['salary', 'bonus', 'interest', 'stock_profit', 'bond_profit', 'business_profit']
        # expense 카테고리
        expense_categories = ['food', 'transport', 'rent', 'utilities', 'entertainment', 'healthcare', 'other']

        default_categories = income_categories + expense_categories
        for cat_name in default_categories:
            if not self.repo.category_exists(cat_name):
                self.repo.add_category(Category(name=cat_name))

    # ===== Transaction 관련 =====

    def get_current_balance(self) -> int:
        """현재 잔액 계산"""
        balance = 0
        for tx in self.get_transactions(limit=None):
            if tx.type == 'income':
                balance += tx.amount
            else:
                balance -= tx.amount
        return balance

    def check_budget_warning(self, date: str) -> Optional[str]:
        """예산 초과 경고 메시지 반환 (expense 거래 추가 후 호출)"""
        # 날짜에서 월 추출 (YYYY-MM-DD -> YYYY-MM)
        month = date[:7]

        summary = self.get_month_summary(month)
        budget = summary['budget']

        if budget and budget['exceeded']:
            excess = budget['used'] - budget['amount']
            rate = budget['rate']
            return f"[경고] 예산을 초과했습니다! 초과액: {excess:,}원 (초과율: {rate:.1f}%)"

        return None

    def add_transaction(
        self,
        date: str,
        type_: str,
        category: str,
        amount: int,
        memo: Optional[str] = None,
        tags: Optional[str] = None,
    ) -> Optional[str]:
        """거래 추가"""
        # 입력 검증
        try:
            input_date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError(f"날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
        if input_date > datetime.now().date():
            raise ValueError(f"미래 날짜는 입력할 수 없습니다: {date} (오늘: {datetime.now().strftime('%Y-%m-%d')})")
        if type_ not in ['income', 'expense']:
            raise ValueError(f"타입은 'income' 또는 'expense'여야 합니다.")
        if amount <= 0:
            raise ValueError(f"금액은 양수여야 합니다.")
        if not self.repo.category_exists(category):
            raise ValueError(f"등록되지 않은 카테고리입니다: {category}")

        # 잔액 검증: expense 거래는 현재 잔액을 초과할 수 없음
        if type_ == 'expense':
            current_balance = self.get_current_balance()
            if current_balance < amount:
                shortage = amount - current_balance
                raise ValueError(f"잔액이 부족합니다. 현재 잔액: {current_balance:,}원, 부족액: {shortage:,}원")

        # ID 생성
        tx_id = self._generate_transaction_id()

        # 거래 생성 및 저장
        tx = Transaction(
            id=tx_id,
            date=date,
            type=type_,
            category=category,
            amount=amount,
            memo=memo,
            tags=tags,
        )
        self.repo.add_transaction(tx)
        return tx_id

    @measure_time
    def get_transactions(self, limit: Optional[int] = None) -> List[Transaction]:
        """거래 목록 조회 (최신순)"""
        return list(self.repo.stream_transactions(limit=limit))

    @measure_time
    def search_transactions(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        category: Optional[str] = None,
        type_: Optional[str] = None,
        query: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> List[Transaction]:
        """거래 검색 (최신순 정렬)"""
        results = list(self.repo.search_transactions(
            from_date=from_date,
            to_date=to_date,
            category=category,
            type_=type_,
            query=query,
            tag=tag,
        ))
        results.sort(key=lambda x: (x.date, x.id), reverse=True)
        return results

    def update_transaction(
        self,
        tx_id: str,
        date: Optional[str] = None,
        type_: Optional[str] = None,
        category: Optional[str] = None,
        amount: Optional[int] = None,
        memo: Optional[str] = None,
        tags: Optional[str] = None,
    ) -> bool:
        """거래 수정"""
        tx = self.repo.get_transaction(tx_id)
        if not tx:
            raise ValueError(f"거래를 찾을 수 없습니다: {tx_id}")

        # 필드 업데이트 (None이면 기존 값 유지)
        if date:
            try:
                input_date = datetime.strptime(date, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError(f"날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
            if input_date > datetime.now().date():
                raise ValueError(f"미래 날짜는 입력할 수 없습니다: {date} (오늘: {datetime.now().strftime('%Y-%m-%d')})")
            tx.date = date
        if type_:
            if type_ not in ['income', 'expense']:
                raise ValueError(f"타입은 'income' 또는 'expense'여야 합니다.")
            tx.type = type_
        if category:
            if not self.repo.category_exists(category):
                raise ValueError(f"등록되지 않은 카테고리입니다: {category}")
            tx.category = category
        if amount is not None:
            if amount <= 0:
                raise ValueError(f"금액은 양수여야 합니다.")
            tx.amount = amount
        if memo is not None:
            tx.memo = memo
        if tags is not None:
            tx.tags = tags

        return self.repo.update_transaction(tx)

    def delete_transaction(self, tx_id: str) -> bool:
        """거래 삭제"""
        tx = self.repo.get_transaction(tx_id)
        if not tx:
            raise ValueError(f"거래를 찾을 수 없습니다: {tx_id}")
        return self.repo.delete_transaction(tx_id)

    # ===== Category 관련 =====

    def add_category(self, name: str) -> bool:
        """카테고리 추가"""
        if self.repo.category_exists(name):
            raise ValueError(f"이미 존재하는 카테고리입니다: {name}")
        self.repo.add_category(Category(name=name))
        return True

    def get_categories(self, type_: Optional[str] = None) -> List[str]:
        """카테고리 목록 조회"""
        all_categories = self.repo.get_categories()

        if type_ is None:
            return all_categories

        # 타입별 카테고리 분류
        income_categories = ['salary', 'bonus', 'interest', 'stock_profit', 'bond_profit', 'business_profit']
        expense_categories = ['food', 'transport', 'rent', 'utilities', 'entertainment', 'healthcare', 'other']

        if type_ == 'income':
            return [cat for cat in all_categories if cat in income_categories]
        elif type_ == 'expense':
            return [cat for cat in all_categories if cat in expense_categories]

        return all_categories

    def delete_category(self, name: str) -> bool:
        """카테고리 삭제"""
        if not self.repo.category_exists(name):
            raise ValueError(f"존재하지 않는 카테고리입니다: {name}")
        if self.repo.category_in_use(name):
            raise ValueError(f"사용 중인 카테고리는 삭제할 수 없습니다: {name}")
        return self.repo.delete_category(name)

    # ===== Budget 관련 =====

    def set_budget(self, month: str, amount: int) -> bool:
        """예산 설정"""
        if not self._validate_month(month):
            raise ValueError(f"월 형식이 올바르지 않습니다 (YYYY-MM).")
        if amount <= 0:
            raise ValueError(f"예산은 양수여야 합니다.")

        budget = Budget(month=month, amount=amount)
        self.repo.set_budget(budget)
        return True

    def get_budget(self, month: str) -> Optional[Budget]:
        """예산 조회"""
        return self.repo.get_budget(month)

    # ===== Summary 관련 =====

    @measure_time
    def get_month_summary(self, month: str, top_n: int = 5) -> Dict[str, Any]:
        """월별 요약"""
        if not self._validate_month(month):
            raise ValueError(f"월 형식이 올바르지 않습니다 (YYYY-MM).")

        total_income = 0
        total_expense = 0
        category_expenses: Dict[str, int] = {}

        for tx in self.repo.get_month_transactions(month):
            if tx.type == 'income':
                total_income += tx.amount
            elif tx.type == 'expense':
                total_expense += tx.amount
                category_expenses[tx.category] = category_expenses.get(tx.category, 0) + tx.amount

        # 카테고리 TOP N 정렬
        sorted_categories = sorted(category_expenses.items(), key=lambda x: x[1], reverse=True)[:top_n]

        # 예산 조회
        budget = self.repo.get_budget(month)
        budget_usage = None
        if budget:
            budget_usage = {
                'amount': budget.amount,
                'used': total_expense,
                'rate': (total_expense / budget.amount * 100) if budget.amount > 0 else 0,
                'exceeded': total_expense > budget.amount,
            }

        return {
            'month': month,
            'income': total_income,
            'expense': total_expense,
            'balance': total_income - total_expense,
            'category_top': sorted_categories,
            'budget': budget_usage,
        }

    # ===== Import/Export 관련 =====

    def export_transactions(
        self,
        output_path: str,
        month: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> int:
        """거래 내보내기 (CSV)"""
        import csv
        from pathlib import Path

        # 조건에 따라 거래 조회
        if month:
            transactions = list(self.repo.get_month_transactions(month))
        elif from_date and to_date:
            transactions = self.search_transactions(from_date=from_date, to_date=to_date)
        else:
            raise ValueError("월(-month) 또는 기간(-from, -to)을 지정해야 합니다.")

        # CSV 파일에 저장
        output_file = Path(output_path)
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'memo', 'tags'])
            writer.writeheader()
            for tx in transactions:
                writer.writerow(tx.to_dict())

        return len(transactions)

    def import_transactions(self, input_path: str) -> Tuple[int, int, List[Dict[str, Any]]]:
        """거래 가져오기 (CSV) — 부분 성공 허용, 깨진 행 리포트 반환"""
        import csv
        from pathlib import Path

        input_file = Path(input_path)
        if not input_file.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {input_path}")

        imported = 0
        skipped = 0
        error_report: List[Dict[str, Any]] = []

        with open(input_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for line_num, row in enumerate(reader, start=2):
                try:
                    tx = Transaction.from_dict(row)
                    if self.repo.get_transaction(tx.id):
                        skipped += 1
                        error_report.append({
                            'line': line_num,
                            'id': row.get('id', '?'),
                            'reason': '중복 ID (이미 존재)',
                        })
                        continue
                    self.repo.add_transaction(tx)
                    imported += 1
                except Exception as e:
                    skipped += 1
                    error_report.append({
                        'line': line_num,
                        'id': row.get('id', '?'),
                        'reason': str(e),
                    })

        return imported, skipped, error_report

    # ===== Recurring 관련 =====

    def add_recurring(self, type_: str, category: str, amount: int, day: int,
                      memo: Optional[str] = None) -> str:
        """반복 거래 등록"""
        if type_ not in ['income', 'expense']:
            raise ValueError("타입은 'income' 또는 'expense'여야 합니다.")
        if not self.repo.category_exists(category):
            raise ValueError(f"등록되지 않은 카테고리입니다: {category}")
        if amount <= 0:
            raise ValueError("금액은 양수여야 합니다.")
        if day < 1 or day > 28:
            raise ValueError("일자는 1~28 범위여야 합니다.")

        rec_id = self.repo.get_next_recurring_id()
        rec = RecurringTransaction(id=rec_id, type=type_, category=category,
                                   amount=amount, day=day, memo=memo)
        self.repo.add_recurring(rec)
        return rec_id

    def get_recurring_list(self) -> List[RecurringTransaction]:
        """반복 거래 목록"""
        return self.repo.get_recurring_list()

    def delete_recurring(self, rec_id: str) -> bool:
        """반복 거래 삭제"""
        return self.repo.delete_recurring(rec_id)

    def generate_recurring(self, month: str) -> int:
        """특정 월에 반복 거래 자동 생성, 생성 건수 반환"""
        import calendar
        year, month_num = map(int, month.split('-'))
        max_day = calendar.monthrange(year, month_num)[1]

        recurring_list = self.repo.get_recurring_list()
        generated = 0
        for rec in recurring_list:
            day = min(rec.day, max_day)
            date = f"{year}-{month_num:02d}-{day:02d}"

            # 미래 날짜면 건너뜀
            if datetime.strptime(date, '%Y-%m-%d').date() > datetime.now().date():
                continue

            # 중복 방지: 같은 월에 같은 반복 ID 메모가 있으면 건너뜀
            tag_marker = f"recurring:{rec.id}"
            existing = self.search_transactions(
                from_date=f"{month}-01",
                to_date=f"{month}-{max_day:02d}",
                tag=tag_marker,
            )
            if existing:
                continue

            self.add_transaction(
                date=date, type_=rec.type, category=rec.category,
                amount=rec.amount, memo=rec.memo, tags=tag_marker,
            )
            generated += 1
        return generated

    # ===== 헬퍼 메서드 =====

    def _validate_date(self, date_str: str) -> bool:
        """날짜 형식 검증 (YYYY-MM-DD) + 미래 날짜 차단"""
        try:
            input_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            if input_date > datetime.now().date():
                return False
            return True
        except ValueError:
            return False

    def _validate_month(self, month_str: str) -> bool:
        """월 형식 검증 (YYYY-MM)"""
        try:
            datetime.strptime(month_str, '%Y-%m')
            return True
        except ValueError:
            return False

    def _generate_transaction_id(self) -> str:
        """거래 ID 생성 (TX-000001 형식)"""
        # 현재 최대 ID 조회
        max_num = 0
        for tx in self.repo.stream_transactions():
            if tx.id.startswith('TX-'):
                try:
                    num = int(tx.id.split('-')[1])
                    max_num = max(max_num, num)
                except (IndexError, ValueError):
                    pass

        return f"TX-{max_num + 1:06d}"

    def close(self) -> None:
        """리소스 정리"""
        self.repo.close()
