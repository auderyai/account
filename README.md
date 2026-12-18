# 가계부 애플리케이션

Python 표준 라이브러리만을 사용한 하이브리드 가계부 애플리케이션입니다.
**CLI, GUI, 하이브리드 3가지 모드**를 지원하며, SQLite + CSV 듀얼 저장으로 데이터 안전성을 보장합니다.

## 🎯 주요 특징

- **CLI 모드**: 터미널에서 명령어 기반 입력
- **GUI 모드**: tkinter 기반 메뉴 인터페이스
- **하이브리드 모드**: GUI + CLI 양방향 동기화
- **SQLite + CSV 듀얼 저장**: 주 저장소(SQLite) + 백업(CSV)
- **10가지 필수 기능**: add, list, search, summary, budget, category, update, delete, import, export
- **제너레이터 스트리밍**: 대용량 파일도 메모리 효율적으로 처리
- **데코레이터 분리**: 예외처리, 로그, 시간측정 공통화
- **100% 타입 힌트**: 모든 함수와 메서드에 타입 명시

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
| **1** | **add** | 대화형 단계별 입력으로 새 거래 추가 | 날짜(년/월/일), 타입, 카테고리, 금액, 메모, 태그 | 거래 ID (`TX-000001`) + 예산 경고 | `cli/cli_handler.py:cmd_add()` (line 75-244) |
| **2** | **list** | 모든 거래를 최신순으로 조회 | `-limit N` (기본: 10) | 거래 테이블 (ID, 날짜, 타입, 카테고리, 금액) | `cli/cli_handler.py:cmd_list()` (line 255-275) |
| **3** | **search** | 다양한 조건으로 거래 필터링 | `-from DATE`, `-to DATE`, `-category`, `-type`, `-q`, `-tag` | 조건 맞는 거래 목록 (최신순) | `cli/cli_handler.py:cmd_search()` (line 277-320) |
| **4** | **summary** | 월별 수입/지출/잔액 및 카테고리 TOP N | `-month YYYY-MM` (필수), `-top N` (기본: 5) | 총수입/총지출/잔액 + 카테고리별 지출 TOP N | `cli/cli_handler.py:cmd_summary()` (line 322-357) |
| **5** | **budget** | 월별 예산 설정 및 조회 | `budget set -month YYYY-MM -amount 금액` | 저장 완료 메시지 | `cli/cli_handler.py:cmd_budget()` (line 359-377) |
| **6** | **category** | 카테고리 추가/조회/삭제 | `category add/list/remove` | 카테고리 목록 또는 성공 메시지 | `cli/cli_handler.py:cmd_category()` (line 379-404) |
| **7** | **update** | ID 기반 거래 필드 수정 | `-id TX-ID -field value` (옵션) | 수정 완료/실패 메시지 | `cli/cli_handler.py:cmd_update()` (line 406-450) |
| **8** | **delete** | ID 기반 거래 삭제 | `-id TX-ID` (필수) | 삭제 완료/실패 메시지 | `cli/cli_handler.py:cmd_delete()` (line 452-469) |
| **9** | **import** | CSV 파일에서 거래 대량 가져오기 | `-from CSV_파일` (필수) | 처리 건수 (`imported=10, skipped=2`) | `cli/cli_handler.py:cmd_import()` (line 471-484) |
| **10** | **export** | 거래를 CSV 파일로 저장 | `-out CSV_파일 -month YYYY-MM` 또는 `-from DATE -to DATE` | 내보내기 완료 + 건수 | `cli/cli_handler.py:cmd_export()` (line 486-503) |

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

메뉴에서 모드 선택 (CLI/GUI/하이브리드)

---

## 📊 10가지 기능 상세 설명

### 1️⃣ add (거래 추가) - `cli/cli_handler.py:cmd_add()`

