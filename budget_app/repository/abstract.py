"""저장소 추상 베이스 클래스 (인터페이스)"""
from abc import ABC, abstractmethod
from typing import Generator, Optional, List
from ..models import Transaction, Category, Budget


class AbstractRepository(ABC):
    """모든 저장소가 구현해야 하는 인터페이스"""

    # ===== Transaction 메서드 =====

    @abstractmethod
    def add_transaction(self, transaction: Transaction) -> None:
        """거래 추가"""
        pass

    @abstractmethod
    def get_transaction(self, tx_id: str) -> Optional[Transaction]:
        """특정 거래 조회"""
        pass

    @abstractmethod
    def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
        """거래 스트리밍 (최신순)"""
        pass

    @abstractmethod
    def search_transactions(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        category: Optional[str] = None,
        type_: Optional[str] = None,
        query: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> Generator[Transaction, None, None]:
        """거래 검색 (스트리밍)"""
        pass

    @abstractmethod
    def update_transaction(self, transaction: Transaction) -> bool:
        """거래 수정 (성공 여부 반환)"""
        pass

    @abstractmethod
    def delete_transaction(self, tx_id: str) -> bool:
        """거래 삭제 (성공 여부 반환)"""
        pass

    @abstractmethod
    def get_month_transactions(self, month: str) -> Generator[Transaction, None, None]:
        """월별 거래 조회 (YYYY-MM)"""
        pass

    # ===== Category 메서드 =====

    @abstractmethod
    def add_category(self, category: Category) -> None:
        """카테고리 추가"""
        pass

    @abstractmethod
    def get_categories(self) -> List[str]:
        """카테고리 목록 조회"""
        pass

    @abstractmethod
    def category_exists(self, name: str) -> bool:
        """카테고리 존재 여부 확인"""
        pass

    @abstractmethod
    def category_in_use(self, name: str) -> bool:
        """카테고리 사용 중인지 확인"""
        pass

    @abstractmethod
    def delete_category(self, name: str) -> bool:
        """카테고리 삭제 (성공 여부 반환)"""
        pass

    # ===== Budget 메서드 =====

    @abstractmethod
    def set_budget(self, budget: Budget) -> None:
        """예산 설정"""
        pass

    @abstractmethod
    def get_budget(self, month: str) -> Optional[Budget]:
        """예산 조회"""
        pass

    @abstractmethod
    def close(self) -> None:
        """연결/리소스 종료"""
        pass
