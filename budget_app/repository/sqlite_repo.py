"""SQLite 기반 저장소 구현"""
import sqlite3
import csv
from pathlib import Path
from typing import Generator, Optional, List
from ..models import Transaction, Category, Budget, RecurringTransaction
from ..decorators import measure_time
from .abstract import AbstractRepository


class SQLiteRepository(AbstractRepository):
    """SQLite + CSV 듀얼 저장소"""

    def __init__(self, data_dir: str = './data'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        self.db_path = self.data_dir / 'budget.db'
        self.transactions_csv = self.data_dir / 'transactions.csv'
        self.categories_csv = self.data_dir / 'categories.csv'
        self.budgets_csv = self.data_dir / 'budgets.csv'

        self.conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _init_db(self) -> None:
        """SQLite 데이터베이스 초기화"""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()

        # Transactions 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY,
                date TEXT NOT NULL,
                type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount INTEGER NOT NULL,
                memo TEXT,
                tags TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Categories 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                name TEXT PRIMARY KEY,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Budgets 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                month TEXT PRIMARY KEY,
                amount INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Recurring 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recurring (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount INTEGER NOT NULL,
                day INTEGER NOT NULL,
                memo TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 인덱스 생성
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON transactions(date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON transactions(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_type ON transactions(type)')

        self.conn.commit()
        self._init_csv_files()

    def _init_csv_files(self) -> None:
        """CSV 파일 초기화 (헤더만 생성)"""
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

    @measure_time
    def add_transaction(self, transaction: Transaction) -> None:
        """거래 추가 (SQLite + CSV 듀얼 저장)"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (id, date, type, category, amount, memo, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            transaction.id, transaction.date, transaction.type, transaction.category,
            transaction.amount, transaction.memo, transaction.tags
        ))
        self.conn.commit()

        # CSV에도 저장
        with open(self.transactions_csv, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'memo', 'tags'])
            writer.writerow(transaction.to_dict())

    def get_transaction(self, tx_id: str) -> Optional[Transaction]:
        """거래 조회"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM transactions WHERE id = ?', (tx_id,))
        row = cursor.fetchone()
        if row:
            return Transaction.from_dict(dict(row))
        return None

    def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
        """거래 스트리밍 (최신순)"""
        cursor = self.conn.cursor()
        query = 'SELECT * FROM transactions ORDER BY date DESC, id DESC'
        if limit:
            query += f' LIMIT {limit}'

        cursor.execute(query)
        for row in cursor.fetchall():
            yield Transaction.from_dict(dict(row))

    def search_transactions(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        category: Optional[str] = None,
        type_: Optional[str] = None,
        query: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> Generator[Transaction, None, None]:
        """거래 검색"""
        conditions = []
        params = []

        if from_date:
            conditions.append('date >= ?')
            params.append(from_date)
        if to_date:
            conditions.append('date <= ?')
            params.append(to_date)
        if category:
            conditions.append('category = ?')
            params.append(category)
        if type_:
            conditions.append('type = ?')
            params.append(type_)
        if query:
            conditions.append('memo LIKE ?')
            params.append(f'%{query}%')
        if tag:
            conditions.append('tags LIKE ?')
            params.append(f'%{tag}%')

        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        sql = f'SELECT * FROM transactions WHERE {where_clause} ORDER BY date DESC'

        cursor = self.conn.cursor()
        cursor.execute(sql, params)
        for row in cursor.fetchall():
            yield Transaction.from_dict(dict(row))

    def update_transaction(self, transaction: Transaction) -> bool:
        """거래 수정"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE transactions
            SET date = ?, type = ?, category = ?, amount = ?, memo = ?, tags = ?
            WHERE id = ?
        ''', (
            transaction.date, transaction.type, transaction.category,
            transaction.amount, transaction.memo, transaction.tags, transaction.id
        ))
        self.conn.commit()

        # CSV 전체 재작성
        self._rewrite_transactions_csv()
        return cursor.rowcount > 0

    def delete_transaction(self, tx_id: str) -> bool:
        """거래 삭제"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM transactions WHERE id = ?', (tx_id,))
        self.conn.commit()

        # CSV 전체 재작성
        self._rewrite_transactions_csv()
        return cursor.rowcount > 0

    def _rewrite_transactions_csv(self) -> None:
        """거래 CSV 전체 재작성"""
        with open(self.transactions_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'memo', 'tags'])
            writer.writeheader()
            for tx in self.stream_transactions():
                writer.writerow(tx.to_dict())

    def get_month_transactions(self, month: str) -> Generator[Transaction, None, None]:
        """월별 거래 조회 (YYYY-MM)"""
        from_date = f'{month}-01'
        year, month_num = map(int, month.split('-'))
        if month_num == 12:
            to_date = f'{year + 1}-01-01'
        else:
            to_date = f'{year}-{month_num + 1:02d}-01'

        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM transactions
            WHERE date >= ? AND date < ?
            ORDER BY date DESC
        ''', (from_date, to_date))

        for row in cursor.fetchall():
            yield Transaction.from_dict(dict(row))

    # ===== Category 메서드 =====

    def add_category(self, category: Category) -> None:
        """카테고리 추가"""
        cursor = self.conn.cursor()
        cursor.execute('INSERT OR IGNORE INTO categories (name, created_at) VALUES (?, ?)',
                       (category.name, category.created_at))
        self.conn.commit()

        # CSV에도 저장
        with open(self.categories_csv, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'created_at'])
            writer.writerow(category.to_dict())

    def get_categories(self) -> List[str]:
        """카테고리 목록"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT name FROM categories ORDER BY name')
        return [row[0] for row in cursor.fetchall()]

    def category_exists(self, name: str) -> bool:
        """카테고리 존재 확인"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT 1 FROM categories WHERE name = ?', (name,))
        return cursor.fetchone() is not None

    def category_in_use(self, name: str) -> bool:
        """카테고리 사용 중인지 확인"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT 1 FROM transactions WHERE category = ? LIMIT 1', (name,))
        return cursor.fetchone() is not None

    def delete_category(self, name: str) -> bool:
        """카테고리 삭제"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM categories WHERE name = ?', (name,))
        self.conn.commit()

        # CSV 전체 재작성
        self._rewrite_categories_csv()
        return cursor.rowcount > 0

    def _rewrite_categories_csv(self) -> None:
        """카테고리 CSV 전체 재작성"""
        with open(self.categories_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'created_at'])
            writer.writeheader()
            for name in self.get_categories():
                cursor = self.conn.cursor()
                cursor.execute('SELECT created_at FROM categories WHERE name = ?', (name,))
                row = cursor.fetchone()
                if row:
                    writer.writerow({'name': name, 'created_at': row[0]})

    # ===== Budget 메서드 =====

    def set_budget(self, budget: Budget) -> None:
        """예산 설정"""
        cursor = self.conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO budgets (month, amount, created_at) VALUES (?, ?, ?)',
                       (budget.month, budget.amount, budget.created_at))
        self.conn.commit()

        # CSV에도 저장
        with open(self.budgets_csv, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['month', 'amount', 'created_at'])
            writer.writerow(budget.to_dict())

    def get_budget(self, month: str) -> Optional[Budget]:
        """예산 조회"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM budgets WHERE month = ?', (month,))
        row = cursor.fetchone()
        if row:
            return Budget.from_dict(dict(row))
        return None

    # ===== Recurring 메서드 =====

    def add_recurring(self, rec: RecurringTransaction) -> None:
        """반복 거래 추가"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO recurring (id, type, category, amount, day, memo)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (rec.id, rec.type, rec.category, rec.amount, rec.day, rec.memo))
        self.conn.commit()

    def get_recurring_list(self) -> List[RecurringTransaction]:
        """반복 거래 목록"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM recurring ORDER BY id')
        return [RecurringTransaction.from_dict(dict(row)) for row in cursor.fetchall()]

    def delete_recurring(self, rec_id: str) -> bool:
        """반복 거래 삭제"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM recurring WHERE id = ?', (rec_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_next_recurring_id(self) -> str:
        """다음 반복 거래 ID 생성"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT id FROM recurring ORDER BY id DESC LIMIT 1')
        row = cursor.fetchone()
        if row:
            try:
                num = int(row[0].split('-')[1])
                return f"RC-{num + 1:06d}"
            except (IndexError, ValueError):
                pass
        return "RC-000001"

    def close(self) -> None:
        """연결 종료"""
        if self.conn:
            self.conn.close()
