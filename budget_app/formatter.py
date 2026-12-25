"""출력 포맷 테이블 정렬 (외부 라이브러리 없이 문자열 정렬)"""
from typing import List, Tuple, Optional
import unicodedata


def _display_width(s: str) -> int:
    """한글 등 전각 문자를 고려한 표시 너비 계산"""
    width = 0
    for ch in s:
        eaw = unicodedata.east_asian_width(ch)
        if eaw in ('F', 'W'):
            width += 2
        else:
            width += 1
    return width


def _pad(text: str, width: int, align: str = '<') -> str:
    """전각 문자를 고려한 패딩"""
    dw = _display_width(text)
    padding = width - dw
    if padding <= 0:
        return text
    if align == '>':
        return ' ' * padding + text
    elif align == '^':
        left = padding // 2
        right = padding - left
        return ' ' * left + text + ' ' * right
    else:
        return text + ' ' * padding


def format_table(
    headers: List[str],
    rows: List[List[str]],
    aligns: Optional[List[str]] = None,
    min_widths: Optional[List[int]] = None,
) -> str:
    """테이블 포맷팅

    Args:
        headers: 열 헤더 목록
        rows: 행 데이터 (문자열 리스트의 리스트)
        aligns: 정렬 방향 ('<'=왼쪽, '>'=오른쪽, '^'=가운데)
        min_widths: 최소 열 너비
    Returns:
        포맷된 테이블 문자열
    """
    n_cols = len(headers)
    if aligns is None:
        aligns = ['<'] * n_cols
    if min_widths is None:
        min_widths = [0] * n_cols

    col_widths = [
        max(
            _display_width(headers[i]),
            min_widths[i],
            *((_display_width(row[i]) for row in rows) if rows else [0]),
        )
        for i in range(n_cols)
    ]

    sep = '─' * (sum(col_widths) + 3 * (n_cols - 1) + 4)
    lines = []

    # 헤더
    lines.append(sep)
    header_parts = [_pad(headers[i], col_widths[i], '^') for i in range(n_cols)]
    lines.append('│ ' + ' │ '.join(header_parts) + ' │')
    lines.append(sep)

    # 행
    for row in rows:
        parts = [_pad(row[i], col_widths[i], aligns[i]) for i in range(n_cols)]
        lines.append('│ ' + ' │ '.join(parts) + ' │')

    # 풋터
    lines.append(sep)

    return '\n'.join(lines)


def print_transactions(transactions, title: str = "거래 목록", count_label: Optional[str] = None) -> None:
    """거래 목록을 테이블로 출력"""
    if not transactions:
        print("[정보] 거래가 없습니다.")
        return

    headers = ['ID', '날짜', '타입', '카테고리', '금액', '메모']
    aligns = ['<', '<', '<', '<', '>', '<']
    min_widths = [10, 10, 8, 12, 12, 8]

    rows = []
    for tx in transactions:
        rows.append([
            tx.id,
            tx.date,
            tx.type,
            tx.category,
            f"{tx.amount:,}",
            tx.memo or '',
        ])

    label = count_label or f"{len(transactions)}개"
    print(f"\n{title} ({label}):")
    print(format_table(headers, rows, aligns, min_widths))


def print_summary(summary: dict) -> None:
    """월별 요약을 테이블로 출력"""
    print(f"\n{'=' * 40}")
    print(f"  {summary['month']} 월별 요약")
    print(f"{'=' * 40}")

    # 수입/지출/잔액 테이블
    headers = ['항목', '금액']
    aligns = ['<', '>']
    min_widths = [12, 15]
    rows = [
        ['총 수입', f"{summary['income']:,}원"],
        ['총 지출', f"{summary['expense']:,}원"],
        ['잔  액', f"{summary['balance']:,}원"],
    ]
    print(format_table(headers, rows, aligns, min_widths))

    # 예산 정보
    if summary['budget']:
        budget = summary['budget']
        rate = budget['rate']
        status = "초과" if budget['exceeded'] else "정상"
        print(f"\n  예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]")
        if budget['exceeded']:
            excess = budget['used'] - budget['amount']
            print(f"  [경고] 예산을 {excess:,}원 초과했습니다!")

    # 카테고리 TOP N
    if summary['category_top']:
        print(f"\n  지출 TOP {len(summary['category_top'])}")
        cat_headers = ['순위', '카테고리', '금액']
        cat_aligns = ['^', '<', '>']
        cat_min_widths = [4, 14, 12]
        cat_rows = []
        for i, (cat, amount) in enumerate(summary['category_top'], 1):
            cat_rows.append([str(i), cat, f"{amount:,}원"])
        print(format_table(cat_headers, cat_rows, cat_aligns, cat_min_widths))
    else:
        print("\n  [정보] 해당 월의 거래가 없습니다.")
