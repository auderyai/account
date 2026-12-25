# 가계부 애플리케이션

Python 표준 라이브러리만을 사용한 하이브리드 가계부 애플리케이션입니다.
**CLI, GUI, 하이브리드 3가지 모드**를 지원하며, SQLite + CSV 듀얼 저장으로 데이터 안전성을 보장합니다.

## 🏗️ 프로젝트 구조 (모듈화)

```
budget_app/
├── __init__.py                 # 패키지 초기화
├── __main__.py                 # CLI 진입점
├── models.py                   # 데이터 모델 (Transaction, Category, Budget)
├── decorators.py               # 공통 데코레이터 (@handle_exceptions, @measure_time)
├── service.py                  # 비즈니스 로직 (CLI + GUI 공유)
├── modes.py                    # 실행 모드 (CLI/GUI/하이브리드)
├── cli/                        # CLI 모듈
│   ├── __init__.py
│   ├── parser.py              # 명령줄 옵션 파서
│   ├── cli_handler.py         # ✨ 명령어 라우터 (85줄)
│   └── commands/              # 🆕 개별 명령어 모듈
│       ├── __init__.py        # 패키지 초기화 & 모든 명령어 export
│       ├── base_command.py    # 모든 명령어가 상속하는 기본 클래스
│       ├── add_command.py     # 1️⃣ 거래 추가 (170줄)
│       ├── list_command.py    # 2️⃣ 거래 목록 (20줄)
│       ├── search_command.py  # 3️⃣ 거래 검색 (40줄)
│       ├── summary_command.py # 4️⃣ 월별 요약 (35줄)
│       ├── budget_command.py  # 5️⃣ 예산 설정 (18줄)
│       ├── category_command.py # 6️⃣ 카테고리 관리 (25줄)
│       ├── update_command.py  # 7️⃣ 거래 수정 (44줄)
│       ├── delete_command.py  # 8️⃣ 거래 삭제 (17줄)
│       ├── import_command.py  # 9️⃣ CSV 가져오기 (14줄)
│       └── export_command.py  # 🔟 CSV 내보내기 (18줄)
├── gui/                        # GUI 모듈 (tkinter)
│   ├── __init__.py
│   └── gui_app.py             # GUI 메인 애플리케이션
└── repository/                 # 저장소 (SQLite + CSV)
    ├── __init__.py
    ├── abstract.py            # 추상 베이스 클래스
    ├── sqlite_repo.py         # SQLite 구현
    └── csv_repo.py            # CSV 구현

data/                           # 데이터 저장 폴더 (자동 생성)
├── budget.db                  # SQLite
├── transactions.csv           # 거래 백업
├── categories.csv             # 카테고리 백업
└── budgets.csv                # 예산 백업
```

### 📂 명령어별 모듈화의 이점

**Before (모듈화 전)**:
```python
# cli_handler.py (770줄)
class CLIHandler:
    def cmd_add(self): ...       # 170줄
    def cmd_list(self): ...      # 20줄
    def cmd_search(self): ...    # 40줄
    def cmd_summary(self): ...   # 35줄
    # ... 나머지 6개 명령어
    # 공통 기능 중복 (약자 변환, 포맷팅)
```

**After (모듈화 후)**:
```python
# cli_handler.py (85줄 - 라우터만)
class CLIHandler:
    def __init__(self, service):
        self.commands = {
            'add': AddCommand(service),
            'list': ListCommand(service),
            'search': SearchCommand(service),
            # ... 나머지 명령어
        }
    
    def handle_command(self, argv):
        # 명령어를 해당 Command 객체에 라우팅
        return self.commands[cmd].execute(**options)

# commands/base_command.py (공통 기능)
class BaseCommand(ABC):
    # 약자 매핑, 포맷팅, 검증 등 공통 기능
    CATEGORY_ABBR_MAP = {...}
    TYPE_ABBR_MAP = {'i': 'income', 'e': 'expense'}
    
    @abstractmethod
    def execute(self, **kwargs) -> int:
        pass

# commands/add_command.py (170줄)
class AddCommand(BaseCommand):
    def execute(self, **kwargs) -> int:
        # 거래 추가 로직만 담당
        pass

# commands/list_command.py (20줄)
class ListCommand(BaseCommand):
    def execute(self, limit: int = 10, **kwargs) -> int:
        # 거래 목록 조회 로직만 담당
        pass
```

**개선 효과**:

| 항목 | Before | After | 개선도 |
|------|--------|-------|--------|
| **cli_handler.py** | 770줄 | 85줄 | 🔥 89% 축소 |
| **코드 중복** | 높음 | 낮음 | ✅ BaseCommand에서 통합 |
| **각 명령어 파일** | - | 15-170줄 | ✅ 명확하고 작음 |
| **찾기 용이성** | ❌ 어려움 | ✅ 매우 쉬움 | 명령어별 파일 분리 |
| **테스트 용이성** | ❌ 어려움 | ✅ 쉬움 | 각 명령어 독립 테스트 |
| **새 명령어 추가** | ❌ 큰 파일에 메서드 추가 | ✅ 새 파일만 생성 | 간단함 |
| **코드 재사용** | ❌ 낮음 (CLI 전용) | ✅ 높음 (CLI/GUI 양쪽) | GUI에서도 사용 가능 |
| **협업 충돌** | ❌ 높음 | ✅ 거의 없음 | 파일 분리로 충돌 감소 |
| **유지보수성** | ❌ 어려움 | ✅ 쉬움 | 명확한 책임 분리 |

---

## 🎯 모듈화 아키텍처의 이점

### 명령어별 모듈화의 핵심 가치

**1. 유지보수성 ⬆️**
```python
# 버그 수정 시
# Before: cli_handler.py(770줄) 에서 cmd_add 메서드 찾기 → 힘듦
# After: add_command.py(170줄) 열기 → 즉시 로직 파악 ✅

$ grep -r "def execute" budget_app/cli/commands/
# 각 명령어가 독립적인 파일에서 명확하게 보임
```

**2. 테스트 용이성 ⬆️**
```python
# 각 명령어를 독립적으로 테스트 가능
from budget_app.cli.commands import AddCommand, SearchCommand

class TestAddCommand(unittest.TestCase):
    def test_add_valid_transaction(self):
        cmd = AddCommand(mock_service)
        result = cmd.execute(...)
        self.assertEqual(result, 0)

class TestSearchCommand(unittest.TestCase):
    def test_search_by_category(self):
        cmd = SearchCommand(mock_service)
        result = cmd.execute(category='food')
        # ...
```

**3. 코드 재사용성 ⬆️**
```python
# GUI에서도 동일한 Command 객체 사용 가능
from budget_app.cli.commands import (
    AddCommand, SearchCommand, ExportCommand
)

class GUIApp:
    def __init__(self, service):
        # CLI와 완벽하게 동일한 로직 재사용!
        self.add_cmd = AddCommand(service)
        self.search_cmd = SearchCommand(service)
        self.export_cmd = ExportCommand(service)
    
    def button_add_clicked(self):
        # GUI 입력값을 execute()에 전달
        return self.add_cmd.execute()
```

**4. 협업 효율성 ⬆️**
```
Team Member A: add_command.py 개발
Team Member B: search_command.py 개발
Team Member C: export_command.py 개발

# 충돌 없이 병렬 개발 가능!
# (Before: 모두 cli_handler.py 수정 → 충돌 위험)
```

**5. 확장성 ⬆️**
```python
# 새 명령어 추가 (예: backup)
# Step 1: commands/backup_command.py 생성
class BackupCommand(BaseCommand):
    def execute(self, **kwargs) -> int:
        # 백업 로직
        pass

# Step 2: commands/__init__.py에 추가
from .backup_command import BackupCommand

# Step 3: cli_handler.py에 등록
self.commands['backup'] = BackupCommand(service)

# 완료! cli_handler.py 나머지 코드는 수정 없음
```

---

## 🔑 핵심 설계 원칙 & 기술

이 프로젝트는 **유지보수 가능한 설계**를 위해 다음 7가지 원칙을 철저하게 적용합니다.

---

### 1️⃣ 멀티 저장소 패턴 (Multi-Repository Pattern)

**목표**: 데이터 안전성 + 외부 호환성
- **SQLite**: 주 저장소 (빠른 쿼리, 인덱싱, 트랜잭션)
- **CSV**: 백업 및 호환성용 (import/export, 외부 도구)
- **이중 저장(Dual Write)**: 모든 쓰기 작업에서 SQLite + CSV 동시 저장

**저장소 추상화**:
```python
# repository/abstract.py
from abc import ABC, abstractmethod

class AbstractRepository(ABC):
    @abstractmethod
    def add_transaction(self, transaction: Transaction) -> None:
        pass
    
    @abstractmethod
    def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
        pass
```

---

### 2️⃣ 계층 분리 (Layered Architecture)

**목표**: 책임 분담 + 테스트 용이성

```
budget_app/
├── models.py              # 1. 데이터 구조
├── repository/            # 2. 저장소 접근 (SQLite + CSV)
├── service.py             # 3. 비즈니스 로직 (CLI + GUI 공유)
├── cli/                   # 4. CLI 인터페이스
└── gui/                   # 5. GUI 인터페이스
```

CLI와 GUI는 동일한 `Service` 계층을 사용하므로, 비즈니스 로직이 중복되지 않습니다.

---

### 3️⃣ 제너레이터 스트리밍 (Generator-Based Streaming)

**목표**: 메모리 효율성 + 대용량 파일 처리

#### 개념
제너레이터를 사용하여 파일 전체를 메모리에 로드하지 않고 한 번에 하나씩 처리합니다.

#### 구현 위치
- `service.py:get_transactions()` / `search_transactions()`
- `repository/sqlite_repo.py:stream_transactions()` / `search_transactions()`

#### 실제 코드 예시

**Repository 계층 - SQLite 스트리밍**:
```python
# repository/sqlite_repo.py:stream_transactions() (line 100-120)
@measure_time
def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
    """최신순 거래 스트리밍 (yield 사용)"""
    cursor = self.conn.cursor()
    sql = 'SELECT * FROM transactions ORDER BY date DESC, id DESC'
    
    if limit:
        sql += f' LIMIT {limit}'
    
    for row in cursor.execute(sql):
        # 한 번에 하나씩 메모리에 로드 (전체 파일 로드 안 함)
        yield Transaction(
            id=row['id'],
            date=row['date'],
            type=row['type'],
            category=row['category'],
            amount=row['amount'],
            memo=row['memo'],
            tags=row['tags']
        )
```

**Service 계층 - 제너레이터 활용**:
```python
# service.py:get_transactions() (line 100-102)
@measure_time
def get_transactions(self, limit: Optional[int] = None) -> List[Transaction]:
    """거래 목록 조회 (제너레이터를 리스트로 변환)"""
    # list() 호출 시에만 모든 거래를 메모리에 로드
    return list(self.repo.stream_transactions(limit=limit))
```

**검색 필터링 - 조건별 제너레이터**:
```python
# repository/sqlite_repo.py:search_transactions()
def search_transactions(
    self,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    category: Optional[str] = None,
    type_: Optional[str] = None,
    query: Optional[str] = None,
    tag: Optional[str] = None,
) -> Generator[Transaction, None, None]:
    """조건에 맞는 거래 스트리밍"""
    cursor = self.conn.cursor()
    
    # SQL 조건 동적으로 구성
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
    
    sql = 'SELECT * FROM transactions'
    if conditions:
        sql += ' WHERE ' + ' AND '.join(conditions)
    sql += ' ORDER BY date DESC, id DESC'
    
    # 조건에 맞는 각 거래를 한 번에 하나씩 yield
    for row in cursor.execute(sql, params):
        yield Transaction.from_dict(dict(row))
```

**CLI에서 사용**:
```python
# cli/commands/list_command.py:ListCommand.execute()
class ListCommand(BaseCommand):
    def execute(self, limit: int = 10, **kwargs) -> int:
        """거래 목록 조회 (스트리밍 처리)"""
        limit = int(limit)
        transactions = self.service.get_transactions(limit=limit)

        for tx in transactions:
            print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}")
```

#### 메모리 효율성 비교

| 방식 | 메모리 사용 | 처리 시간 |
|------|-----------|---------|
| **Without Generator** (전체 로드) | 100만 건 = ~100MB | 느림 (I/O 대기) |
| **With Generator** (스트리밍) | 최대 1건 = ~1KB | 빠름 (즉시 처리) |

---

### 4️⃣ 데코레이터 분리 (Decorator-Based Cross-Cutting Concerns)

**목표**: 공통 기능을 분리하여 코드 중복 제거 + 유지보수 용이

#### 개념

예외 처리, 실행 로그, 시간 측정 등의 **횡단 관심사(Cross-Cutting Concern)**를 데코레이터로 분리합니다.
데코레이터는 함수를 **감싸는 함수**로, 원래 함수의 코드를 수정하지 않고 실행 전후에 공통 기능을 추가합니다.

```python
@데코레이터       # ← 이 한 줄이
def 원래함수():   #    원래함수 = 데코레이터(원래함수) 와 같다
    ...
```

#### 정의 위치: `decorators.py` (1개 파일, 3개 데코레이터)

모든 데코레이터는 `budget_app/decorators.py` **한 파일**에 정의되어 있습니다.

#### 데코레이터 ① `@handle_exceptions` — 예외 처리

```python
# decorators.py (line 7-48)
def handle_exceptions(func: Callable) -> Callable:
    """예외 처리 데코레이터: 스택트레이스 대신 [오류]+[힌트] 메시지 출력"""

    # 오류 메시지 키워드 → 힌트 자동 매칭 테이블
    # ⚠️ 순서 중요: '미래 날짜'가 '날짜'보다 앞에 위치해야 올바른 힌트가 출력됨
    HINT_MAP: dict[str, str] = {
        '미래 날짜': '오늘 또는 과거 날짜를 입력하세요.',
        '날짜':     '예: 2024-01-15 (YYYY-MM-DD 형식)',
        '타입':     "약자 입력 가능: i(income), e(expense)",
        '카테고리':  'category list로 등록된 카테고리를 확인하세요.',
        '잔액':     '수입 거래를 먼저 추가하세요.',
        '금액':     '금액은 1 이상의 정수로 입력하세요.',
        '거래를 찾을 수 없습니다': 'list 명령으로 거래 ID를 확인하세요.',
        '월 형식':  '예: 2024-01 (YYYY-MM 형식)',
    }

    def _find_hint(message: str) -> str:
        """오류 메시지에서 키워드를 찾아 힌트 반환"""
        for keyword, hint in HINT_MAP.items():
            if keyword in message:  # 첫 번째 매칭된 키워드의 힌트 반환
                return hint
        return ''

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)       # 원래 함수 실행
        except ValueError as e:
            msg = str(e)
            print(f"[오류] {msg}")              # ValueError → 메시지 출력
            hint = _find_hint(msg)              # 키워드 매칭으로 힌트 검색
            if hint:
                print(f"[힌트] {hint}")          # 매칭된 힌트가 있으면 출력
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
```