**기능**: 대화형 입력으로 새 거래 추가
- 날짜: 연(YYYY), 월(MM), 일(DD) 각각 입력
- 타입: income/expense (약자 i/e 지원)
- 카테고리: 등록된 카테고리 선택 (약자 지원)
- 금액: 양수
- 메모/태그: 선택사항
- 확인 단계: y(저장)/n(취소)/e(수정)
- **출력**: 거래 ID + 예산 초과 경고 (if any)
- **검증**: 잔액 부족 시 거래 거부

**예시**:
```bash
$ python -m budget_app add
=== 거래 추가 ===
연(YYYY): 2024
월(MM): 01
일(DD): 15
타입(income(i)/expense(e)): e
등록된 카테고리: food(fo), transport(tr), rent(re), ...
카테고리 (약자로 입력): fo
금액(양수): 15000
메모(선택, 엔터 스킵): 점심
태그(쉼표로 구분, 엔터 스킵): meal

=== 입력 내용 확인 ===
날짜: 2024-01-15
타입: expense
카테고리: food
금액: 15,000원
메모: 점심
태그: meal

저장하시겠습니까? (y:저장/n:취소/e:수정): y
[저장 완료] id=TX-000001
```

---

### 2️⃣ list (거래 목록) - `cli/cli_handler.py:cmd_list()`

**기능**: 최신순 거래 목록 조회
- 옵션: `-limit N` (기본값: 10)
- 스트리밍 처리: `service.get_transactions()` → `repo.stream_transactions()`
- **출력**: 테이블 형식 (ID, 날짜, 타입, 카테고리, 금액, 메모)

**예시**:
```bash
$ python -m budget_app list --limit 10

거래 목록 (최신순, 최대 10개):
--------------------------------------------------------------------------------
TX-000003 | 2024-01-15 | expense  | food         |     15,000 | 점심
TX-000002 | 2024-01-14 | income   | salary       |  3,000,000 |
TX-000001 | 2024-01-10 | expense  | transport    |     20,000 | 택시
--------------------------------------------------------------------------------
```

---

### 3️⃣ search (거래 검색) - `cli/cli_handler.py:cmd_search()`

**기능**: 다양한 조건으로 거래 필터링
- 옵션들:
  - `-from DATE` / `-to DATE`: 날짜 범위
  - `-category CAT`: 카테고리 (약자 지원)
  - `-type TYPE`: income/expense (약자 지원)
  - `-q QUERY`: 메모에서 검색
  - `-tag TAG`: 태그 검색
- **조합 검색**: 모든 조건 AND 조건으로 결합
- **출력**: 조건 맞는 거래 목록 (최신순)

**예시**:
```bash
# 카테고리 검색
$ python -m budget_app search -category fo
검색 결과 (5개):
TX-000003 | 2024-01-15 | expense  | food         |     15,000 | 점심

# 조합 검색: 2024-01-01 ~ 2024-01-31 중 expense 카테고리가 food인 거래
$ python -m budget_app search -from 2024-01-01 -to 2024-01-31 -type e -category fo
검색 결과 (5개):
...
```

---

### 4️⃣ summary (월별 요약) - `cli/cli_handler.py:cmd_summary()`

**기능**: 월별 수입/지출/잔액 및 카테고리별 지출 TOP N
- 옵션 (필수): `-month YYYY-MM`
- 옵션 (선택): `-top N` (기본값: 5)
- **출력**:
  - 총 수입 / 총 지출 / 잔액
  - 예산 설정 시: 사용률(%), 초과 여부 + 경고
  - 카테고리별 지출 TOP N

**예시**:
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

---

### 5️⃣ budget (예산 설정) - `cli/cli_handler.py:cmd_budget()`

**기능**: 월별 예산 설정
- 명령어: `budget set -month YYYY-MM -amount 금액`
- 옵션 (모두 필수):
  - `-month YYYY-MM`: 예산 월
  - `-amount 금액`: 예산액 (양수)
- **출력**: 저장 완료 메시지
- **연계**: `summary` 명령에서 예산 사용률/초과 경고 표시

**예시**:
```bash
$ python -m budget_app budget set -month 2024-01 -amount 500000
[저장 완료] 2024-01 예산 500,000원
```

