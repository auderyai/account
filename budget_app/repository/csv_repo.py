"""CSV 기반 저장소 구현 (import/export 최적화)"""
import csv
import tempfile
import os
from pathlib import Path
from typing import Generator, Optional, List
from ..models import Transaction, Category, Budget
from .abstract import AbstractRepository


class CSVRepository(AbstractRepository):
    """CSV 기반 저장소 (import/export 전담)"""

    def __init__(self, data_dir: str = './data'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        self.transactions_csv = self.data_dir / 'transactions.csv'
        self.categories_csv = self.data_dir / 'categories.csv'
        self.budgets_csv = self.data_dir / 'budgets.csv'

        self._init_csv_files()

    def _init_csv_files(self) -> None:
        """CSV 파일 초기화"""
        if not self.transactions_csv.exists():
            with open(self.transactions_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'memo', 'tags'])
                writer.writeheader()

        if not self.categories_csv.exists():
            with open(self.categories_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['name', 'created_at'])
                writer.writeheader()

        if not self.budgets_csv.exists():
            with open(self.budgets_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['month', 'amount', 'created_at'])
                writer.writeheader()

    # ===== Transaction 메서드 =====

    def add_transaction(self, transaction: Transaction) -> None:
        """거래 추가"""
        with open(self.transactions_csv, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'memo', 'tags'])
            writer.writerow(transaction.to_dict())

    def get_transaction(self, tx_id: str) -> Optional[Transaction]:
        """거래 조회"""
        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == tx_id:
                    return Transaction.from_dict(row)
        return None

    def stream_forward(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
        """순차 스트리밍 (파일 순서 그대로, 정렬 없음, 메모리 절감)
        집계(합계, 카운트 등) 용도로 사용 — 정렬이 필요 없는 경우"""
        count = 0
        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if limit and count >= limit:
                    break
                yield Transaction.from_dict(row)
                count += 1

    def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
        """거래 스트리밍 (최신순 — 정렬 필요하므로 전체 로드)"""
        transactions = []
        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                transactions.append(Transaction.from_dict(row))

        transactions.sort(key=lambda x: (x.date, x.id), reverse=True)

        count = 0
        for tx in transactions:
            if limit and count >= limit:
                break
            yield tx
            count += 1

    def search_transactions(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        category: Optional[str] = None,
        type_: Optional[str] = None,
        query: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> Generator[Transaction, None, None]:
        """거래 검색 (순차 yield — 필터만 적용, 정렬은 호출자가 처리)"""
        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                tx = Transaction.from_dict(row)

                if from_date and tx.date < from_date:
                    continue
                if to_date and tx.date > to_date:
                    continue
                if category and tx.category != category:
                    continue
                if type_ and tx.type != type_:
                    continue
                if query and (not tx.memo or query not in tx.memo):
                    continue
                if tag and (not tx.tags or tag not in tx.tags):
                    continue

                yield tx

    def _atomic_rewrite(self, rows: list[dict]) -> None:
        """임시 파일에 작성 후 원자적으로 기존 파일 교체"""
        fieldnames = ['id', 'date', 'type', 'category', 'amount', 'memo', 'tags']
        dir_path = os.path.dirname(self.transactions_csv)

        fd, tmp_path = tempfile.mkstemp(dir=dir_path, suffix='.tmp')
        try:
            with os.fdopen(fd, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            os.replace(tmp_path, self.transactions_csv)
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

    def update_transaction(self, transaction: Transaction) -> bool:
        """거래 수정 (임시 파일 → 원자적 교체)"""
        found = False
        updated_rows = []

        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == transaction.id:
                    updated_rows.append(transaction.to_dict())
                    found = True
                else:
                    updated_rows.append(row)

        if found:
            self._atomic_rewrite(updated_rows)

        return found

    def delete_transaction(self, tx_id: str) -> bool:
        """거래 삭제 (임시 파일 → 원자적 교체)"""
        found = False
        updated_rows = []

        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] != tx_id:
                    updated_rows.append(row)
                else:
                    found = True

        if found:
            self._atomic_rewrite(updated_rows)

        return found

    def get_month_transactions(self, month: str) -> Generator[Transaction, None, None]:
        """월별 거래 조회 (순차 yield — 집계 용도, 정렬 불필요)"""
        from_date = f'{month}-01'
        year, month_num = map(int, month.split('-'))
        if month_num == 12:
            to_date = f'{year + 1}-01-01'
        else:
            to_date = f'{year}-{month_num + 1:02d}-01'

        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                tx = Transaction.from_dict(row)
                if from_date <= tx.date < to_date:
                    yield tx

    # ===== Category 메서드 =====

    def add_category(self, category: Category) -> None:
        """카테고리 추가"""
        # 중복 확인
        if not self.category_exists(category.name):
            with open(self.categories_csv, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['name', 'created_at'])
                writer.writerow(category.to_dict())

    def get_categories(self) -> List[str]:
        """카테고리 목록"""
        categories = []
        with open(self.categories_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                categories.append(row['name'])
        return sorted(categories)

    def category_exists(self, name: str) -> bool:
        """카테고리 존재 확인"""
        with open(self.categories_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['name'] == name:
                    return True
        return False

    def category_in_use(self, name: str) -> bool:
        """카테고리 사용 중인지 확인"""
        with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['category'] == name:
                    return True
        return False

    def delete_category(self, name: str) -> bool:
        """카테고리 삭제"""
        found = False
        updated_rows = []

        with open(self.categories_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['name'] != name:
                    updated_rows.append(row)
                else:
                    found = True

        if found:
            with open(self.categories_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['name', 'created_at'])
                writer.writeheader()
                writer.writerows(updated_rows)

        return found

    # ===== Budget 메서드 =====

    def set_budget(self, budget: Budget) -> None:
        """예산 설정"""
        found = False
        updated_rows = []

        # 기존 예산 조회
        with open(self.budgets_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['month'] == budget.month:
                    updated_rows.append(budget.to_dict())
                    found = True
                else:
                    updated_rows.append(row)

        if found:
            with open(self.budgets_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['month', 'amount', 'created_at'])
                writer.writeheader()
                writer.writerows(updated_rows)
        else:
            with open(self.budgets_csv, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['month', 'amount', 'created_at'])
                writer.writerow(budget.to_dict())

    def get_budget(self, month: str) -> Optional[Budget]:
        """예산 조회"""
        with open(self.budgets_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['month'] == month:
                    return Budget.from_dict(row)
        return None

    def close(self) -> None:
        """리소스 종료 (CSV는 필요 없음)"""
        pass