**처리하는 예외 4종 + 자동 힌트 매칭:**

| 예외 | 출력 형식 | 예시 |
|------|----------|------|
| `ValueError` | `[오류] {메시지}` + `[힌트] {자동 매칭}` | `[오류] 미래 날짜는 입력할 수 없습니다` → `[힌트] 오늘 또는 과거 날짜를 입력하세요.` |
| `ValueError` | `[오류] {메시지}` + `[힌트] {자동 매칭}` | `[오류] 금액은 양수여야 합니다.` → `[힌트] 금액은 1 이상의 정수로 입력하세요.` |
| `FileNotFoundError` | `[오류] 파일을 찾을 수 없습니다: {경로}` | 고정 힌트: 파일 경로 확인 |
| `KeyError` | `[오류] 필수 데이터가 없습니다: {키}` | 고정 힌트: CSV 헤더 확인 |
| `Exception` (그 외) | `[오류] 예기치 않은 오류가 발생했습니다: {메시지}` | 힌트 없음 |

#### 데코레이터 ② `@measure_time` — 실행 시간 측정

```python
# decorators.py (line 39-49)
def measure_time(func: Callable) -> Callable:
    """실행 시간 측정 데코레이터 (0.1초 이상일 때만 출력)"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.time()              # 시작 시간 기록
        result = func(*args, **kwargs)   # 원래 함수 실행
        elapsed = time.time() - start    # 경과 시간 계산
        if elapsed > 0.1:                # 0.1초 이상일 때만
            print(f"[시간] {func.__name__}: {elapsed:.3f}초")
        return result
    return wrapper
```

**출력 예시:**
```
[시간] get_transactions: 0.234초     ← 0.1초 이상: 출력
[시간] get_month_summary: 0.157초    ← 0.1초 이상: 출력
                                     ← 0.1초 미만: 출력 없음
```

#### 데코레이터 ③ `@log_execution` — 실행 로그 (확장 포인트)

```python
# decorators.py (line 28-36)
def log_execution(func: Callable) -> Callable:
    """실행 로그 데코레이터"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        func_name = func.__name__        # 함수 이름 저장
        result = func(*args, **kwargs)   # 원래 함수 실행
        return result
    return wrapper
```

현재 로그 출력은 비활성화 상태이며, 필요시 `print(f"[로그] {func_name} 실행")` 등을 추가할 수 있는 **확장 포인트**입니다.

#### `functools.wraps`의 역할

모든 데코레이터에 `@functools.wraps(func)`가 적용되어 있습니다:

```python
# wraps 없으면:
@handle_exceptions
def execute(): ...
print(execute.__name__)   # "wrapper" ← 원래 함수 이름 사라짐

# wraps 있으면:
print(execute.__name__)   # "execute" ← 원래 함수 이름 유지
```

`functools.wraps`는 원래 함수의 `__name__`, `__doc__`, `__module__` 등의 메타데이터를 wrapper에 복사합니다.
이것이 `measure_time`에서 `func.__name__`으로 정확한 함수 이름을 출력할 수 있는 이유입니다.

#### import 경로 (상대 import)

```
budget_app/
├── decorators.py              ← 데코레이터 정의
├── service.py                 ← from .decorators import ...     (. = 1단계)
├── repository/
│   └── sqlite_repo.py         ← from ..decorators import ...    (.. = 2단계)
└── cli/
    └── commands/
        ├── base_command.py     ← from ...decorators import ...   (... = 3단계)
        ├── add_command.py      ← from ...decorators import ...   (... = 3단계)
        └── (기타 commands)     ← from ...decorators import ...   (... = 3단계)
```

| 파일 | import 문 | `.` 의미 |
|------|----------|----------|
| `service.py` | `from .decorators import handle_exceptions, measure_time` | `.` = `budget_app/` (같은 패키지) |
| `sqlite_repo.py` | `from ..decorators import measure_time` | `..` = `budget_app/` (1단계 상위) |
| `base_command.py` | `from ...decorators import handle_exceptions` | `...` = `budget_app/` (2단계 상위) |

점(`.`)의 개수 = **현재 파일에서 `budget_app/` 패키지까지의 거리**입니다.

#### `@handle_exceptions` 적용 위치 — Command 계층 (5곳)

| 파일 | 메서드 | 보호하는 작업 |
|------|--------|-------------|
| `add_command.py` | `AddCommand.execute()` | 거래 추가 |
| `budget_command.py` | `BudgetCommand.execute()` | 예산 설정/조회 |
| `category_command.py` | `CategoryCommand.execute()` | 카테고리 관리 |
| `export_command.py` | `ExportCommand.execute()` | CSV 내보내기 |
| `import_command.py` | `ImportCommand.execute()` | CSV 가져오기 |

#### `@measure_time` 적용 위치 — Service + Repository 계층 (4곳)

| 파일 | 메서드 | 측정하는 작업 |
|------|--------|-------------|
| `sqlite_repo.py` | `SQLiteRepository.add_transaction()` | DB INSERT + CSV append |
| `service.py` | `BudgetService.get_transactions()` | 거래 목록 조회 |
| `service.py` | `BudgetService.search_transactions()` | 거래 검색 |
| `service.py` | `BudgetService.get_month_summary()` | 월별 요약 집계 |

#### 계층별 역할 분리

```
사용자 입력: list
     │
     ▼
┌─ Command 계층 ──────────────────────────────┐
│  @handle_exceptions                           │  ← 예외를 여기서 잡음
│  ListCommand.execute()                        │
│      │                                        │
│      ▼                                        │
│  ┌─ Service 계층 ──────────────────────────┐ │
│  │  @measure_time                           │ │  ← 시간을 여기서 측정
│  │  service.get_transactions()              │ │
│  │      │                                   │ │
│  │      ▼                                   │ │
│  │  ┌─ Repository 계층 ─────────────────┐  │ │
│  │  │  @measure_time                     │  │ │  ← 시간을 여기서도 측정
│  │  │  repo.add_transaction()            │  │ │
│  │  └────────────────────────────────────┘  │ │
│  └──────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘
```

| 계층 | 적용 데코레이터 | 이유 |
|------|---------------|------|
| **Command** (CLI) | `@handle_exceptions` | 사용자와 직접 대면 → 오류 메시지를 여기서 처리 |
| **Service** (비즈니스 로직) | `@measure_time` | 비즈니스 로직의 성능 병목을 여기서 감지 |
| **Repository** (저장소) | `@measure_time` | DB/파일 I/O의 성능을 여기서 감지 |

#### `@handle_exceptions` 실행 과정

사용자가 존재하지 않는 카테고리로 거래를 추가할 때:

```
1. 사용자 입력: 카테고리 "gaming"
         │
         ▼
2. AddCommand.execute()에 @handle_exceptions가 붙어 있으므로
   실제로는 wrapper()가 실행됨
         │
         ▼
3. wrapper 내부:
   ┌───────────────────────────────────────────────┐
   │ try:                                           │
   │     return func(*args, **kwargs)               │
   │               │                                │
   │               ▼                                │
   │   service.add_transaction(category="gaming")   │
   │   → repo.category_exists("gaming") → False     │
   │   → raise ValueError("등록되지 않은 카테고리")  │
   │               │                                │
   │               ▼                                │
   │ except ValueError as e:                        │
   │     print("[오류] 등록되지 않은 카테고리: gaming") │
   │     return None          ← 스택트레이스 출력 안 함 │
   └───────────────────────────────────────────────┘
```

#### `@measure_time` 실행 과정

사용자가 `list` 명령을 실행할 때:

```
1. service.get_transactions(limit=10) 호출
         │
         ▼
2. @measure_time의 wrapper 내부:
   ┌───────────────────────────────────────────────┐
   │ start = time.time()         # 11:30:00.000     │
   │                                                 │
   │ result = func(*args, **kwargs)                  │
   │   └→ list(repo.stream_transactions(limit=10))   │
   │   └→ SQLite 쿼리 → 10건 반환                    │
   │                                                 │
   │ elapsed = time.time() - start  # 0.234초        │
   │                                                 │
   │ if elapsed > 0.1:              # 0.234 > 0.1 ✓  │
   │     print("[시간] get_transactions: 0.234초")    │
   │                                                 │
   │ return result                  # 결과 반환       │
   └───────────────────────────────────────────────┘
```

#### Before vs After 비교

**데코레이터 없는 버전** (모든 메서드에 try/except 반복):
```python
class AddCommand(BaseCommand):
    def execute(self, **kwargs) -> int:
        try:                                     # ← 중복 코드
            tx_id = self.service.add_transaction(...)
            return 0
        except ValueError as e:                  # ← 중복 코드
            print(f"[오류] {str(e)}")
            return None
        except FileNotFoundError as e:           # ← 중복 코드
            print(f"[오류] 파일을 찾을 수 없습니다: {str(e)}")
            return None
        except Exception as e:                   # ← 중복 코드
            print(f"[오류] 예기치 않은 오류: {str(e)}")
            return None

# 7개 Command × 15줄 try/except = 105줄 중복
```

**데코레이터 적용 버전** (`@handle_exceptions` 한 줄로 대체):
```python
class AddCommand(BaseCommand):
    @handle_exceptions                   # ← 이 한 줄이 15줄의 try/except를 대체
    def execute(self, **kwargs) -> int:
        tx_id = self.service.add_transaction(...)
        return 0

# 7개 Command × 1줄 데코레이터 = 7줄 (105줄 → 7줄)
```

#### 데코레이터 적용 효과

| 항목 | Before (데코레이터 없음) | After (데코레이터 적용) |
|------|----------------------|----------------------|
| **예외 처리** | 7개 Command에 `try/except` 15줄씩 반복 (105줄) | `@handle_exceptions` 한 줄 × 7 (7줄) |
| **로직 비율** | 비즈니스 로직 30% + 부가 코드 70% | 비즈니스 로직 60% + 데코레이터 2줄 |
| **일관성** | Command마다 오류 메시지 형식이 다를 수 있음 | `decorators.py` 한 곳에서 형식 통일 |
| **변경 용이** | 오류 형식 변경 시 7개 파일 수정 필요 | `decorators.py` 1개 파일만 수정 → 전체 적용 |
| **시간 측정** | 각 함수에 `time.time()` 코드 반복 | `@measure_time` 한 줄로 해결 |

---

### 5️⃣ 100% 타입 힌트 (Type Hints)

**목표**: 함수와 데이터 구조의 계약을 명확히 + IDE 자동완성 + 버그 조기 발견

#### 개념
모든 함수 매개변수와 반환 타입을 명시하여 코드의 의도를 명확하게 합니다.

#### 실제 코드 예시

**1. 데이터 모델**:
```python
# models.py (line 7-42)
from dataclasses import dataclass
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
    tags: Optional[str] = None # 태그 (선택)

    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {...}
    
    @staticmethod
    def from_dict(data: dict) -> 'Transaction':
        """딕셔너리에서 생성"""
        return Transaction(...)
```

**2. Service 계층 타입 명시**:
```python
# service.py (line 30-53)
from typing import List, Optional, Dict, Any, Generator

class BudgetService:
    def __init__(self, repository: AbstractRepository):
        self.repo = repository

    def get_current_balance(self) -> int:
        """현재 잔액 계산"""
        balance: int = 0
        for tx in self.get_transactions(limit=None):
            if tx.type == 'income':
                balance += tx.amount
            else:
                balance -= tx.amount
        return balance

    def add_transaction(
        self,
        date: str,
        type_: str,
        category: str,
        amount: int,
        memo: Optional[str] = None,
        tags: Optional[str] = None,
    ) -> Optional[str]:  # 반환 타입: 거래 ID 또는 None
        """거래 추가 — 날짜 형식 + 미래 날짜 + 타입 + 카테고리 + 잔액 검증"""
        # 1단계: 날짜 형식 검증 (YYYY-MM-DD)
        try:
            input_date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError("날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
        # 2단계: 미래 날짜 차단 (오늘까지만 허용)
        if input_date > datetime.now().date():
            raise ValueError(f"미래 날짜는 입력할 수 없습니다: {date} (오늘: {datetime.now().strftime('%Y-%m-%d')})")
        # 3단계: 타입/카테고리/금액/잔액 검증 → 거래 저장
        ...
        return tx_id

    def search_transactions(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        category: Optional[str] = None,
        type_: Optional[str] = None,
        query: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> List[Transaction]:  # 반환 타입: 거래 리스트
        """거래 검색"""
        return list(self.repo.search_transactions(...))

    def get_month_summary(self, month: str, top_n: int = 5) -> Dict[str, Any]:
        """월별 요약"""
        return {
            'month': month,
            'income': ...,
            'expense': ...,
            'balance': ...,
            'category_top': [...],
            'budget': {...},
        }
```

**3. Repository 추상 클래스**:
```python
# repository/abstract.py
from abc import ABC, abstractmethod
from typing import Generator, Optional, List
from ..models import Transaction, Category, Budget

class AbstractRepository(ABC):
    @abstractmethod
    def add_transaction(self, transaction: Transaction) -> None:
        pass
    
    @abstractmethod
    def stream_transactions(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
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
        pass
    
    @abstractmethod
    def update_transaction(self, transaction: Transaction) -> bool:
        pass
    
    @abstractmethod
    def delete_transaction(self, tx_id: str) -> bool:
        pass
```

**4. CLI 명령어 핸들러 (Command 패턴)**:
```python
# cli/cli_handler.py — 라우터
from ..service import BudgetService
from .commands import AddCommand, ListCommand, SearchCommand, ...

class CLIHandler:
    def __init__(self, service: BudgetService):
        self.commands = {
            'add': AddCommand(service),
            'list': ListCommand(service),
            'search': SearchCommand(service),
            # ...
        }

    def handle_command(self, argv: list) -> int:
        parser = parse_args(argv)
        command = self.commands.get(parser.command)
        if command:
            options = dict(parser.args)
            if parser.sub_command:
                options['sub_command'] = parser.sub_command
            return command.execute(**options)
        return 1

# cli/commands/list_command.py — 개별 명령어
from typing import List
from .base_command import BaseCommand

class ListCommand(BaseCommand):
    def execute(self, limit: int = 10, **kwargs) -> int:
        """거래 목록 조회"""
        limit = int(limit)
        transactions: List[Transaction] = self.service.get_transactions(limit=limit)
        for tx in transactions:
            print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}")
        return 0
```

#### 타입 힌트의 이점

| 이점 | 설명 | 예시 |
|------|------|------|
| **IDE 자동완성** | 함수 호출 시 매개변수 자동 완성 | `add_transaction(date=`, `type_=` 자동 제시 |
| **버그 조기 발견** | 타입 불일치 시 IDE에서 경고 | `add_transaction(amount="1000")` → 타입 오류 경고 |
| **코드 가독성** | 함수의 입출력이 명확 | `def search() -> List[Transaction]:` |
| **유지보수 용이** | 함수 사용 시 의도 파악 용이 | 6개월 후 코드 읽을 때 타입 즉시 파악 |
| **문서화** | 타입이 최고의 문서 | 별도 주석 필요 없음 |

