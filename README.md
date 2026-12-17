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

## 💾 데이터 저장 구조

### 저장 위치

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
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,meal
2024-01-14,income,salary,3000000,,
```

**필수 열**: date, type, category, amount
**선택 열**: memo, tags

**규칙**:
- 인코딩: UTF-8
- 헤더: 반드시 포함
- 날짜: YYYY-MM-DD 형식
- 타입: 'income' 또는 'expense'
- 카테고리: 등록된 카테고리만 사용
- 태그: 쉼표로 구분 (예: "meal,lunch")

## 📊 주요 명령어 상세 설명

### add (거래 추가)

**대화형 입력**:
```bash
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택, 엔터 스킵): 점심
태그(쉼표로 구분, 엔터 스킵): meal
[저장 완료] id=TX-000001
```

### list (거래 목록)

```bash
$ python -m budget_app list --limit 10
TX-000003 | 2024-01-15 | expense  | food      |     15000
TX-000002 | 2024-01-14 | income   | salary    |   3000000
TX-000001 | 2024-01-10 | expense  | transport |     20000
```

### search (거래 검색)

```bash
# 기간별
$ python -m budget_app search -from 2024-01-01 -to 2024-01-31

# 카테고리별
$ python -m budget_app search -category food

# 타입별
$ python -m budget_app search -type expense

# 메모 검색
$ python -m budget_app search -q 점심

# 태그 검색
$ python -m budget_app search -tag meal
```

### summary (월별 요약)

```bash
$ python -m budget_app summary -month 2024-01 -top 3
=== 2024-01 월별 요약 ===
총 수입: 3000000원
총 지출: 215000원
잔액: 2785000원

예산: 500000원 (사용률 43.0%) [정상]

지출 TOP 3
1) rent           150000원
2) food            45000원
3) transport       20000원
```

### category (카테고리 관리)

```bash
# 카테고리 추가
$ python -m budget_app category add
카테고리명: office

# 카테고리 목록
$ python -m budget_app category list
- entertainment
- food
- healthcare
- office
- other
- rent
- transport
- utilities

# 카테고리 삭제 (사용 중이면 불가)
$ python -m budget_app category remove
삭제할 카테고리명: office
[삭제 완료] office
```

### budget (예산 설정)

```bash
$ python -m budget_app budget set -month 2024-01 -amount 500000
[저장 완료] 2024-01 예산 500000원
```

예산은 `summary` 실행 시 자동으로 함께 표시됩니다.

### update (거래 수정)

```bash
# 옵션 기반
$ python -m budget_app update -id TX-000001 -amount 20000
[수정 완료] TX-000001

# 여러 필드 수정
$ python -m budget_app update -id TX-000001 -amount 20000 -memo "택시 운임"
```

### delete (거래 삭제)

```bash
$ python -m budget_app delete -id TX-000001
[삭제 완료] TX-000001
```

### import/export (CSV 가져오기/내보내기)

```bash
# CSV 가져오기
$ python -m budget_app import -from input.csv
[완료] input.csv (imported=10, skipped=2)

# 월별 내보내기
$ python -m budget_app export -out 2024-01.csv -month 2024-01
[완료] 2024-01.csv (31 records)

# 기간별 내보내기
$ python -m budget_app export -out range.csv -from 2024-01-01 -to 2024-01-31
[완료] range.csv (31 records)
```

## 🏗️ 프로젝트 구조

```
budget_app/
├── __init__.py              # 패키지 초기화
├── __main__.py              # CLI 진입점
├── models.py                # 데이터 모델 (Transaction, Category, Budget)
├── decorators.py            # 공통 데코레이터
├── service.py               # 비즈니스 로직 (CLI + GUI 공유)
├── modes.py                 # 실행 모드 (CLI/GUI/하이브리드)
├── cli/                     # CLI 모듈
│   ├── __init__.py
│   ├── parser.py           # 명령줄 옵션 파서
│   └── cli_handler.py      # 10가지 명령어 처리
├── gui/                     # GUI 모듈 (tkinter)
│   ├── __init__.py
│   └── gui_app.py          # GUI 메인 애플리케이션
└── repository/              # 저장소 (SQLite + CSV)
    ├── __init__.py
    ├── abstract.py         # 추상 베이스 클래스
    ├── sqlite_repo.py      # SQLite 구현
    └── csv_repo.py         # CSV 구현

data/                        # 데이터 저장 폴더 (자동 생성)
├── budget.db
├── transactions.csv
├── categories.csv
└── budgets.csv
```

## 🔑 설계 원칙

### 1. 멀티 저장소 패턴
- **SQLite**: 주 저장소 (빠른 쿼리, 인덱싱, 트랜잭션)
- **CSV**: 백업 및 호환성용 (import/export, 외부 도구)
- **이중 저장(Dual Write)**: 모든 쓰기 작업에서 SQLite + CSV 동시 저장

### 2. 계층 분리
- **Model**: 데이터 구조 (dataclass)
- **Repository**: 저장소 접근 (추상 클래스)
- **Service**: 비즈니스 로직 (CLI + GUI 공유)
- **CLI/GUI**: 사용자 인터페이스

### 3. 제너레이터 스트리밍
모든 조회/검색 메서드는 제너레이터를 반환하여 메모리 효율성 보장:
```python
def stream_transactions(self, limit: Optional[int] = None) 
    -> Generator[Transaction, None, None]:
    # yield로 하나씩 반환
```

### 4. 데코레이터 적용
공통 관심사를 데코레이터로 분리:
- `@handle_exceptions`: 예외를 사용자 메시지로 변환
- `@measure_time`: 실행 시간 측정 (0.1초 이상일 때만 출력)
- `@log_execution`: 실행 로그 (필요시 활성화)

### 5. 100% 타입 힌트
모든 함수 매개변수와 반환 타입을 명시:
```python
def add_transaction(
    self,
    date: str,
    type_: str,
    category: str,
    amount: int,
    memo: Optional[str] = None,
    tags: Optional[str] = None,
) -> Optional[str]:
```

## ⚡ 성능 최적화

- **인덱싱**: SQLite에서 date, category, type 인덱싱
- **스트리밍**: 대용량 CSV도 메모리에 한 번에 로드하지 않음
- **캐싱**: 카테고리 목록은 메모리에 캐시 가능
- **쿼리 최적화**: WHERE절로 조건 필터링

## 🐛 오류 처리

모든 오류는 사용자 친화적으로 표시:

```
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

**절대 스택트레이스를 출력하지 않습니다.**

종료 코드:
- 정상: 0
- 오류: 1

## 📝 초기 카테고리

애플리케이션 첫 실행 시 기본 카테고리가 자동 생성됩니다:
- food (식비)
- transport (교통)
- rent (월세)
- utilities (공과금)
- entertainment (오락)
- healthcare (의료)
- other (기타)

## 🔐 데이터 안전성

### 원자적 갱신
update/delete 시에는:
1. 임시 파일에 작성
2. 기존 파일 교체 (원자적)

### CSV 동기화
모든 쓰기 작업 후 CSV도 동시에 갱신하여 백업 유지

### 중복 방지
import 시 기존 ID는 자동으로 스킵

## 📚 개발 환경

```bash
# 실행 (CLI 모드)
python -m budget_app add

# 실행 (GUI 모드)
python -m budget_app --gui

# 실행 (하이브리드 모드)
python -m budget_app --hybrid
```

## 📄 라이선스

이 프로젝트는 교육용입니다.

---

**'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다.**