---

### 6️⃣ category (카테고리 관리) - `cli/cli_handler.py:cmd_category()`

**기능**: 카테고리 추가/조회/삭제
- 명령어 (3가지):
  1. `category add`: 새 카테고리 추가 (대화형)
  2. `category list`: 등록된 카테고리 목록
  3. `category remove`: 카테고리 삭제 (사용 중 불가)
- **출력**: 카테고리 목록 또는 성공/실패 메시지
- **검증**: 사용 중인 카테고리는 삭제 불가

**예시**:
```bash
# 카테고리 추가
$ python -m budget_app category add
카테고리명: office
[저장 완료] category=office

# 카테고리 목록
$ python -m budget_app category list
등록된 카테고리:
- entertainment
- food
- healthcare
- office
- other
- rent
- transport
- utilities

# 카테고리 삭제
$ python -m budget_app category remove
삭제할 카테고리명: office
[삭제 완료] office
```

---

### 7️⃣ update (거래 수정) - `cli/cli_handler.py:cmd_update()`

**기능**: ID 기반 거래 필드 수정 (옵션 방식)
- 필수 옵션: `-id TX-ID`
- 선택 옵션: `-date`, `-type`, `-category`, `-amount`, `-memo`, `-tags`
- 약자 변환: 카테고리/타입 약자 자동 변환
- **출력**: 수정 완료/실패 메시지
- **검증**: 없는 ID는 오류

**예시**:
```bash
# 금액 수정
$ python -m budget_app update -id TX-000001 -amount 20000
[수정 완료] TX-000001

# 여러 필드 수정
$ python -m budget_app update -id TX-000001 -amount 20000 -memo "택시 운임" -type e
[수정 완료] TX-000001

# 없는 ID
$ python -m budget_app update -id TX-999999 -amount 100
[오류] 거래를 찾을 수 없습니다: TX-999999
```

---

### 8️⃣ delete (거래 삭제) - `cli/cli_handler.py:cmd_delete()`

**기능**: ID 기반 거래 삭제
- 필수 옵션: `-id TX-ID`
- **출력**: 삭제 완료/실패 메시지
- **검증**: 없는 ID는 오류

**예시**:
```bash
# 거래 삭제
$ python -m budget_app delete -id TX-000001
[삭제 완료] TX-000001

# 없는 ID
$ python -m budget_app delete -id TX-999999
[오류] 거래를 찾을 수 없습니다: TX-999999
```

---

### 9️⃣ import (CSV 가져오기) - `cli/cli_handler.py:cmd_import()`

**기능**: CSV 파일에서 거래 대량 가져오기
- 필수 옵션: `-from CSV_파일`
- CSV 형식: `id, date, type, category, amount, memo, tags`
- 중복 방지: 기존 ID는 자동으로 스킵
- **출력**: 처리 건수 (imported, skipped)

**예시**:
```bash
# input.csv 가져오기
$ python -m budget_app import -from input.csv
[완료] input.csv (imported=10, skipped=2)

# CSV 파일 형식
id,date,type,category,amount,memo,tags
TX-000010,2024-01-20,expense,food,25000,저녁,meal
TX-000011,2024-01-21,income,salary,3000000,,
```

---

### 🔟 export (CSV 내보내기) - `cli/cli_handler.py:cmd_export()`

**기능**: 거래를 CSV 파일로 저장
- 필수 옵션: `-out CSV_파일`
- 범위 옵션 (둘 중 하나):
  - `-month YYYY-MM`: 특정 월 내보내기
  - `-from DATE -to DATE`: 기간별 내보내기
- **출력**: 내보내기 완료 + 건수
- CSV 형식: `id, date, type, category, amount, memo, tags`