---

### 6️⃣ 하이브리드 애플리케이션 아키텍처 (Hybrid Architecture)

**목표**: CLI, GUI, 하이브리드 3가지 모드를 하나의 Service 계층으로 통합

#### 모드별 실행 흐름

**CLI 모드**
```
CLI 입력 (stdin)
  ↓
CLI Parser (argparse 대체)
  ↓
Service 로직 호출
  ↓
Repository 접근 (SQLite + CSV)
  ↓
CLI 출력 (stdout)
```

**GUI 모드**
```
GUI 버튼/필드 입력 (tkinter)
  ↓
GUI Event Handler
  ↓
Service 로직 호출
  ↓
Repository 접근 (SQLite + CSV)
  ↓
GUI 창 업데이트
```

**하이브리드 모드**
```
┌──────────────────────────────────┐
│   GUI Window (tkinter)           │
│  ┌─────────────────────────────┐ │
│  │ Menu / 입력 필드            │ │
│  ├─────────────────────────────┤ │
│  │ CLI 출력 패널 (Text Widget) │ │
│  │ [명령 결과 & 로그]          │ │
│  └─────────────────────────────┘ │
└──────────────────────────────────┘
            ↑         ↑
     GUI Thread   CLI Thread
            ↓         ↓
        Queue (양방향 통신)
            ↓         ↓
     ┌──────────────────────┐
     │   Service (공유)     │
     │   Repository         │
     └──────────────────────┘
```

#### 하이브리드 모드 동기화 흐름

1. GUI에서 버튼 클릭 → 명령 생성 → `Queue` 전달
2. CLI 패널이 명령 수신 → `Service` 호출 → 결과를 GUI에 표시
3. CLI에서 명령 입력 (별도 스레드) → `Service` 호출 → GUI에 반영
4. 양방향 `Queue`로 비동기 통신

#### 실제 코드 — 하이브리드 모드 실행

```python
# gui/gui_app.py
class BudgetGUIApp:
    def __init__(self, service, hybrid=False):
        self.service = service
        self.hybrid = hybrid
        self.cli_queue = queue.Queue()  # CLI → GUI 통신

    def _start_hybrid_cli(self):
        """별도 스레드에서 CLI 입력 대기"""
        cli_thread = threading.Thread(target=self._cli_loop, daemon=True)
        cli_thread.start()

    def _cli_loop(self):
        """CLI 입력을 받아 Queue에 전달"""
        while True:
            cmd = input("budget> ")
            self.cli_queue.put(cmd)

    def _process_queue(self):
        """Queue에서 CLI 명령을 꺼내 실행"""
        while not self.cli_queue.empty():
            cmd = self.cli_queue.get()
            result = self._execute_cli_command(cmd)
            self._update_cli_panel(result)
        self.root.after(100, self._process_queue)  # 100ms마다 폴링
```

---

### 7️⃣ 멀티스레딩과 동시성 (Multi-Threading & Concurrency)

**목표**: GUI + CLI 양방향 동기화를 안전하게 구현

#### 스레드 구조

| 스레드 | 역할 | 모드 |
|--------|------|------|
| **메인 스레드** | GUI 이벤트 루프 (tkinter 요구사항) | GUI, 하이브리드 |
| **CLI 데몬 스레드** | CLI 입력 대기 + 명령 실행 | 하이브리드 |
| **Queue 폴링** | `root.after(100ms)`로 Queue 확인 | 하이브리드 |

#### 스레드 간 통신 — `queue.Queue`

```python
import queue
import threading

# 스레드 안전한 Queue (Python 표준 라이브러리)
cli_queue = queue.Queue()

# CLI 스레드 → Queue → GUI 메인 스레드
cli_thread = threading.Thread(target=cli_loop, daemon=True)
cli_thread.start()

# GUI에서 Queue 폴링 (tkinter after 사용)
def process_queue():
    while not cli_queue.empty():
        cmd = cli_queue.get()
        execute_and_display(cmd)
    root.after(100, process_queue)  # 100ms 간격
```

#### 멀티스레딩 고려사항

- GUI는 **메인 스레드**에서 실행 (tkinter 요구사항)
- CLI는 **별도 데몬 스레드**에서 실행 (하이브리드 모드)
- `queue.Queue`로 스레드 간 안전한 통신 (Lock 불필요)
- `daemon=True`로 프로그램 종료 시 CLI 스레드 자동 종료
- `root.after()`로 GUI 스레드에서 안전하게 Queue 소비

---

## ⚡ 성능 최적화

- **인덱싱**: SQLite에서 date, category, type 인덱싱 (빠른 검색)
- **스트리밍**: CSV 순차 yield 경로로 집계 시 메모리 절감
- **캐싱**: 카테고리 목록은 메모리에 캐시 가능
- **쿼리 최적화**: WHERE절로 조건 필터링

### 10만 건 기준 성능 분석

#### SQLite vs CSV 성능 비교

| 작업 | SQLite (주 저장소) | CSV (백업) | 병목 원인 |
|------|-------------------|-----------|----------|
| **전체 조회** (`list`) | `ORDER BY + LIMIT` → DB가 처리, 빠름 | 전체 로드 → 메모리 정렬 → 느림 | CSV는 정렬 기능 없음 |
| **조건 검색** (`search`) | `WHERE + INDEX` → 인덱스 활용 | 순차 yield + 필터링 | CSV는 인덱스 없음 |
| **월별 집계** (`summary`) | `WHERE date >= ? AND date < ?` | **순차 yield** (전체 적재 없음) | — |
| **추가** (`add`) | `INSERT` 1건 → ~1ms | `append` 1줄 → ~1ms | 양쪽 모두 빠름 |
| **수정/삭제** | `UPDATE/DELETE` 1건 → ~1ms | 전체 재작성 → 느림 | CSV 행 단위 수정 불가 |

#### CSV 스트리밍 경로: 전체 로드 vs 순차 yield

CSV 파일은 인덱스와 정렬 기능이 없으므로, **정렬이 필요한 경우**와 **불필요한 경우**를 분리합니다:

| 메서드 | 정렬 필요 | 방식 | 메모리 (10만 건) |
|--------|----------|------|-----------------|
| `stream_transactions()` | O (최신순 출력) | 전체 로드 → 정렬 → yield | ~50MB |
| `stream_forward()` | X (집계/카운트) | **순차 yield (1건씩)** | ~500Byte |
| `search_transactions()` | X (정렬은 Service에서) | **순차 yield (필터만)** | ~500Byte |
| `get_month_transactions()` | X (집계 용도) | **순차 yield (필터만)** | ~500Byte |

```python
# csv_repo.py — 순차 yield (전체 적재 없음, 메모리 절감)
def stream_forward(self, limit: Optional[int] = None) -> Generator[Transaction, None, None]:
    """파일 순서 그대로 1건씩 yield — 집계 용도"""
    count = 0
    with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if limit and count >= limit:
                break
            yield Transaction.from_dict(row)   # 1건 변환 → 즉시 반환
            count += 1

# csv_repo.py — 월별 조회도 순차 yield (정렬 없이 필터만)
def get_month_transactions(self, month: str) -> Generator[Transaction, None, None]:
    """월별 거래 조회 — 집계 용도, 순차 yield"""
    with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            tx = Transaction.from_dict(row)
            if from_date <= tx.date < to_date:
                yield tx                       # 조건 맞으면 즉시 반환

# csv_repo.py — 검색도 순차 yield (정렬은 Service 계층에서 처리)
def search_transactions(self, ...) -> Generator[Transaction, None, None]:
    """필터만 적용, 순차 yield"""
    with open(self.transactions_csv, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            tx = Transaction.from_dict(row)
            if from_date and tx.date < from_date:
                continue
            # ... 필터 조건 ...
            yield tx                           # 조건 맞으면 즉시 반환
```

#### 메모리 비교 (10만 건 기준)

```
Before (전체 로드 후 정렬):
  stream_transactions()     → transactions = [tx1, ..., tx100000] → 정렬 → yield
  search_transactions()     → results = [tx1, ..., txN] → 정렬 → yield
  get_month_transactions()  → transactions = [tx1, ..., txN] → 정렬 → yield
  메모리: 10만 × ~500Byte = ~50MB

After (순차 yield 경로 추가):
  stream_forward()          → 1건 읽기 → yield → 1건 읽기 → yield → ...
  search_transactions()     → 1건 읽기 → 필터 → yield → ...
  get_month_transactions()  → 1건 읽기 → 날짜 비교 → yield → ...
  메모리: 1건 × ~500Byte = ~500Byte (10만 배 절감)
```

#### 구조적 한계와 대응

| 한계 | 원인 | 현재 대응 |
|------|------|----------|
| CSV 정렬 조회 | 인덱스 없음, 전체 로드 필수 | SQLite를 주 저장소로 사용, CSV는 백업 전용 |
| CSV 수정/삭제 속도 | 전체 재작성 필요 (10만 건 → ~200ms) | 원자적 임시 파일 교체로 안전성 확보 |
| `list()` 변환 메모리 | 10만 건 전부 메모리에 올림 | `LIMIT` 옵션으로 조회 건수 제한 (기본 10건) |
| `_generate_transaction_id()` | 전체 순회로 최대 ID 탐색 | 10만 건 이상 시 병목, 별도 시퀀스 테이블 고려 필요 |

> **설계 판단**: 이 프로젝트는 개인 가계부로 10만 건 이내를 가정합니다.
> SQLite의 `ORDER BY + LIMIT + INDEX`로 대부분의 조회가 ~10ms 이내에 완료되며,
> CSV는 Dual Write 패턴의 **백업 역할**이므로 조회 성능은 중요하지 않습니다.
> 집계(summary, budget)에서는 순차 yield로 전체 적재 없이 처리합니다.

---

## 🐛 오류 처리

모든 오류는 사용자 친화적으로 표시합니다. **스택트레이스는 절대 출력하지 않습니다.**

### 오류 메시지 형식

모든 오류는 `[오류]` + `[힌트]` 2줄 형식으로 출력합니다:

```
[오류] 원인 메시지
[힌트] 해결 방법
```

### 구현 방식 (`decorators.py`)

`@handle_exceptions` 데코레이터 내부에 **HINT_MAP** 딕셔너리를 두고, 오류 메시지의 키워드에 따라 자동으로 힌트를 매칭합니다:

```python
# decorators.py — 키워드 → 힌트 매핑 테이블
HINT_MAP: dict[str, str] = {
    '미래 날짜':         '오늘 또는 과거 날짜를 입력하세요.',
    '날짜':              '예: 2024-01-15 (YYYY-MM-DD 형식)',
    '타입':              "약자 입력 가능: i(income), e(expense)",
    '카테고리':          'category list로 등록된 카테고리를 확인하세요.',
    '잔액':              '수입 거래를 먼저 추가하세요.',
    '금액':              '금액은 1 이상의 정수로 입력하세요.',
    '거래를 찾을 수 없습니다': 'list 명령으로 거래 ID를 확인하세요.',
    '월 형식':           '예: 2024-01 (YYYY-MM 형식)',
}
```

> **주의**: `'미래 날짜'` 키가 `'날짜'` 키보다 **앞에** 위치합니다.
> `_find_hint()`는 키워드를 순서대로 검사하므로, "미래 날짜는 입력할 수 없습니다" 메시지에서
> `'미래 날짜'`가 먼저 매칭되어 올바른 힌트("오늘 또는 과거 날짜를 입력하세요.")를 출력합니다.
> 만약 순서가 반대라면 `'날짜'`가 먼저 매칭되어 "예: 2024-01-15 (YYYY-MM-DD 형식)" 힌트가 나옵니다.

#### 오류 종류별 힌트 출력

| 예외 종류 | 출력 | 힌트 |
|----------|------|------|
| `ValueError` (입력 오류) | `[오류] {메시지}` | HINT_MAP에서 키워드 매칭 → `[힌트]` 자동 출력 |
| `FileNotFoundError` (파일 오류) | `[오류] 파일을 찾을 수 없습니다: {경로}` | `[힌트] 파일 경로를 확인하세요.` |
| `KeyError` (CSV 헤더 오류) | `[오류] 필수 데이터가 없습니다: {키}` | `[힌트] CSV 헤더를 확인하세요.` |
| `Exception` (그 외) | `[오류] 예기치 않은 오류: {메시지}` | (힌트 없음) |

### 실제 출력 예시

```
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.

[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15 (YYYY-MM-DD 형식)

[오류] 잔액이 부족합니다. 현재 잔액: 100,000원, 부족액: 50,000원
[힌트] 수입 거래를 먼저 추가하세요.

[오류] 거래를 찾을 수 없습니다: TX-999999
[힌트] list 명령으로 거래 ID를 확인하세요.

[오류] 등록되지 않은 카테고리입니다: gaming
[힌트] category list로 등록된 카테고리를 확인하세요.

[오류] 타입은 'income'(i) 또는 'expense'(e)여야 합니다.
[힌트] 약자 입력 가능: i(income), e(expense)

[오류] 파일을 찾을 수 없습니다: data/missing.csv
[힌트] 파일 경로를 확인하세요. 현재 디렉토리 기준 상대 경로도 가능합니다.

[오류] 필수 데이터가 없습니다: 'category'
[힌트] CSV 파일의 헤더(id,date,type,category,amount,memo,tags)를 확인하세요.
```

### 종료 코드

- 정상: `0`
- 오류: `1`

---

## 📝 초기 카테고리

애플리케이션 첫 실행 시 기본 카테고리가 자동 생성됩니다:

**Income (수입)**:
- salary (급여)
- bonus (보너스)
- interest (이자)
- stock_profit (주식 수익)
- bond_profit (채권 수익)
- business_profit (사업 수익)

**Expense (지출)**:
- food (식비)
- transport (교통)
- rent (월세)
- utilities (공과금)
- entertainment (오락)
- healthcare (의료)
- other (기타)

---

## 🔐 데이터 안전성

### Dual Write 패턴 (이중 저장)

모든 쓰기 작업에서 SQLite와 CSV에 **동시 저장**합니다:

#### add_transaction() 실행 흐름

```
add_transaction() 실행
├─ 1. SQLite에 INSERT (주 저장소)
├─ 2. CSV에 append (백업)
├─ 모두 성공 → 반환 성공
└─ 하나 실패 → 경고 메시지 출력
```

#### CSV 쓰기 전략

| 작업 | CSV 처리 방식 | 이유 |
|------|-------------|------|
| **add** | append (한 줄 추가) | 빠르고 안전 |
| **update/delete** | full rewrite (전체 재작성) | 행 단위 수정 불가 → 임시 파일 작성 후 교체 |
| **set_budget** | full rewrite | 동일 |

