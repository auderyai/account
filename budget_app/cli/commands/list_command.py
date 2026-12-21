"""거래 목록 조회 명령어"""
from typing import Optional
from .base_command import BaseCommand


class ListCommand(BaseCommand):
    """거래 목록 조회 (스트리밍 처리)"""

    def execute_interactive(self) -> int:
        """대화형: 조회 건수를 입력받아 목록 조회"""
        limit_input = input("조회할 건수 (기본 10, 엔터 스킵): ").strip()
        limit = int(limit_input) if limit_input.isdigit() else 10
        return self.execute(limit=limit)

    def execute(self, limit: int = 10, **kwargs) -> int:
        """거래 목록 조회 (스트리밍 처리로 메모리 효율)"""
        try:
            # 사용자가 입력한 limit 옵션 가져오기 (기본값: 10)
            limit = int(limit)

            # Service 계층으로부터 거래 목록 조회
            # - 내부적으로 repo.stream_transactions(limit=limit) 호출
            # - 제너레이터를 list()로 변환 (메모리 로드)
            # - 최신순(DESC)으로 정렬된 거래 반환
            transactions = self.service.get_transactions(limit=limit)

            # 조회 결과가 없는 경우 처리
            if not transactions:
                print("[정보] 거래가 없습니다.")
                return 0

            # 테이블 헤더 출력
            print(f"\n거래 목록 (최신순, 최대 {limit}개):")
            print("-" * 80)

            # 각 거래를 반복하면서 출력
            for tx in transactions:
                # 메모 존재 여부 확인 → 있으면 출력, 없으면 빈 문자열
                memo_str = f" | {tx.memo}" if tx.memo else ""
                # 태그 존재 여부 확인 → 있으면 대괄호로 묶어서 출력, 없으면 빈 문자열
                tags_str = f" [{tx.tags}]" if tx.tags else ""

                # 한 행 출력 (천단위 쉼표 적용: :,)
                print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}{tags_str}")

            # 테이블 푸터 출력
            print("-" * 80)
            return 0

        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