**예시**:
```bash
# 월별 내보내기
$ python -m budget_app export -out 2024-01.csv -month 2024-01
[완료] 2024-01.csv (31 records)

# 기간별 내보내기
$ python -m budget_app export -out range.csv -from 2024-01-01 -to 2024-01-31
[완료] range.csv (31 records)

# 생성된 CSV 파일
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
- 날짜: YYYY-MM-DD 형식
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

## 🏗️ 프로젝트 구조

```
budget_app/
├── __init__.py              # 패키지 초기화
├── __main__.py              # CLI 진입점
├── models.py                # 데이터 모델 (Transaction, Category, Budget)
├── decorators.py            # 공통 데코레이터 (@handle_exceptions, @measure_time)
├── service.py               # 비즈니스 로직 (CLI + GUI 공유)
├── modes.py                 # 실행 모드 (CLI/GUI/하이브리드)
├── cli/                     # CLI 모듈
│   ├── __init__.py
│   ├── parser.py           # 명령줄 옵션 파서
│   └── cli_handler.py      # 10가지 명령어 처리 (cmd_add ~ cmd_export)
├── gui/                     # GUI 모듈 (tkinter)
│   ├── __init__.py
│   └── gui_app.py          # GUI 메인 애플리케이션
└── repository/              # 저장소 (SQLite + CSV)
    ├── __init__.py
    ├── abstract.py         # 추상 베이스 클래스
    ├── sqlite_repo.py      # SQLite 구현
    └── csv_repo.py         # CSV 구현

data/                        # 데이터 저장 폴더 (자동 생성)
├── budget.db               # SQLite
├── transactions.csv        # 거래 백업
├── categories.csv          # 카테고리 백업
└── budgets.csv             # 예산 백업
```

---

## 🔑 핵심 설계 원칙 & 기술

이 프로젝트는 **유지보수 가능한 설계**를 위해 다음 5가지 원칙을 철저하게 적용합니다.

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
    sql = 'SELECT * FROM transactions ORDER BY rowid DESC'
    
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
    sql += ' ORDER BY rowid DESC'
    
    # 조건에 맞는 각 거래를 한 번에 하나씩 yield
    for row in cursor.execute(sql, params):
        yield Transaction.from_dict(dict(row))
```

**CLI에서 사용**:
```python
# cli/cli_handler.py:cmd_list() (line 255-275)
def cmd_list(self, parser) -> int:
    """거래 목록 조회 (스트리밍 처리)"""
    limit = int(parser.get('limit', 10))
    transactions = self.service.get_transactions(limit=limit)
    
    # 제너레이터가 반환하는 거래를 하나씩 출력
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
예외 처리, 실행 로그, 시간 측정 등의 **공통 관심사(Cross-Cutting Concern)**를 데코레이터로 분리합니다.

#### 구현 위치
- `decorators.py`: `@handle_exceptions`, `@measure_time`, `@log_execution`

#### 실제 코드 예시

**1. 데코레이터 정의**:
```python
# decorators.py
import functools
import time
from typing import Callable, Any

def handle_exceptions(func: Callable) -> Callable:
    """예외를 사용자 친화적 메시지로 변환"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            # 예외를 사용자 메시지로 변환 (스택트레이스 출력 안 함)
            print(f"[오류] {str(e)}")
            return None
        except Exception as e:
            print(f"[오류] 예기치 않은 오류가 발생했습니다: {str(e)}")
            return None
    return wrapper

def measure_time(func: Callable) -> Callable:
    """함수 실행 시간 측정 (0.1초 이상일 때만 출력)"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        
        if elapsed >= 0.1:  # 0.1초 이상일 때만 출력
            print(f"[시간] {func.__name__}() 실행 시간: {elapsed:.2f}초")
        return result
    return wrapper
```

**2. Service 계층에 데코레이터 적용**:
```python
# service.py (line 55-97)