#### 실제 코드 (sqlite_repo.py)

```python
def add_transaction(self, transaction: Transaction) -> None:
    # 1. SQLite에 저장 (주 저장소)
    self.conn.execute(
        'INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?, ?)',
        (tx.id, tx.date, tx.type, tx.category, tx.amount, tx.memo, tx.tags)
    )
    self.conn.commit()

    # 2. CSV에도 동시 저장 (백업)
    with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([tx.id, tx.date, tx.type, tx.category, tx.amount, tx.memo, tx.tags])
```

### 원자적 갱신 (Atomic Rewrite)

update/delete 시에는 **임시 파일 → 원자적 교체** 패턴을 사용하여, 쓰기 도중 비정상 종료되어도 원본 CSV가 손상되지 않습니다:

```python
# csv_repo.py — _atomic_rewrite()
def _atomic_rewrite(self, rows: list[dict]) -> None:
    """임시 파일에 작성 후 원자적으로 기존 파일 교체"""
    dir_path = os.path.dirname(self.transactions_csv)

    # 1. 같은 디렉토리에 임시 파일 생성
    fd, tmp_path = tempfile.mkstemp(dir=dir_path, suffix='.tmp')
    try:
        # 2. 임시 파일에 전체 데이터 작성
        with os.fdopen(fd, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        # 3. 원자적으로 기존 파일 교체 (os.replace)
        os.replace(tmp_path, self.transactions_csv)
    except Exception:
        # 실패 시 임시 파일 정리 (원본 파일은 그대로 유지)
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise
```

#### 원자적 교체 흐름

```
update/delete 요청
├─ 1. 기존 CSV 읽기 → 메모리에 보관
├─ 2. 메모리에서 수정/삭제 적용
├─ 3. tempfile.mkstemp() → 임시 파일 생성 (같은 폴더)
├─ 4. 임시 파일에 전체 데이터 작성
├─ 5. os.replace(임시 → 원본) → 원자적 교체
│     ├─ 성공 → 원본이 새 데이터로 대체됨
│     └─ 실패 → 임시 파일 삭제, 원본 파일 그대로 유지
└─ 결과: 어떤 경우에도 원본 CSV가 깨지지 않음
```

> `os.replace()`는 운영체제 수준에서 **단일 연산**으로 파일을 교체합니다.
> 중간에 프로세스가 종료되더라도 원본 파일 또는 새 파일 중 하나가 온전히 존재합니다.

### CSV 동기화
모든 쓰기 작업 후 CSV도 동시에 갱신하여 백업 유지

### 중복 방지 및 깨진 행 처리 (import)

import 시 **부분 성공 정책**을 적용합니다:

- **중복 ID**: 이미 존재하는 거래는 자동 스킵
- **깨진 행**: 파싱 실패한 행은 스킵하고 계속 진행
- **리포트**: 스킵된 모든 행의 줄 번호, ID, 사유를 상세 출력

```python
# service.py — import_transactions()
def import_transactions(self, input_path: str) -> Tuple[int, int, List[Dict[str, Any]]]:
    """부분 성공 허용, 깨진 행 리포트 반환"""
    imported = 0
    skipped = 0
    error_report: List[Dict[str, Any]] = []

    for line_num, row in enumerate(reader, start=2):
        try:
            tx = Transaction.from_dict(row)
            if self.repo.get_transaction(tx.id):
                skipped += 1
                error_report.append({
                    'line': line_num, 'id': row.get('id', '?'),
                    'reason': '중복 ID (이미 존재)',
                })
                continue
            self.repo.add_transaction(tx)
            imported += 1
        except Exception as e:
            skipped += 1
            error_report.append({
                'line': line_num, 'id': row.get('id', '?'),
                'reason': str(e),
            })

    return imported, skipped, error_report
```

#### 리포트 출력 예시

```
[완료] transactions.csv (imported=195, skipped=5)

[리포트] 건너뛴 행 상세 (5건):
  행 12: id=TX-000001 → 중복 ID (이미 존재)
  행 45: id=? → invalid literal for int() with base 10: 'abc'
  행 78: id=TX-000050 → 중복 ID (이미 존재)
  행 112: id=? → 등록되지 않은 카테고리입니다: gaming
  행 189: id=TX-000100 → 중복 ID (이미 존재)
```

### 잔액 검증
- expense 거래 추가 시 현재 잔액 초과 불가
- 거부 메시지: `[오류] 잔액이 부족합니다. 현재 잔액: XXX원, 부족액: YYY원`

### 🚫 미래 날짜 차단 (Future Date Blocking)

**목표**: 아직 오지 않은 날짜의 거래 입력을 방지하여 데이터 정합성 보장

#### 차단 원칙

오늘 날짜(`datetime.now().date()`)를 기준으로, 오늘을 **포함**하여 과거 날짜만 허용합니다.
내일 이후의 모든 날짜는 거부됩니다.

```
허용: 2026-12-25 (오늘), 2026-12-24 (어제), 2020-01-01 (과거)
거부: 2026-12-26 (내일), 2027-01-10 (미래)
```

#### 2중 방어 구조

미래 날짜 차단은 **2개 계층**에서 독립적으로 수행합니다:

```
사용자 입력
    │
    ▼
┌─ 1차 방어: CLI 대화형 입력 (base_command.py:_input_date) ─────┐
│  년(YYYY) → 월(MM) → 일(DD) 입력 후                           │
│  input_date > today → [오류] 메시지 출력 → while 루프로 재입력  │
│  (사용자에게 즉각 피드백, 다시 날짜를 입력받음)                  │
└────────────────────────────────────────────────────────────────┘
    │
    ▼  (대화형을 거치지 않는 일체형 모드도 존재)
┌─ 2차 방어: Service 계층 (service.py:add_transaction/update_transaction) ─┐
│  input_date > today → raise ValueError("미래 날짜는 입력할 수 없습니다")   │
│  (@handle_exceptions 데코레이터가 사용자 친화적 메시지로 변환)              │
└──────────────────────────────────────────────────────────────────────────┘
```

#### 1차 방어: CLI 대화형 입력 (`base_command.py:_input_date()`)

```python
# cli/commands/base_command.py — _input_date() (line 74-140)
def _input_date(self, prompt: str, required: bool = True) -> Optional[str]:
    """날짜 입력 (년/월/일 단계별 입력, '-' 자동 생성, 미래 날짜 차단)"""
    import calendar
    from datetime import date as date_cls, datetime as dt_cls
    print(prompt.rstrip())
    while True:                            # ← 미래 날짜 시 while 루프 처음으로 복귀
        # 년도 입력 (4자리 숫자 검증)
        year = input("  년(YYYY): ").strip()
        if not year.isdigit() or len(year) != 4:
            print("[오류] 년도는 4자리 숫자여야 합니다. (예: 2026)")
            continue

        # 월 입력 (1~12 범위 검증)
        month = input(f"  월(MM)  [{year}-]: ").strip()
        # ... (범위 검증 생략)

        # 일 입력 (해당 월의 최대 일수 검증)
        max_day = calendar.monthrange(int(year), int(month))[1]
        day = input(f"  일(DD)  [{year}-{month}-]: ").strip()
        # ... (범위 검증 생략)

        date_str = f"{year}-{month}-{day}"

        # ⭐ 미래 날짜 차단 — 오늘 이후면 에러 메시지 출력 후 while 루프 처음으로
        today = dt_cls.now().date()
        input_date = date_cls(int(year), int(month), int(day))
        if input_date > today:
            print(f"[오류] 미래 날짜는 입력할 수 없습니다: {date_str} (오늘: {today.strftime('%Y-%m-%d')})")
            print("[힌트] 오늘 또는 과거 날짜를 입력하세요.")
            continue                       # ← while True 처음으로 → 년도부터 다시 입력

        print(f"  → {date_str}")
        return date_str                    # ← 미래가 아닌 경우에만 반환
```

**동작 과정**:
```
입력: 2027-01-10
     │
     ▼
input_date = date(2027, 1, 10)
today      = date(2026, 12, 25)
     │
     ▼
2027-01-10 > 2026-12-25? → YES
     │
     ▼
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.
     │
     ▼
continue → while True 처음으로 복귀 → 년도부터 다시 입력
```

#### 2차 방어: Service 계층 (`service.py:add_transaction()`)

```python
# service.py — add_transaction() (line 55-96)
def add_transaction(self, date: str, type_: str, category: str,
                    amount: int, memo=None, tags=None) -> Optional[str]:
    """거래 추가 — 모든 입력 경로에서 호출되는 중앙 검증 지점"""

    # 1단계: 날짜 형식 검증 (YYYY-MM-DD)
    try:
        input_date = datetime.strptime(date, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError("날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")

    # 2단계: ⭐ 미래 날짜 차단
    if input_date > datetime.now().date():
        raise ValueError(
            f"미래 날짜는 입력할 수 없습니다: {date} "
            f"(오늘: {datetime.now().strftime('%Y-%m-%d')})"
        )

    # 3단계: 타입/카테고리/금액/잔액 검증
    # ... (기존 검증 로직)
```

```python
# service.py — update_transaction() (line 125-162)
def update_transaction(self, tx_id: str, date=None, ...) -> bool:
    """거래 수정 — 날짜 변경 시에도 미래 날짜 차단"""
    if date:
        try:
            input_date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError("날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
        # ⭐ 수정 시에도 미래 날짜 차단
        if input_date > datetime.now().date():
            raise ValueError(
                f"미래 날짜는 입력할 수 없습니다: {date} "
                f"(오늘: {datetime.now().strftime('%Y-%m-%d')})"
            )
        tx.date = date
```

#### 적용 범위 (모든 날짜 입력 경로)

| 입력 경로 | 차단 위치 | 차단 방식 |
|-----------|----------|-----------|
| `add` 대화형 (번호 선택 메뉴) | `_input_date()` + `service.add_transaction()` | 즉시 재입력 + ValueError |
| `add` 일체형 (`-date 2027-01-10`) | `service.add_transaction()` | ValueError → `[오류]` + `[힌트]` |
| `update` 대화형 (날짜 변경) | `_input_date()` + `service.update_transaction()` | 즉시 재입력 + ValueError |
| `update` 일체형 (`-date 2027-01-10`) | `service.update_transaction()` | ValueError → `[오류]` + `[힌트]` |
| `import` CSV 가져오기 | `service._validate_date()` | `False` 반환 → 행 스킵 |

#### 실행 결과 (실제 캡처)

```
# 일체형 모드 — 미래 날짜 차단
$ python -m budget_app add -date 2027-01-10 -type income -category salary -amount 100000
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.

# 내일도 차단
$ python -m budget_app add -date 2026-12-26 -type expense -category food -amount 5000
[오류] 미래 날짜는 입력할 수 없습니다: 2026-12-26 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.

# 오늘은 허용
$ python -m budget_app add -date 2026-12-25 -type income -category salary -amount 100000
[저장 완료] id=TX-000001

# 과거도 허용
$ python -m budget_app add -date 2026-12-24 -type expense -category food -amount 10000
[저장 완료] id=TX-000002

# update에서도 미래 날짜 차단
$ python -m budget_app update -id TX-000001 -date 2027-06-01
[오류] 미래 날짜는 입력할 수 없습니다: 2027-06-01 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.
```

---

## 📚 개발 환경

```bash
# 실행 (CLI 모드)
python -m budget_app add

# 실행 (GUI 모드)
python -m budget_app --gui

# 실행 (하이브리드 모드)
python -m budget_app --hybrid

# 도움말
python -m budget_app -help
```

### 저장소 선택 옵션

```bash
# SQLite 사용 (기본값)
python -m budget_app add

# CSV 사용
python -m budget_app --storage csv add

# 환경변수로 지정
export BUDGET_STORAGE=sqlite
python -m budget_app add
```

### 데이터 폴더 변경 (`-data-dir`)

```bash
# 기본 폴더: ./data
python -m budget_app list

# 다른 폴더 지정
python -m budget_app -data-dir /path/to/custom/data list
```

---

## 📋 설계 요약표

| 항목 | 사항 |
|------|------|
| **주 저장소** | SQLite (성능 & 쿼리) |
| **보조 저장소** | CSV (호환성 & 백업) |
| **쓰기 전략** | 이중 저장 (Dual Write) |
| **실행 모드** | CLI / GUI / 하이브리드 (3가지) |
| **모듈 분리** | 20개 파일, 5개 계층 (모델/저장소/서비스/CLI/GUI) |
| **저장소 모듈** | 3개 (추상/SQLite/CSV) |
| **타입 힌트** | 100% 적용 |
| **제너레이터** | 모든 조회/검색 메서드 |
| **데코레이터** | 예외 처리 / 로그 / 시간 측정 (3개) |
| **멀티스레딩** | `threading` + `queue.Queue` (하이브리드 모드) |
| **오류 처리** | `[오류]` + `[힌트]` 메시지, 스택트레이스 금지 |
| **날짜 검증** | 형식(YYYY-MM-DD) + 미래 날짜 차단 (오늘까지만 허용) |
| **종료 코드** | 정상: 0, 오류: 1 |
| **Python** | 3.10+ (표준 라이브러리만 사용) |

---

## 📄 라이선스

이 프로젝트는 교육용입니다.

---

**'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다.**

## 🎯 주요 특징

- **CLI 모드**: 터미널에서 명령어 기반 입력 + **대화형 메뉴 선택** (번호로 명령 선택, 단계별 진행)
- **GUI 모드**: tkinter 기반 메뉴 인터페이스
- **하이브리드 모드**: GUI + CLI 양방향 동기화
- **SQLite + CSV 듀얼 저장**: 주 저장소(SQLite) + 백업(CSV)
- **10가지 필수 기능**: add, list, search, summary, budget, category, update, delete, import, export
- **미래 날짜 차단**: 오늘 이후 날짜 입력을 Service 계층 + CLI 대화형 입력 양쪽에서 거부
- **제너레이터 스트리밍**: 대용량 파일도 메모리 효율적으로 처리
- **데코레이터 분리**: 예외처리, 로그, 시간측정 공통화
- **100% 타입 힌트**: 모든 함수와 메서드에 타입 명시
- **✨ 모듈화 아키텍처**: 각 명령어를 별도 파일로 분리 (유지보수/재사용성↑)

## 📋 필수 요구사항

- **Python**: 3.10 이상
- **라이브러리**: 표준 라이브러리만 사용 (외부 패키지 없음)
  - `sqlite3`: 데이터베이스
  - `csv`: CSV 파일 처리
  - `tkinter`: GUI
  - `threading`: 멀티스레드
  - `queue`: 스레드 간 통신

---

## ✅ 10가지 필수 기능 명세

