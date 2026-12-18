"""공통 관심사 데코레이터"""
import functools
import time
from typing import Any, Callable


def handle_exceptions(func: Callable) -> Callable:
    """예외 처리 데코레이터: 스택트레이스 대신 사용자 친화적 메시지 출력"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            print(f"[오류] {str(e)}")
            return None
        except FileNotFoundError as e:
            print(f"[오류] 파일을 찾을 수 없습니다: {str(e)}")
            return None
        except KeyError as e:
            print(f"[오류] 필수 데이터가 없습니다: {str(e)}")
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