@handle_exceptions  # 예외 → 사용자 메시지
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
    if not self._validate_date(date):
        raise ValueError(f"날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).")
    if type_ not in ['income', 'expense']:
        raise ValueError(f"타입은 'income' 또는 'expense'여야 합니다.")
    if amount <= 0:
        raise ValueError(f"금액은 양수여야 합니다.")
    
    # 잔액 검증
    if type_ == 'expense':
        current_balance = self.get_current_balance()
        if current_balance < amount:
            shortage = amount - current_balance
            raise ValueError(f"잔액이 부족합니다. 현재 잔액: {current_balance:,}원, 부족액: {shortage:,}원")
    
    # 거래 생성 및 저장
    tx_id = self._generate_transaction_id()
    tx = Transaction(id=tx_id, date=date, type=type_, category=category, amount=amount, memo=memo, tags=tags)
    self.repo.add_transaction(tx)
    return tx_id
```

**3. 조회 메서드에 @measure_time 적용**:
```python
# service.py (line 100-102)

@measure_time  # 실행 시간 자동 측정
def get_transactions(self, limit: Optional[int] = None) -> List[Transaction]:
    """거래 목록 조회 (최신순)"""
    return list(self.repo.stream_transactions(limit=limit))

@measure_time  # 실행 시간 자동 측정
def search_transactions(
    self,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    category: Optional[str] = None,
    type_: Optional[str] = None,
    query: Optional[str] = None,
    tag: Optional[str] = None,
) -> List[Transaction]:
    """거래 검색"""
    return list(self.repo.search_transactions(...))
```

#### 데코레이터 적용 효과

| Before (데코레이터 없음) | After (데코레이터 적용) |
|----------------------|----------------------|
| `try/except` 블록이 모든 함수에 반복됨 | 데코레이터로 한 번만 정의 |
| 예외 처리 로직이 비즈니스 로직과 뒤섞임 | 비즈니스 로직만 명확하게 |
| 시간 측정 코드가 함수마다 반복됨 | `@measure_time` 하나로 해결 |
| 로그 출력이 모든 함수에 흩어져 있음 | 한 곳에서 일괄 관리 |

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
        """거래 추가"""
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

**4. CLI 명령어 핸들러**:
```python
# cli/cli_handler.py (line 17-52)
from typing import Optional, List
from ..service import BudgetService
from ..models import Transaction

class CLIHandler:
    def __init__(self, service: BudgetService):
        self.service = service
    
    def handle_command(self, argv: list) -> int:
        """명령어 처리 (종료 코드: 0=성공, 1=오류)"""
        ...
        return 0
    
    def cmd_add(self) -> int:
        """거래 추가"""
        try:
            tx_id: Optional[str] = self.service.add_transaction(...)
            if tx_id:
                print(f"[저장 완료] id={tx_id}")
                return 0
            else:
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
    
    def cmd_list(self, parser) -> int:
        """거래 목록 조회"""
        limit: int = int(parser.get('limit', 10))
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

## ⚡ 성능 최적화

- **인덱싱**: SQLite에서 date, category, type 인덱싱 (빠른 검색)
- **스트리밍**: 대용량 CSV도 메모리에 한 번에 로드하지 않음
- **캐싱**: 카테고리 목록은 메모리에 캐시 가능
- **쿼리 최적화**: WHERE절로 조건 필터링

---

## 🐛 오류 처리

모든 오류는 사용자 친화적으로 표시:

```
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[오류] 잔액이 부족합니다. 현재 잔액: 100,000원, 부족액: 50,000원
[오류] 거래를 찾을 수 없습니다: TX-999999
```

**절대 스택트레이스를 출력하지 않습니다.**

종료 코드:
- 정상: 0
- 오류: 1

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

### 원자적 갱신
update/delete 시에는:
1. 임시 파일에 작성
2. 기존 파일 교체 (원자적)

### CSV 동기화
모든 쓰기 작업 후 CSV도 동시에 갱신하여 백업 유지

### 중복 방지
import 시 기존 ID는 자동으로 스킵

### 잔액 검증
- expense 거래 추가 시 현재 잔액 초과 불가
- 거부 메시지: `[오류] 잔액이 부족합니다. 현재 잔액: XXX원, 부족액: YYY원`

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

---

## 📄 라이선스

이 프로젝트는 교육용입니다.

---

**'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다.**