| # | 기능명 | 설명 | 입력 | 출력 | 코드 위치 |
|---|--------|------|------|------|----------|
| **1** | **add** | 대화형 단계별 입력으로 새 거래 추가 (미래 날짜 차단) | 날짜(년/월/일), 타입, 카테고리, 금액, 메모, 태그 | 거래 ID (`TX-000001`) + 예산 경고 | `cli/commands/add_command.py:AddCommand.execute()` |
| **2** | **list** | 모든 거래를 최신순으로 조회 | `-limit N` (기본: 10) | 거래 테이블 (ID, 날짜, 타입, 카테고리, 금액) | `cli/commands/list_command.py:ListCommand.execute()` |
| **3** | **search** | 다양한 조건으로 거래 필터링 | `-from DATE`, `-to DATE`, `-category`, `-type`, `-q`, `-tag` | 조건 맞는 거래 목록 (최신순) | `cli/commands/search_command.py:SearchCommand.execute()` |
| **4** | **summary** | 월별 수입/지출/잔액 및 카테고리 TOP N | `-month YYYY-MM` (필수), `-top N` (기본: 5) | 총수입/총지출/잔액 + 카테고리별 지출 TOP N | `cli/commands/summary_command.py:SummaryCommand.execute()` |
| **5** | **budget** | 월별 예산 설정 및 조회 | `budget set -month YYYY-MM -amount 금액` | 저장 완료 메시지 | `cli/commands/budget_command.py:BudgetCommand.execute()` |
| **6** | **category** | 카테고리 추가/조회/삭제 | `category add/list/remove` | 카테고리 목록 또는 성공 메시지 | `cli/commands/category_command.py:CategoryCommand.execute()` |
| **7** | **update** | ID 기반 거래 필드 수정 (미래 날짜 차단) | `-id TX-ID -field value` (옵션) | 수정 완료/실패 메시지 | `cli/commands/update_command.py:UpdateCommand.execute()` |
| **8** | **delete** | ID 기반 거래 삭제 | `-id TX-ID` (필수) | 삭제 완료/실패 메시지 | `cli/commands/delete_command.py:DeleteCommand.execute()` |
| **9** | **import** | CSV 파일에서 거래 대량 가져오기 | `-from CSV_파일` (필수) | 처리 건수 (`imported=10, skipped=2`) | `cli/commands/import_command.py:ImportCommand.execute()` |
| **10** | **export** | 거래를 CSV 파일로 저장 | `-out CSV_파일 -month YYYY-MM` 또는 `-from DATE -to DATE` | 내보내기 완료 + 건수 | `cli/commands/export_command.py:ExportCommand.execute()` |

---

## 🚀 실행 방법

### 1. CLI 모드 (명령어 기반)

```bash
# 거래 추가
python -m budget_app add

# 거래 목록 조회
python -m budget_app list --limit 10

# 거래 검색
python -m budget_app search -category food -from 2024-01-01

# 월별 요약
python -m budget_app summary -month 2024-01 -top 3

# 카테고리 관리
python -m budget_app category add
python -m budget_app category list
python -m budget_app category remove

# 예산 설정
python -m budget_app budget set -month 2024-01 -amount 1000000

# 거래 수정/삭제
python -m budget_app update -id TX-000001 -amount 20000
python -m budget_app delete -id TX-000001

# CSV 가져오기/내보내기
python -m budget_app import -from transactions.csv
python -m budget_app export -out output.csv -month 2024-01

# 도움말
python -m budget_app -help
```

### 2. GUI 모드 (메뉴 인터페이스)

```bash
python -m budget_app --gui
```

메뉴 창에서:
- 거래 탭: 추가, 목록, 삭제
- 카테고리 탭: 추가, 목록, 삭제
- 요약 탭: 월별 요약, 카테고리 TOP N
- 설정 탭: 예산 설정

### 3. 하이브리드 모드 (GUI + CLI)

```bash
python -m budget_app --hybrid
```

GUI 창 + CLI 패널 동시 실행, 양방향 동기화

### 4. 모드 선택 (대화형)

```bash
python -m budget_app
```

실행하면 모드 선택 화면이 나타납니다:
```
=== 실행 모드 선택 ===
1. CLI 모드 (명령줄)
2. GUI 모드 (메뉴)
3. 하이브리드 모드 (GUI + CLI)

선택 (1-3): 
```

**1번(CLI 모드)을 선택하면 대화형 명령 선택 메뉴**가 표시되어, 명령어를 몰라도 번호만 선택하면 단계별로 진행할 수 있습니다.

### 5. 명령 실행 결과 (실제 캡처)

> 아래는 실제 프로그램 실행 출력을 그대로 캡처한 결과입니다.

#### 거래 추가 — 일체형 (`add`)

```
$ python -m budget_app add -date 2026-12-22 -type income -category salary -amount 3500000 -memo "12월 급여" -tags "정기수입"
[저장 완료] id=TX-000213

$ python -m budget_app add -date 2026-12-22 -type expense -category food -amount 15000 -memo "점심 식사"
[저장 완료] id=TX-000214
```

#### 거래 목록 조회 (`list`)

```
$ python -m budget_app list --limit 5

거래 목록 (최신순, 최대 5개):
--------------------------------------------------------------------------------
TX-000214 | 2026-12-22 | expense  | food         |       15,000 | 점심 식사
TX-000213 | 2026-12-22 | income   | salary       |    3,500,000 | 12월 급여 [정기수입]
TX-000116 | 2026-12-19 | expense  | food         |       58,000 | 커피
TX-000089 | 2026-12-19 | income   | business_profit |    1,912,000 | 외주수익 [investment]
TX-000013 | 2026-12-19 | expense  | food         |      600,000 | over budget
--------------------------------------------------------------------------------
```

#### 거래 검색 (`search`)

```
$ python -m budget_app search -category food -from 2026-12-01 -to 2026-12-31

검색 결과 (5개):
--------------------------------------------------------------------------------
TX-000214 | 2026-12-22 | expense  | food         |       15,000 | 점심 식사
TX-000013 | 2026-12-19 | expense  | food         |      600,000 | over budget
TX-000116 | 2026-12-19 | expense  | food         |       58,000 | 커피
TX-000010 | 2026-12-17 | expense  | food         |       20,000 | lunch
TX-000008 | 2026-12-16 | expense  | food         |       15,000 | lunch
--------------------------------------------------------------------------------
```

#### 월별 요약 (`summary`)

```
$ python -m budget_app summary -month 2026-12 -top 5

=== 2026-12 월별 요약 ===
총 수입: 16,246,000원
총 지출: 1,287,000원
잔액: 14,959,000원

예산: 1,610,000원 (사용률 79.9%) [정상]

지출 TOP 5
1) food            708,000원
2) entertainment    237,000원
3) healthcare      165,000원
4) utilities       109,000원
5) transport        68,000원
```

#### 카테고리 조회 (`category list`)

```
$ python -m budget_app category list

등록된 카테고리:
- bond_profit
- bonus
- business_profit
- entertainment
- food
- healthcare
- interest
- other
- rent
- salary
- stock_profit
- transport
- utilities
```

#### 거래 수정 (`update`)

```
$ python -m budget_app update -id TX-000214 -amount 18000 -memo "점심 식사 (수정)"
[수정 완료] TX-000214
```

#### 거래 삭제 (`delete`)

```
$ python -m budget_app delete -id TX-000214
[삭제 완료] TX-000214
```

#### CSV 내보내기 (`export`)

```
$ python -m budget_app export -out output.csv -month 2026-12
[완료] output.csv (28 records)
```

#### 오류 발생 시 — `[오류]` + `[힌트]` 출력 (실제 캡처)

```
$ python -m budget_app add -date 2027-01-10 -type income -category salary -amount 100000
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.

$ python -m budget_app add -date 2026-12-26 -type expense -category food -amount 5000
[오류] 미래 날짜는 입력할 수 없습니다: 2026-12-26 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.

$ python -m budget_app add -date 2026-13-01 -type income -category salary -amount 100000
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15 (YYYY-MM-DD 형식)

$ python -m budget_app add -date 2026-12-22 -type income -category gaming -amount 100000
[오류] 등록되지 않은 카테고리입니다: gaming
[힌트] category list로 등록된 카테고리를 확인하세요.

$ python -m budget_app delete -id TX-999999
[오류] 거래를 찾을 수 없습니다: TX-999999

$ python -m budget_app summary -month 2026-13
[오류] 월 형식이 올바르지 않습니다 (YYYY-MM).
```

---

## 🖥️ 대화형 CLI 메뉴 (Interactive CLI Mode)

### 개요

CLI 모드를 대화형으로 선택하면, **10개 명령어를 번호로 선택**할 수 있는 메뉴가 반복 표시됩니다.
각 명령어는 필요한 옵션을 **단계별로 안내**하므로, 사용자가 명령어 문법을 외울 필요가 없습니다.

```
==================================================
       가계부 - CLI 모드 (명령 선택)
==================================================
   1. 거래 추가           새로운 수입/지출을 기록합니다
   2. 거래 목록           최근 거래 내역을 조회합니다
   3. 거래 검색           조건별로 거래를 검색합니다
   4. 월별 요약           월별 수입/지출/예산 현황을 봅니다
   5. 예산 설정           월별 예산을 설정합니다
   6. 카테고리 관리         카테고리를 추가/조회/삭제합니다
   7. 거래 수정           기존 거래 내역을 수정합니다
   8. 거래 삭제           거래 내역을 삭제합니다
   9. CSV 가져오기        CSV 파일에서 거래를 가져옵니다
  10. CSV 내보내기        거래를 CSV 파일로 내보냅니다
   0. 종료
--------------------------------------------------

실행할 명령 번호를 선택하세요 (0-10): 
```

**동작 흐름**:
1. 사용자가 번호(1~10)를 입력하면 해당 명령의 `execute_interactive()` 실행
2. 각 명령어가 필요한 옵션을 **단계별로 질문** (엔터로 스킵 가능)
3. 명령 실행 후 결과 출력
4. `[Enter]`를 누르면 메뉴로 복귀
5. `0`을 입력하면 프로그램 종료

### 설계 원칙: 이중 실행 모드 (Direct + Interactive)

| 모드 | 실행 방법 | 대상 사용자 |
|------|-----------|-------------|
| **직접 실행** | `python -m budget_app search -category food` | 명령어를 아는 사용자 |
| **대화형 실행** | `python -m budget_app` → 1번 → 3번(검색) → 단계별 입력 | 명령어를 모르는 사용자 |

두 모드 모두 동일한 `execute()` 메서드를 호출하므로, 결과가 완전히 동일합니다.

---

### 🔧 대화형 메뉴 구현 코드

#### 1. CLIHandler.run_interactive() — 메뉴 루프

**파일**: `cli/cli_handler.py`

`handle_command(argv=[])`가 호출되면 (인자 없이 CLI 모드 진입 시) `run_interactive()`를 호출합니다.

```python
class CLIHandler:
    """CLI 명령어 라우터 (각 Command 객체로 위임)"""

    # 메뉴 항목 정의: (명령어 키, 화면 표시명, 설명)
    MENU_ITEMS = [
        ('add',      '거래 추가',       '새로운 수입/지출을 기록합니다'),
        ('list',     '거래 목록',       '최근 거래 내역을 조회합니다'),
        ('search',   '거래 검색',       '조건별로 거래를 검색합니다'),
        ('summary',  '월별 요약',       '월별 수입/지출/예산 현황을 봅니다'),
        ('budget',   '예산 설정',       '월별 예산을 설정합니다'),
        ('category', '카테고리 관리',   '카테고리를 추가/조회/삭제합니다'),
        ('update',   '거래 수정',       '기존 거래 내역을 수정합니다'),
        ('delete',   '거래 삭제',       '거래 내역을 삭제합니다'),
        ('import',   'CSV 가져오기',    'CSV 파일에서 거래를 가져옵니다'),
        ('export',   'CSV 내보내기',    '거래를 CSV 파일로 내보냅니다'),
    ]

    def run_interactive(self) -> int:
        """대화형 메뉴로 명령어 선택 및 실행 (무한 루프)"""
        while True:
            # ===== 메뉴 출력 =====
            print("\n" + "=" * 50)
            print("       가계부 - CLI 모드 (명령 선택)")
            print("=" * 50)
            for i, (_, label, desc) in enumerate(self.MENU_ITEMS, 1):
                print(f"  {i:2d}. {label:14s}  {desc}")
            print(f"   0. 종료")
            print("-" * 50)

            # ===== 사용자 입력 =====
            choice = input("\n실행할 명령 번호를 선택하세요 (0-10): ").strip()

            if choice == '0':
                print("\n프로그램을 종료합니다.")
                return 0

            # ===== 입력 검증 =====
            if not choice.isdigit() or int(choice) < 1 or int(choice) > len(self.MENU_ITEMS):
                print("[오류] 0~10 사이의 번호를 입력하세요.")
                continue

            # ===== 선택한 명령어 실행 =====
            idx = int(choice) - 1
            cmd_name, label, _ = self.MENU_ITEMS[idx]
            command = self.commands[cmd_name]

            print(f"\n--- {label} ---")
            command.execute_interactive()  # 각 Command의 대화형 메서드 호출

            input("\n[Enter]를 눌러 메뉴로 돌아갑니다...")

    def handle_command(self, argv: list) -> int:
        """명령어를 해당 Command 객체에 라우팅"""
        if not argv:
            return self.run_interactive()  # 인자 없으면 대화형 메뉴
        # ... (기존 직접 실행 로직)
```

**핵심 설계**:
- `MENU_ITEMS` 리스트로 메뉴 항목을 데이터로 관리 → 번호/라벨/설명을 한 곳에서 유지
- `while True` 무한 루프로 명령 실행 후 메뉴로 복귀
- `execute_interactive()` 호출 → 각 명령어의 대화형 로직으로 위임 (다형성)

---

#### 2. BaseCommand.execute_interactive() — 대화형 실행 메서드

**파일**: `cli/commands/base_command.py`

`execute_interactive()`는 **대화형 메뉴 모드 전용 메서드**입니다.
사용자가 번호를 선택하면 `CLIHandler.run_interactive()`가 이 메서드를 호출하여
사용자에게 필요한 옵션을 **단계별로 질문**한 후, 모은 값을 `execute()`에 전달합니다.

**기본 구현**은 부모 클래스 `BaseCommand`에 있으며, `execute()`를 그대로 호출합니다:

```python
class BaseCommand(ABC):
    """모든 명령어가 상속하는 기본 클래스"""

    @abstractmethod
    def execute(self, **kwargs) -> int:
        """명령어 실행 (서브클래스에서 구현)"""
        pass

    def execute_interactive(self) -> int:
        """대화형 모드 실행 (기본: execute() 호출)
        
        대화형 입력이 필요한 명령어는 이 메서드를 오버라이드하여
        사용자에게 단계별로 옵션을 질문한 후 execute()를 호출합니다.
        이미 대화형인 add 같은 명령어는 오버라이드 없이 그대로 사용합니다.
        """
        return self.execute()
```

