"""데이터 모델 (dataclass 기반)"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Transaction:
    """거래 내역 모델"""
    id: str                    # 유일한 식별자 (TX-000001 형식)
    date: str                  # YYYY-MM-DD
    type: str                  # 'income' 또는 'expense'
    category: str              # 등록된 카테고리명
    amount: int                # 양수 (원)
    memo: Optional[str] = None # 메모 (선택)
    tags: Optional[str] = None # 쉼표로 구분된 태그 (선택)

    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {
            'id': self.id,
            'date': self.date,
            'type': self.type,
            'category': self.category,
            'amount': self.amount,
            'memo': self.memo or '',
            'tags': self.tags or '',
        }

    @staticmethod
    def from_dict(data: dict) -> 'Transaction':
        """딕셔너리에서 생성"""
        return Transaction(
            id=data['id'],
            date=data['date'],
            type=data['type'],
            category=data['category'],
            amount=int(data['amount']),
            memo=data.get('memo') or None,
            tags=data.get('tags') or None,
        )


@dataclass
class Category:
    """카테고리 모델"""
    name: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {'name': self.name, 'created_at': self.created_at}

    @staticmethod
    def from_dict(data: dict) -> 'Category':
        """딕셔너리에서 생성"""
        return Category(
            name=data['name'],
            created_at=data.get('created_at', datetime.now().isoformat()),
        )


@dataclass
class RecurringTransaction:
    """반복 거래 모델 (월급/월세 등)"""
    id: str                    # 반복 거래 ID (RC-000001)
    type: str                  # 'income' 또는 'expense'
    category: str              # 카테고리
    amount: int                # 금액
    day: int                   # 매월 발생 일자 (1~28)
    memo: Optional[str] = None # 메모

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'type': self.type,
            'category': self.category,
            'amount': self.amount,
            'day': self.day,
            'memo': self.memo or '',
        }

    @staticmethod
    def from_dict(data: dict) -> 'RecurringTransaction':
        return RecurringTransaction(
            id=data['id'],
            type=data['type'],
            category=data['category'],
            amount=int(data['amount']),
            day=int(data['day']),
            memo=data.get('memo') or None,
        )


@dataclass
class Budget:
    """월별 예산 모델"""
    month: str                 # YYYY-MM
    amount: int                # 양수 (원)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {
            'month': self.month,
            'amount': self.amount,
            'created_at': self.created_at,
        }

    @staticmethod
    def from_dict(data: dict) -> 'Budget':
        """딕셔너리에서 생성"""
        return Budget(
            month=data['month'],
            amount=int(data['amount']),
            created_at=data.get('created_at', datetime.now().isoformat()),
        )
