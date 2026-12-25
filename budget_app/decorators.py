"""공통 관심사 데코레이터"""
import functools
import time
from typing import Any, Callable


def handle_exceptions(func: Callable) -> Callable:
    """예외 처리 데코레이터: 스택트레이스 대신 [오류]+[힌트] 메시지 출력"""

    HINT_MAP: dict[str, str] = {
        '미래 날짜': '오늘 또는 과거 날짜를 입력하세요.',
        '날짜': '예: 2024-01-15 (YYYY-MM-DD 형식)',
        '타입': "약자 입력 가능: i(income), e(expense)",
        '카테고리': 'category list로 등록된 카테고리를 확인하세요.',
        '잔액': '수입 거래를 먼저 추가하세요.',
        '금액': '금액은 1 이상의 정수로 입력하세요.',
        '거래를 찾을 수 없습니다': 'list 명령으로 거래 ID를 확인하세요.',
        '월 형식': '예: 2024-01 (YYYY-MM 형식)',
    }

    def _find_hint(message: str) -> str:
        for keyword, hint in HINT_MAP.items():
            if keyword in message:
                return hint
        return ''

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            msg = str(e)
            print(f"[오류] {msg}")
            hint = _find_hint(msg)
            if hint:
                print(f"[힌트] {hint}")
            return None
        except FileNotFoundError as e:
            print(f"[오류] 파일을 찾을 수 없습니다: {str(e)}")
            print(f"[힌트] 파일 경로를 확인하세요. 현재 디렉토리 기준 상대 경로도 가능합니다.")
            return None
        except KeyError as e:
            print(f"[오류] 필수 데이터가 없습니다: {str(e)}")
            print(f"[힌트] CSV 파일의 헤더(id,date,type,category,amount,memo,tags)를 확인하세요.")
            return None
        except Exception as e:
            print(f"[오류] 예기치 않은 오류가 발생했습니다: {str(e)}")
            return None
    return wrapper


def log_execution(func: Callable) -> Callable:
    """실행 로그 데코레이터"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        func_name = func.__name__
        # 선택사항: 로그 출력 활성화 가능
        result = func(*args, **kwargs)
        return result
    return wrapper


def measure_time(func: Callable) -> Callable:
    """실행 시간 측정 데코레이터 (0.1초 이상일 때만 출력)"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        if elapsed > 0.1:
            print(f"[시간] {func.__name__}: {elapsed:.3f}초")
        return result
    return wrapper