**패턴**: Template Method 패턴 — 기본 동작을 부모에 두고, 필요한 서브클래스만 오버라이드

**오버라이드 여부에 따른 두 가지 그룹**:

| 그룹 | 명령어 | 설명 |
|------|--------|------|
| 기본 구현 사용 (오버라이드 X) | `AddCommand` | `execute()` 자체가 `input()`으로 대화형이므로 별도 오버라이드 불필요 |
| 오버라이드 O (9개) | `list`, `search`, `summary`, `budget`, `category`, `update`, `delete`, `import`, `export` | `execute()`는 옵션 파라미터를 받는 비대화형 메서드이므로, `execute_interactive()`에서 사용자에게 옵션을 질문한 후 `execute()`에 전달 |

**호출 경로 비교**:
- **대화형 메뉴**: `run_interactive()` → `command.execute_interactive()` → 사용자 입력 수집 → `execute()`
- **직접 실행** (`python -m budget_app search -category food`): `handle_command()` → `command.execute(category='food')` (execute_interactive를 거치지 않음)

즉, `execute_interactive()`는 대화형 메뉴에서 사용자 입력을 모아 `execute()`에 전달하는 **어댑터 역할**이며, 비즈니스 로직은 `execute()` 하나에만 존재합니다.

---

#### 3. 각 명령어별 execute_interactive() 구현

##### 📋 ListCommand — 거래 목록 (대화형)

**파일**: `cli/commands/list_command.py`

```python
class ListCommand(BaseCommand):
    """거래 목록 조회 (스트리밍 처리)"""

    def execute_interactive(self) -> int:
        """대화형: 조회 건수를 입력받아 목록 조회"""
        limit_input = input("조회할 건수 (기본 10, 엔터 스킵): ").strip()
        limit = int(limit_input) if limit_input.isdigit() else 10
        return self.execute(limit=limit)
```

**동작**: 엔터만 누르면 기본값 10으로 조회, 숫자 입력 시 해당 건수만큼 조회

##### 🔍 SearchCommand — 거래 검색 (대화형)

**파일**: `cli/commands/search_command.py`

```python
class SearchCommand(BaseCommand):
    """거래 검색 (다양한 조건으로 필터링)"""

    def execute_interactive(self) -> int:
        """대화형: 검색 조건을 단계별로 입력"""
        print("검색 조건을 입력하세요 (엔터로 스킵하면 해당 조건 무시):\n")

        from_date = input("  시작 날짜 (YYYY-MM-DD): ").strip() or None
        to_date = input("  종료 날짜 (YYYY-MM-DD): ").strip() or None

        # 등록된 카테고리를 약자와 함께 표시하여 선택 도움
        categories = self.service.get_categories()
        abbr_map = self._get_category_abbr_map()
        print(f"  등록된 카테고리: {self._format_categories_with_abbr(categories)}")
        category = input("  카테고리 (약자 가능): ").strip() or None

        print("  타입: income(i) / expense(e)")
        type_ = input("  타입: ").strip() or None

        q = input("  메모 키워드: ").strip() or None
        tag = input("  태그: ").strip() or None

        return self.execute(
            from_date=from_date, to_date=to_date,
            category=category, type_=type_, q=q, tag=tag
        )
```

**동작**: 6가지 검색 조건을 순서대로 질문, 엔터로 스킵 시 해당 조건 무시 (AND 결합)

##### 📊 SummaryCommand — 월별 요약 (대화형)

**파일**: `cli/commands/summary_command.py`

```python
class SummaryCommand(BaseCommand):
    """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""

    def execute_interactive(self) -> int:
        """대화형: 월과 TOP N을 입력받아 요약 조회"""
        month = None
        while not month:  # 필수 입력 — 빈 값 허용하지 않음
            month = input("조회할 월 (YYYY-MM): ").strip()
            if not month:
                print("[오류] 월은 필수입니다.")

        top_input = input("카테고리 TOP 순위 (기본 5, 엔터 스킵): ").strip()
        top = int(top_input) if top_input.isdigit() else 5
        return self.execute(month=month, top=top)
```

**동작**: 월은 필수(반복 입력), TOP N은 선택(기본 5)

##### 💰 BudgetCommand — 예산 설정 (대화형)

**파일**: `cli/commands/budget_command.py`

```python
class BudgetCommand(BaseCommand):
    """예산 설정 (월별 예산액 저장)"""

    def execute_interactive(self) -> int:
        """대화형: 월과 금액을 입력받아 예산 설정"""
        month = None
        while not month:  # 필수 — 반복 입력
            month = input("예산 설정 월 (YYYY-MM): ").strip()
            if not month:
                print("[오류] 월은 필수입니다.")

        amount = None
        while not amount:  # 필수 — 양수 검증
            amount_input = input("예산 금액 (원): ").strip()
            if amount_input.isdigit() and int(amount_input) > 0:
                amount = amount_input
            else:
                print("[오류] 양수 숫자를 입력하세요.")

        # sub_command='set'을 자동으로 전달
        return self.execute(sub_command='set', month=month, amount=amount)
```

**동작**: 사용자가 `budget set -month ... -amount ...` 문법을 몰라도, 월과 금액만 입력하면 됨

##### 📁 CategoryCommand — 카테고리 관리 (대화형)

**파일**: `cli/commands/category_command.py`

```python
class CategoryCommand(BaseCommand):
    """카테고리 관리 (add/list/remove)"""

    def execute_interactive(self) -> int:
        """대화형: 서브 명령 선택"""
        print("  1. 카테고리 추가")
        print("  2. 카테고리 목록")
        print("  3. 카테고리 삭제")
        choice = input("\n선택 (1-3): ").strip()
        sub_map = {'1': 'add', '2': 'list', '3': 'remove'}
        sub_command = sub_map.get(choice)
        if not sub_command:
            print("[오류] 1~3 사이의 번호를 입력하세요.")
            return 1
        return self.execute(sub_command=sub_command)
```

**동작**: `category add/list/remove` 서브 명령을 번호로 선택

##### ✏️ UpdateCommand — 거래 수정 (대화형)

**파일**: `cli/commands/update_command.py`

```python
class UpdateCommand(BaseCommand):
    """거래 수정 (옵션 기반)"""

    def execute_interactive(self) -> int:
        """대화형: 거래 ID와 수정할 필드를 단계별로 입력"""
        # 최근 거래 5건을 보여줘서 ID 선택을 도움
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        print()

        tx_id = input("수정할 거래 ID (예: TX-000001): ").strip()
        if not tx_id:
            print("[오류] 거래 ID는 필수입니다.")
            return 1

        # 수정할 필드를 단계별로 입력 (엔터 스킵 = 기존 값 유지)
        print("\n수정할 필드를 입력하세요 (엔터로 스킵하면 기존 값 유지):")
        date = input("  날짜 (YYYY-MM-DD): ").strip() or None
        print("  타입: income(i) / expense(e)")
        type_ = input("  타입: ").strip() or None

        categories = self.service.get_categories()
        print(f"  등록된 카테고리: {self._format_categories_with_abbr(categories)}")
        category = input("  카테고리 (약자 가능): ").strip() or None

        amount = input("  금액: ").strip() or None
        memo = input("  메모: ").strip() or None
        tags = input("  태그 (쉼표 구분): ").strip() or None

        return self.execute(
            id=tx_id, date=date, type_=type_,
            category=category, amount=amount, memo=memo, tags=tags
        )
```

**동작**: 최근 거래 5건을 먼저 보여줘서 ID를 쉽게 선택, 각 필드를 엔터로 스킵 가능

##### 🗑️ DeleteCommand — 거래 삭제 (대화형)

**파일**: `cli/commands/delete_command.py`

```python
class DeleteCommand(BaseCommand):
    """거래 삭제"""

    def execute_interactive(self) -> int:
        """대화형: 거래 목록을 보여주고 삭제할 ID 입력"""
        # 최근 거래 5건 표시
        print("최근 거래 목록:")
        transactions = self.service.get_transactions(limit=5)
        if transactions:
            for tx in transactions:
                print(f"  {tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>10,}")
        print()

        tx_id = input("삭제할 거래 ID (예: TX-000001): ").strip()
        if not tx_id:
            print("[오류] 거래 ID는 필수입니다.")
            return 1

        # 삭제 전 확인 (안전장치)
        confirm = input(f"'{tx_id}'를 삭제하시겠습니까? (y/n): ").strip().lower()
        if confirm not in ['y', 'yes']:
            print("[취소] 삭제가 취소되었습니다.")
            return 0
        return self.execute(id=tx_id)
```

**동작**: 거래 목록 표시 → ID 입력 → 삭제 전 확인(y/n) → 실행

##### 📥 ImportCommand — CSV 가져오기 (대화형)

**파일**: `cli/commands/import_command.py`

```python
class ImportCommand(BaseCommand):
    """거래 가져오기 (CSV 파일)"""

    def execute_interactive(self) -> int:
        """대화형: CSV 파일 경로 입력"""
        from_path = input("가져올 CSV 파일 경로: ").strip()
        if not from_path:
            print("[오류] 파일 경로는 필수입니다.")
            return 1
        return self.execute(**{'from': from_path})
```

**동작**: 파일 경로만 입력하면 가져오기 실행

##### 📤 ExportCommand — CSV 내보내기 (대화형)

**파일**: `cli/commands/export_command.py`

```python
class ExportCommand(BaseCommand):
    """거래 내보내기 (CSV 파일)"""

    def execute_interactive(self) -> int:
        """대화형: 내보내기 옵션을 단계별로 입력"""
        out_path = input("내보낼 CSV 파일 경로 (예: export.csv): ").strip()
        if not out_path:
            print("[오류] 파일 경로는 필수입니다.")
            return 1

        # 범위 선택 메뉴
        print("\n범위를 선택하세요:")
        print("  1. 전체 내보내기")
        print("  2. 월별 내보내기")
        print("  3. 기간별 내보내기")
        choice = input("\n선택 (1-3): ").strip()

        opts = {'out': out_path}
        if choice == '2':
            month = input("월 (YYYY-MM): ").strip()
            if month:
                opts['month'] = month
        elif choice == '3':
            from_date = input("시작 날짜 (YYYY-MM-DD): ").strip()
            to_date = input("종료 날짜 (YYYY-MM-DD): ").strip()
            if from_date:
                opts['from'] = from_date
            if to_date:
                opts['to'] = to_date

        return self.execute(**opts)
```

**동작**: 파일 경로 → 범위 선택(전체/월별/기간별) → 필요한 추가 옵션 입력

---

### 🔄 대화형 ↔ 직접 실행 흐름 비교

```
[ 직접 실행 ]
python -m budget_app search -category food -from 2026-12-01
    ↓
CLIHandler.handle_command(argv)
    ↓
SearchCommand.execute(category='food', from_date='2026-12-01')
    ↓
결과 출력


[ 대화형 실행 ]
python -m budget_app → 1번(CLI) → 3번(검색)
    ↓
CLIHandler.run_interactive()
    ↓
SearchCommand.execute_interactive()
    ├── input("시작 날짜"): 2026-12-01
    ├── input("카테고리"): food
    └── (나머지 엔터 스킵)
    ↓
SearchCommand.execute(category='food', from_date='2026-12-01')
    ↓
결과 출력
```

**핵심**: `execute_interactive()`는 **대화형 메뉴 전용 메서드**로, 사용자에게 옵션을 단계별로 질문하여 입력을 모은 후 `execute()`를 호출합니다. 직접 실행 시에는 호출되지 않으며, 비즈니스 로직은 `execute()` 하나에만 존재하므로 두 경로의 결과가 항상 동일합니다.

---

### 📊 명령어별 대화형 입력 항목 요약

| # | 명령어 | 대화형 입력 항목 | 필수 항목 | 선택 항목 (엔터 스킵) |
|---|--------|-----------------|-----------|----------------------|
| 1 | add | 날짜(년/월/일), 타입, 카테고리, 금액, 메모, 태그, 확인 | 날짜, 타입, 카테고리, 금액 | 메모, 태그 |
| 2 | list | 조회 건수 | - | 조회 건수 (기본 10) |
| 3 | search | 시작일, 종료일, 카테고리, 타입, 메모 키워드, 태그 | - | 모두 선택 |
| 4 | summary | 월(YYYY-MM), TOP N | 월 | TOP N (기본 5) |
| 5 | budget | 월(YYYY-MM), 금액 | 월, 금액 | - |
| 6 | category | 서브 명령(1.추가/2.목록/3.삭제) | 서브 명령 | - |
| 7 | update | 거래 ID, 날짜, 타입, 카테고리, 금액, 메모, 태그 | 거래 ID | 나머지 모두 |
| 8 | delete | 거래 ID, 삭제 확인(y/n) | 거래 ID | - |
| 9 | import | CSV 파일 경로 | 파일 경로 | - |
| 10 | export | 파일 경로, 범위(전체/월별/기간별), 월 또는 시작·종료일 | 파일 경로 | 범위 옵션 |

---

## 📊 10가지 기능 상세 설명

### 1️⃣ add (거래 추가) - `cli/commands/add_command.py`

**기능**: 대화형 입력으로 새 거래 추가
- 날짜: 연(YYYY), 월(MM), 일(DD) 각각 입력 (단계별 검증)
- **미래 날짜 차단**: 오늘 이후 날짜는 입력 불가 (`_input_date()`에서 즉시 거부 → 재입력)
- 타입: income/expense (약자 i/e 지원)
- 카테고리: 등록된 카테고리 선택 (약자 지원)
- 금액: 양수 (잔액 검증)
- 메모/태그: 선택사항
- 확인 단계: y(저장)/n(취소)/e(수정)
- **출력**: 거래 ID + 예산 초과 경고 (if any)
- **검증**: 미래 날짜 차단 + 잔액 부족 시 거래 거부

**실제 코드 구현** (`cli/commands/add_command.py:AddCommand.execute()`):

AddCommand는 **2가지 실행 경로**를 가집니다:
- **일체형 모드**: 모든 인자가 CLI에서 제공되면 대화 없이 바로 저장
- **대화형 모드**: 인자가 부족하면 단계별로 사용자에게 질문

```python
class AddCommand(BaseCommand):
    """거래 추가 (대화형, 단계별 검증)"""

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 추가 (일체형 CLI 인자 또는 대화형 입력)"""
        # ===== 일체형 모드: 필수 인자가 모두 있으면 대화 없이 바로 저장 =====
        date = kwargs.get('date')
        type_ = kwargs.get('type')
        category = kwargs.get('category')
        amount_str = kwargs.get('amount')
        memo = kwargs.get('memo')
        tags = kwargs.get('tags')

        if date and type_ and category and amount_str:
            # 타입/카테고리 약자 변환 후 Service에 저장 요청
            # → Service.add_transaction()에서 미래 날짜 차단 + 모든 검증 수행
            tx_id = self.service.add_transaction(date, type_, category, int(amount_str), memo, tags)
            if tx_id:
                print(f"[저장 완료] id={tx_id}")
                return 0
            return 1

        # ===== 대화형 모드: 인자가 부족하면 단계별 입력 =====
        try:
            print("\n=== 거래 추가 ===")

            # STEP 1: 날짜 입력 — BaseCommand._input_date() 사용
            # _input_date()는 년(YYYY) → 월(MM) → 일(DD)을 단계별로 입력받고
            # 각 단계에서 형식 검증 + 범위 검증 + ⭐미래 날짜 차단을 수행합니다
            date = self._input_date("날짜 (YYYY-MM-DD): ", required=True)

            # STEP 2: 타입 입력 — BaseCommand._input_type() 사용
            type_ = self._input_type("타입 income(i)/expense(e): ", required=True)

            # STEP 3: 카테고리 입력 — BaseCommand._input_category() 사용
            category = self._input_category("카테고리 (약자로 입력): ", type_filter=type_, required=True)

            # STEP 4: 금액 입력 — BaseCommand._input_int() 사용
            amount = self._input_int("금액 (양수): ", positive=True, required=True)

            # STEP 5: 메모와 태그 (선택사항)
            memo = input("메모(선택, 엔터 스킵): ").strip() or None
            tags = input("태그(쉼표로 구분, 엔터 스킵): ").strip() or None

            # STEP 6: 입력 내용 확인 (y:저장/n:취소/e:수정)
            while True:
                print("\n=== 입력 내용 확인 ===")
                print(f"날짜: {date}")
                print(f"타입: {type_}")
                print(f"카테고리: {category}")
                print(f"금액: {amount:,}원")
                print(f"메모: {memo or '(없음)'}")
                print(f"태그: {tags or '(없음)'}")

                confirm = input("\n저장하시겠습니까? (y:저장/n:취소/e:수정): ").strip().lower()
                if confirm in ['y', 'yes']:
                    tx_id = self.service.add_transaction(date, type_, category, amount, memo, tags)
                    if tx_id:
                        print(f"[저장 완료] id={tx_id}")
                        if type_ == 'expense':
                            warning = self.service.check_budget_warning(date)
                            if warning:
                                print(warning)
                        return 0
                elif confirm in ['n', 'no']:
                    print("[취소] 거래 추가가 취소되었습니다.")
                    return 0
                elif confirm in ['e', 'edit']:
                    # 수정할 필드 선택 (1-6번) → 해당 필드만 재입력
                    ...
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
```

> **핵심**: 대화형 모드에서는 `_input_date()`가 **입력 시점에** 미래 날짜를 차단하고,
> 일체형 모드에서는 `service.add_transaction()`이 **저장 시점에** 미래 날짜를 차단합니다.
> 두 경로 모두에서 미래 날짜가 거부되므로, 어떤 방식으로 실행해도 미래 날짜 입력이 불가능합니다.

**실행 흐름 (사용 예시)**:
```bash
# === 대화형 모드 ===
$ python -m budget_app add
=== 거래 추가 ===
날짜 (YYYY-MM-DD):
  년(YYYY): 2026
  월(MM)  [2026-]: 12
  일(DD)  [2026-12-]: 25
  → 2026-12-25
타입 income(i)/expense(e): e
  등록된 카테고리: food(fo), transport(tr), rent(re), ...
카테고리 (약자로 입력): fo
금액 (양수): 15000
메모(선택, 엔터 스킵): 점심
태그(쉼표로 구분, 엔터 스킵): meal

=== 입력 내용 확인 ===
날짜: 2026-12-25
타입: expense
카테고리: food
금액: 15,000원
메모: 점심
태그: meal

저장하시겠습니까? (y:저장/n:취소/e:수정): y
[저장 완료] id=TX-000001
```

```bash
# === 미래 날짜 입력 시도 (대화형 모드) ===
$ python -m budget_app add
=== 거래 추가 ===
날짜 (YYYY-MM-DD):
  년(YYYY): 2027
  월(MM)  [2027-]: 01
  일(DD)  [2027-01-]: 10
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.
  년(YYYY):                  ← 다시 입력 요청 (반복)
```

```bash
# === 일체형 모드 ===
$ python -m budget_app add -date 2026-12-25 -type income -category salary -amount 3500000
[저장 완료] id=TX-000002

# === 미래 날짜 입력 시도 (일체형 모드) ===
$ python -m budget_app add -date 2027-01-10 -type income -category salary -amount 100000
[오류] 미래 날짜는 입력할 수 없습니다: 2027-01-10 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.
```

**검증 처리 (2중 방어)**:

| 검증 항목 | CLI 대화형 (`_input_date`) | Service 계층 (`add_transaction`) | 검증 시점 |
|-----------|--------------------------|--------------------------------|-----------|
| ✅ 연: 4자리 숫자 | `year.isdigit() and len(year) == 4` | `datetime.strptime()` | 입력 시 |
| ✅ 월: 1~12 범위 | `1 <= month_num <= 12` | `datetime.strptime()` | 입력 시 |
| ✅ 일: 해당 월의 유효 범위 | `calendar.monthrange()` | `datetime.strptime()` | 입력 시 |
| ✅ **미래 날짜 차단** | **`input_date > today → 재입력`** | **`input_date > today → ValueError`** | **입력 시 + 저장 시** |
| ✅ 타입 | `_input_type()` | `type_ not in ['income','expense']` | 입력 시 + 저장 시 |
| ✅ 카테고리 | `_input_category()` | `repo.category_exists()` | 입력 시 + 저장 시 |
| ✅ 금액 | `_input_int(positive=True)` | `amount <= 0` | 입력 시 + 저장 시 |
| ✅ 잔액 초과 | — | `current_balance < amount` | 저장 시 |
| ✅ 메모/태그 | 선택사항 (엔터 스킵) | 선택사항 | — |

---

### 2️⃣ list (거래 목록) - `cli/commands/list_command.py`

**기능**: 최신순 거래 목록 조회 (스트리밍 처리)
- 옵션: `-limit N` (기본값: 10)
- 스트리밍 처리: `service.get_transactions()` → `repo.stream_transactions()` (메모리 효율)
- **출력**: 테이블 형식 (ID, 날짜, 타입, 카테고리, 금액, 메모, 태그)

**실제 코드 구현** (`cli/commands/list_command.py:ListCommand.execute()`):
```python
class ListCommand(BaseCommand):
    """거래 목록 조회 (스트리밍 처리)"""

    def execute(self, limit: int = 10, **kwargs) -> int:
        """거래 목록 조회 (스트리밍 처리로 메모리 효율)"""
        try:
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
        print("-" * 80)  # 80자 길이의 구분선
        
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
        return 0  # 정상 종료
        
    except Exception as e:  # 예상 밖의 오류 처리
        print(f"[오류] {str(e)}")
        return 1
```

**실행 흐름 (사용 예시)**:
```bash
$ python -m budget_app list --limit 10

거래 목록 (최신순, 최대 10개):
--------------------------------------------------------------------------------
TX-000003 | 2024-01-15 | expense  | food         |     15,000 | 점심 [meal]
TX-000002 | 2024-01-14 | income   | salary       |  3,000,000 |
TX-000001 | 2024-01-10 | expense  | transport    |     20,000 | 택시
--------------------------------------------------------------------------------
```

**메모리 효율성** (제너레이터 스트리밍):
```python
# 1. repo.stream_transactions() 호출 (제너레이터 생성)
#    → 아직 거래를 메모리에 로드하지 않음
generator = repo.stream_transactions(limit=10)

# 2. list() 호출 시 제너레이터를 순회하면서 메모리 로드
#    → 각 거래를 하나씩 가져오면서 처리
transactions = list(generator)  # 필요한 10개만 메모리에 로드

# 3. 결과: 100만 건 파일도 10개만 메모리에 로드 (약 1KB)
```

**포맷팅 상세**:
| 항목 | 포맷 | 설명 |
|------|------|------|
| ID | `TX-000003` | 거래 고유 ID |
| 날짜 | `2024-01-15` | YYYY-MM-DD 형식 |
| 타입 | `expense ` | 왼쪽 정렬 8자 (income/expense) |
| 카테고리 | `food        ` | 왼쪽 정렬 12자 |
| 금액 | `15,000` | 오른쪽 정렬 12자, 천단위 쉼표 (`:>12,`) |
| 메모/태그 | `점심 [meal]` | 선택사항 (있으면 추가) |

---

### 3️⃣ search (거래 검색) - `cli/commands/search_command.py`

**기능**: 다양한 조건으로 거래 필터링 (AND 조건)
- 옵션들:
  - `-from DATE` / `-to DATE`: 날짜 범위
  - `-category CAT`: 카테고리 (약자 지원)
  - `-type TYPE`: income/expense (약자 지원)
  - `-q QUERY`: 메모에서 검색
  - `-tag TAG`: 태그 검색
- **조합 검색**: 모든 조건 AND로 결합 (SQL WHERE절)
- **출력**: 조건 맞는 거래 목록 (최신순)

**실제 코드 구현** (`cli/commands/search_command.py:SearchCommand.execute()`):
```python
class SearchCommand(BaseCommand):
    """거래 검색 (다양한 조건으로 필터링)"""

    def execute(self,
                from_date: Optional[str] = None,
                to_date: Optional[str] = None,
                category: Optional[str] = None,
                type_: Optional[str] = None,
                q: Optional[str] = None,
                tag: Optional[str] = None,
                **kwargs) -> int:
        """거래 검색 (다양한 조건으로 필터링)"""
        try:

        # ===== 카테고리 약자 변환 (fo → food, tr → transport) =====
        if category:
            abbr_map = self._get_category_abbr_map()
            if category.lower() in abbr_map:  # 약자 목록에 있는지 확인
                category = abbr_map[category.lower()]  # 약자 → 전체 이름으로 변환

        # ===== 타입 약자 변환 (i → income, e → expense) =====
        if type_:
            if type_.lower() in self.TYPE_ABBR_MAP:  # TYPE_ABBR_MAP = {'i': 'income', 'e': 'expense'}
                type_ = self.TYPE_ABBR_MAP[type_.lower()]  # 약자 → 전체 이름으로 변환

        # ===== Service 계층으로 검색 요청 =====
        # 모든 조건을 AND로 결합하여 검색
        # - from_date가 있으면: date >= from_date
        # - to_date가 있으면: date <= to_date
        # - category가 있으면: category = category
        # - type_이 있으면: type = type
        # - query가 있으면: memo LIKE %query%
        # - tag가 있으면: tags LIKE %tag%
        transactions = self.service.search_transactions(
            from_date=from_date,
            to_date=to_date,
            category=category,
            type_=type_,
            query=query,
            tag=tag,
        )

        # ===== 검색 결과가 없는 경우 처리 =====
        if not transactions:
            print("[정보] 검색 결과가 없습니다.")
            return 0

        # ===== 검색 결과 출력 =====
        print(f"\n검색 결과 ({len(transactions)}개):")
        print("-" * 80)
        
        # 각 거래를 반복하면서 출력
        for tx in transactions:
            # 메모 존재 여부 확인 → 있으면 출력, 없으면 빈 문자열
            memo_str = f" | {tx.memo}" if tx.memo else ""
            # list와 달리 태그는 출력하지 않음 (공간 절약)
            print(f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}")
        
        # 테이블 푸터 출력
        print("-" * 80)
        return 0  # 정상 종료
        
    except Exception as e:  # 예상 밖의 오류 처리
        print(f"[오류] {str(e)}")
        return 1
```

**실행 흐름 (사용 예시)**:
```bash
# 1. 카테고리 검색 (약자 지원)
$ python -m budget_app search -category fo
검색 결과 (5개):
--------------------------------------------------------------------------------
TX-000003 | 2024-01-15 | expense  | food         |     15,000 | 점심
TX-000001 | 2024-01-10 | expense  | food         |     12,000 | 아침
TX-000002 | 2024-01-05 | expense  | food         |     10,000 | 저녁
...

# 2. 기간 + 타입 조합 검색
$ python -m budget_app search -from 2024-01-01 -to 2024-01-31 -type e
검색 결과 (8개):
(2024-01에 expense 거래 8개 출력)

# 3. 모든 조건 조합 검색 (AND 조건)
$ python -m budget_app search -from 2024-01-01 -to 2024-01-31 -type e -category fo -q 점심
검색 결과 (2개):
(2024-01에 expense이고 food 카테고리이고 메모에 "점심"이 포함된 거래 2개)

# 4. 태그 검색
$ python -m budget_app search -tag meal
검색 결과 (10개):
(tags에 "meal"이 포함된 거래 10개)
```

**검색 로직** (AND 조건):
```
WHERE (from_date가 있으면 date >= from_date)
  AND (to_date가 있으면 date <= to_date)
  AND (category가 있으면 category = category)
  AND (type_이 있으면 type = type)
  AND (query가 있으면 memo LIKE %query%)
  AND (tag가 있으면 tags LIKE %tag%)
ORDER BY date DESC, id DESC
```

**지원하는 조건**:
| 옵션 | 형식 | 설명 | 예시 |
|------|------|------|------|
| `-from` | DATE | 시작 날짜 (포함) | `-from 2024-01-01` |
| `-to` | DATE | 종료 날짜 (포함) | `-to 2024-01-31` |
| `-category` | CAT | 카테고리 (약자 가능) | `-category fo` 또는 `-category food` |
| `-type` | TYPE | 타입 (약자 가능) | `-type e` 또는 `-type expense` |
| `-q` | QUERY | 메모 키워드 | `-q 점심` |
| `-tag` | TAG | 태그 | `-tag meal` |

---

### 4️⃣ summary (월별 요약) - `cli/commands/summary_command.py`

**기능**: 월별 수입/지출/잔액 및 카테고리별 지출 TOP N
- 옵션 (필수): `-month YYYY-MM`
- 옵션 (선택): `-top N` (기본값: 5)
- **출력**: 총 수입/지출/잔액 + 예산 사용률 + 카테고리 TOP N

**실제 코드 구현** (`cli/commands/summary_command.py:SummaryCommand.execute()`):
```python
class SummaryCommand(BaseCommand):
    """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""

    def execute(self, month: Optional[str] = None, top: int = 5, **kwargs) -> int:
        """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""
        try:
            if not month:
            print("[오류] -month YYYY-MM 옵션이 필수입니다.")
            return 1

        top_n = int(top)
        
        # Service 계층으로부터 월별 요약 데이터 조회
        # get_month_summary()는 다음을 계산하여 반환:
        # - 총 수입 (income 거래의 합)
        # - 총 지출 (expense 거래의 합)
        # - 잔액 (총 수입 - 총 지출)
        # - 카테고리별 지출 TOP N
        # - 예산 정보 (있으면 사용률/초과 여부)
        summary = self.service.get_month_summary(month, top_n=top_n)

        # ===== 출력: 헤더 =====
        print(f"\n=== {summary['month']} 월별 요약 ===")
        
        # ===== 출력: 수입/지출/잔액 =====
        print(f"총 수입: {summary['income']:,}원")      # 천단위 쉼표 적용
        print(f"총 지출: {summary['expense']:,}원")
        print(f"잔액: {summary['balance']:,}원")

        # ===== 출력: 예산 정보 (있으면 표시) =====
        if summary['budget']:  # 예산이 설정되어 있으면
            budget = summary['budget']
            rate = budget['rate']  # 사용률 (percentage)
            status = "초과" if budget['exceeded'] else "정상"  # 초과 여부
            
            # 예산: XXX원 (사용률 YYY%) [상태]
            print(f"\n예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]")
            
            # 초과된 경우 경고 메시지 출력
            if budget['exceeded']:
                excess = budget['used'] - budget['amount']  # 초과액 = 사용액 - 예산
                print(f"[경고] 예산을 {excess:,}원 초과했습니다!")

        # ===== 출력: 카테고리별 지출 TOP N =====
        if summary['category_top']:  # 카테고리 데이터가 있으면
            print(f"\n지출 TOP {len(summary['category_top'])}")  # 실제 개수 출력
            
            # enumerate(list, 1)로 1부터 시작하는 번호 생성
            for i, (cat, amount) in enumerate(summary['category_top'], 1):
                # 카테고리명 왼쪽 정렬 12자, 금액 오른쪽 정렬 10자, 천단위 쉼표
                print(f"{i}) {cat:12} {amount:>10,}원")
        else:
            # 해당 월에 거래가 없는 경우
            print("\n[정보] 해당 월의 거래가 없습니다.")

        return 0  # 정상 종료
        
    except Exception as e:  # 예상 밖의 오류 처리
        print(f"[오류] {str(e)}")
        return 1
```

**실행 흐름 (사용 예시)**:
```bash
$ python -m budget_app summary -month 2024-01 -top 3

=== 2024-01 월별 요약 ===
총 수입: 3,000,000원
총 지출: 215,000원
잔액: 2,785,000원

예산: 500,000원 (사용률 43.0%) [정상]

지출 TOP 3
1) rent           150,000원
2) food            45,000원
3) transport       20,000원
```

**계산 로직**:
```
총 수입 = SUM(amount WHERE type='income' AND SUBSTR(date,1,7)='2024-01')
총 지출 = SUM(amount WHERE type='expense' AND SUBSTR(date,1,7)='2024-01')
잔액 = 총 수입 - 총 지출

예산 사용률(%) = (총 지출 / 예산액) * 100
초과 여부 = 총 지출 > 예산액

카테고리 TOP N = SELECT category, SUM(amount)
                 WHERE type='expense' AND SUBSTR(date,1,7)='2024-01'
                 GROUP BY category
                 ORDER BY SUM(amount) DESC
                 LIMIT N
```

---

### 5️⃣ budget (예산 설정) - `cli/commands/budget_command.py`

**기능**: 월별 예산 설정
- 명령어: `budget set -month YYYY-MM -amount 금액`
- 옵션 (모두 필수): `-month YYYY-MM`, `-amount 금액`
- **출력**: 저장 완료 메시지
- **연계**: `summary` 명령에서 예산 사용률/초과 경고 표시

**실제 코드 구현** (`cli/commands/budget_command.py:BudgetCommand.execute()`):
```python
class BudgetCommand(BaseCommand):
    """예산 설정 (월별 예산액 저장)"""

    @handle_exceptions
    def execute(self, sub_command: Optional[str] = None, month: Optional[str] = None, amount: Optional[str] = None, **kwargs) -> int:
        """예산 설정 (월별 예산액 저장)"""
        try:
            if sub_command != 'set':
                print("[오류] 'budget set' 형식으로 사용하세요.")
                return 1

            if not month or not amount:
                print("[오류] -month YYYY-MM -amount <금액> 옵션이 필수입니다.")
                return 1

            self.service.set_budget(month, int(amount))

            print(f"[저장 완료] {month} 예산 {int(amount):,}원")
            return 0
    except Exception as e:  # 예상 밖의 오류 처리
        print(f"[오류] {str(e)}")
        return 1
```

**실행 흐름 (사용 예시)**:
```bash
$ python -m budget_app budget set -month 2024-01 -amount 500000
[저장 완료] 2024-01 예산 500,000원
```

---

### 6️⃣ category (카테고리 관리) - `cli/commands/category_command.py`

**기능**: 카테고리 추가/조회/삭제
- 명령어 (3가지):
  1. `category add`: 새 카테고리 추가 (대화형)
  2. `category list`: 등록된 카테고리 목록
  3. `category remove`: 카테고리 삭제 (사용 중 불가)
- **출력**: 카테고리 목록 또는 성공/실패 메시지

**실제 코드 구현** (`cli/commands/category_command.py:CategoryCommand.execute()`):
```python
class CategoryCommand(BaseCommand):
    """카테고리 관리 (add/list/remove)"""

    @handle_exceptions
    def execute(self, sub_command: Optional[str] = None, **kwargs) -> int:
        """카테고리 관리 (add/list/remove)"""
        try:
            if sub_command == 'add':
                name = input("카테고리명: ").strip()
                self.service.add_category(name)
                print(f"[저장 완료] category={name}")
                return 0

            elif sub_command == 'list':
                categories = self.service.get_categories()
                print("\n등록된 카테고리:")
                for cat in categories:
                    print(f"- {cat}")
                return 0

            elif sub_command == 'remove':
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
```

**실행 흐름 (사용 예시)**:
```bash
$ python -m budget_app category add
카테고리명: office
[저장 완료] category=office

$ python -m budget_app category list
등록된 카테고리:
- entertainment
- food
- healthcare
- office
- rent

$ python -m budget_app category remove
삭제할 카테고리명: office
[삭제 완료] office
```

---

### 7️⃣ update (거래 수정) - `cli/commands/update_command.py`

**기능**: ID 기반 거래 필드 수정 (옵션 방식)
- 필수 옵션: `-id TX-ID`
- 선택 옵션: `-date`, `-type`, `-category`, `-amount`, `-memo`, `-tags`
- **약자 변환**: 카테고리/타입 약자 자동 변환
- **미래 날짜 차단**: 날짜 수정 시에도 미래 날짜 입력 불가 (Service 계층에서 검증)
- **출력**: 수정 완료/실패 메시지

**실제 코드 구현** (`cli/commands/update_command.py:UpdateCommand.execute()`):
```python
class UpdateCommand(BaseCommand):
    """거래 수정 (옵션 기반)"""

    def execute(self,
                id: Optional[str] = None,
                date: Optional[str] = None,
                type_: Optional[str] = None,
                category: Optional[str] = None,
                amount: Optional[str] = None,
                memo: Optional[str] = None,
                tags: Optional[str] = None,
                **kwargs) -> int:
        """거래 수정 (옵션 기반)"""
        try:
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            if amount:
                amount = int(amount)

            if category:
                abbr_map = self._get_category_abbr_map()
                if category.lower() in abbr_map:
                    category = abbr_map[category.lower()]

            if type_:
                if type_.lower() in self.TYPE_ABBR_MAP:
                    type_ = self.TYPE_ABBR_MAP[type_.lower()]

            success = self.service.update_transaction(
                id,
                date=date,
                type_=type_,
                category=category,
                amount=amount,
                memo=memo,
                tags=tags
            )

            if success:
                print(f"[수정 완료] {id}")
                return 0
            else:
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
```

**실행 흐름 (사용 예시)**:
```bash
# 1. 금액 수정
$ python -m budget_app update -id TX-000001 -amount 20000
[수정 완료] TX-000001

# 2. 여러 필드 수정
$ python -m budget_app update -id TX-000001 -amount 20000 -memo "택시 운임" -type e
[수정 완료] TX-000001

# 3. 없는 ID
$ python -m budget_app update -id TX-999999 -amount 100
[오류] 거래를 찾을 수 없습니다: TX-999999

# 4. 미래 날짜로 수정 시도 → 차단
$ python -m budget_app update -id TX-000001 -date 2027-06-01
[오류] 미래 날짜는 입력할 수 없습니다: 2027-06-01 (오늘: 2026-12-25)
[힌트] 오늘 또는 과거 날짜를 입력하세요.
```

---

### 8️⃣ delete (거래 삭제) - `cli/commands/delete_command.py`

**기능**: ID 기반 거래 삭제
- 필수 옵션: `-id TX-ID`
- **출력**: 삭제 완료/실패 메시지

**실제 코드 구현** (`cli/commands/delete_command.py:DeleteCommand.execute()`):
```python
class DeleteCommand(BaseCommand):
    """거래 삭제"""

    def execute(self, id: Optional[str] = None, **kwargs) -> int:
        """거래 삭제"""
        try:
            if not id:
                print("[오류] -id <거래ID> 옵션이 필수입니다.")
                return 1

            success = self.service.delete_transaction(id)

            if success:
                print(f"[삭제 완료] {id}")
                return 0
            else:
                print(f"[오류] 거래를 찾을 수 없습니다: {id}")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
```

**실행 흐름 (사용 예시)**:
```bash
# 1. 거래 삭제
$ python -m budget_app delete -id TX-000001
[삭제 완료] TX-000001

# 2. 없는 ID
$ python -m budget_app delete -id TX-999999
[오류] 거래를 찾을 수 없습니다: TX-999999
```

---

### 9️⃣ import (CSV 가져오기) - `cli/commands/import_command.py`

**기능**: CSV 파일에서 거래 대량 가져오기
- 필수 옵션: `-from CSV_파일`
- CSV 형식: `id, date, type, category, amount, memo, tags`
- **중복 방지**: 기존 ID는 자동으로 스킵
- **출력**: 처리 건수 (imported, skipped)

**실제 코드 구현** (`cli/commands/import_command.py:ImportCommand.execute()`):
```python
class ImportCommand(BaseCommand):
    """거래 가져오기 (CSV 파일)"""

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 가져오기 (CSV 파일)"""
        try:
            from_path = kwargs.get('from')
            if not from_path:
                print("[오류] -from <csv파일> 옵션이 필수입니다.")
                return 1

            imported, skipped = self.service.import_transactions(from_path)

            print(f"[완료] {from_path} (imported={imported}, skipped={skipped})")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
```

**CSV 파일 형식**:
```csv
id,date,type,category,amount,memo,tags
TX-000010,2024-01-20,expense,food,25000,저녁,meal
TX-000011,2024-01-21,income,salary,3000000,,
TX-000012,2024-01-22,expense,transport,15000,택시,
```

**실행 흐름 (사용 예시)**:
```bash
$ python -m budget_app import -from input.csv
[완료] input.csv (imported=10, skipped=2)

# 10개는 새로 추가, 2개는 중복 ID로 건너뜀
```

---

### 🔟 export (CSV 내보내기) - `cli/commands/export_command.py`

**기능**: 거래를 CSV 파일로 저장
- 필수 옵션: `-out CSV_파일`
- 범위 옵션 (둘 중 하나):
  - `-month YYYY-MM`: 특정 월 내보내기
  - `-from DATE -to DATE`: 기간별 내보내기
- **출력**: 내보내기 완료 + 건수

**실제 코드 구현** (`cli/commands/export_command.py:ExportCommand.execute()`):
```python
class ExportCommand(BaseCommand):
    """거래 내보내기 (CSV 파일)"""

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 내보내기 (CSV 파일)"""
        try:
            out_path = kwargs.get('out')
            if not out_path:
                print("[오류] -out <csv파일> 옵션이 필수입니다.")
                return 1

            month = kwargs.get('month')
            from_date = kwargs.get('from')
            to_date = kwargs.get('to')

            count = self.service.export_transactions(out_path, month=month, from_date=from_date, to_date=to_date)

            print(f"[완료] {out_path} ({count} records)")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
```

**실행 흐름 (사용 예시)**:
```bash
# 1. 월별 내보내기
$ python -m budget_app export -out 2024-01.csv -month 2024-01
[완료] 2024-01.csv (31 records)

# 2. 기간별 내보내기
$ python -m budget_app export -out range.csv -from 2024-01-01 -to 2024-01-31
[완료] range.csv (31 records)
```

**생성되는 CSV 파일**:
```csv
id,date,type,category,amount,memo,tags
TX-000001,2024-01-10,expense,transport,20000,택시,
TX-000002,2024-01-14,income,salary,3000000,,
TX-000003,2024-01-15,expense,food,15000,점심,meal
```

---

## 💾 데이터 저장 구조

### 저장 위치 (3개 이상 파일)

```
./data/
├── budget.db           # SQLite 데이터베이스 (주 저장소)
├── transactions.csv    # 거래 내역 (백업)
├── categories.csv      # 카테고리 목록 (백업)
└── budgets.csv         # 예산 정보 (백업)
```

### SQLite 테이블 구조

#### transactions 테이블
```sql
CREATE TABLE transactions (
    id TEXT PRIMARY KEY,           -- TX-000001 형식
    date TEXT NOT NULL,            -- YYYY-MM-DD
    type TEXT NOT NULL,            -- 'income' 또는 'expense'
    category TEXT NOT NULL,        -- 등록된 카테고리
    amount INTEGER NOT NULL,       -- 양수 (원)
    memo TEXT,                     -- 메모 (선택)
    tags TEXT,                     -- 쉼표로 구분된 태그 (선택)
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스
CREATE INDEX idx_date ON transactions(date);
CREATE INDEX idx_category ON transactions(category);
CREATE INDEX idx_type ON transactions(type);
```

#### categories 테이블
```sql
CREATE TABLE categories (
    name TEXT PRIMARY KEY,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

#### budgets 테이블
```sql
CREATE TABLE budgets (
    month TEXT PRIMARY KEY,        -- YYYY-MM
    amount INTEGER NOT NULL,       -- 양수 (원)
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### CSV 스키마 (import/export)

#### transactions.csv
```
id,date,type,category,amount,memo,tags
TX-000001,2024-01-15,expense,food,15000,점심,meal
TX-000002,2024-01-14,income,salary,3000000,,
TX-000003,2024-01-10,expense,transport,20000,택시,
```

**필수 열**: id, date, type, category, amount
**선택 열**: memo, tags

**규칙**:
- 인코딩: UTF-8
- 헤더: 반드시 포함
- 날짜: YYYY-MM-DD 형식 (미래 날짜 불가 — 오늘까지만 허용)
- 타입: 'income' 또는 'expense'
- 카테고리: 등록된 카테고리만 사용
- 금액: 양수 (정수)
- 태그: 쉼표로 구분 (예: "meal,lunch")

#### categories.csv
```
name,created_at
food,2024-01-01T10:00:00
transport,2024-01-01T10:00:00
...
```

#### budgets.csv
```
month,amount,created_at
2024-01,500000,2024-01-01T10:00:00
2024-02,600000,2024-02-01T10:00:00
```

---

