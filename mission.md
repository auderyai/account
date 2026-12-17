# 콘솔 가계부 프로젝트 미션

## 개요

**'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다.**

이번에 만드는 가계부는 단순한 프로그램이 아니라, 다음을 모두 지원하는 **하이브리드 애플리케이션**입니다:

- **CLI 모드**: 터미널에서 명령어 기반 입력
- **GUI 모드**: tkinter 기반 메뉴 UI
- **하이브리드 모드**: GUI 창 하단에 CLI 출력, 양방향 동기화

제너레이터 스트리밍, 데코레이터 분리, 타입 힌트까지 구조를 제대로 챙기는 **유지보수 가능한 설계**로 완성합니다.

---

## 1. 미션 목표

Python으로 **파일 입출력 기반의 하이브리드 가계부 애플리케이션**을 구현하는 과제입니다. 수입과 지출 내역을 단순히 저장하는 수준을 넘어, 다음을 포함한 **"작은 서비스" 형태**로 완성합니다:

### 실행 모드 (3가지)

1. **CLI 모드** (기본)
   ```bash
   python -m budget_app add
   python -m budget_app list --limit 10
   ```

2. **GUI 모드**
   ```bash
   python -m budget_app --gui
   ```
   - tkinter 기반 메뉴 인터페이스
   - 버튼/입력 필드로 모든 명령어 실행

3. **하이브리드 모드**
   ```bash
   python -m budget_app --hybrid
   ```
   - GUI 창 + CLI 패널 동시 실행
   - GUI에서 명령 입력 → CLI 패널에 출력
   - CLI에서 명령 입력 → GUI 창에 반영
   - 양방향 동기화

### 주요 기능

- 수정/삭제
- 검색
- 월별 요약
- 카테고리 관리
- 예산 초과 경고

학습자는 터미널에서 명령어를 입력해 다음을 수행합니다:
- 내역 추가(`add`)
- 목록 조회(`list`)
- 특정 조건으로 검색(`search`)
- 월별 요약 및 카테고리 리포트 출력(`summary`)
- 데이터 내보내기(`export`)
- 기존 파일 가져오기(`import`)

**데이터는 프로그램 종료 후에도 유지되도록 SQLite(주) + CSV(백업) 듀얼 저장**으로 영구 저장해야 합니다.

### 주요 설계 원칙

1. **SQLite + CSV 듀얼 저장(필수)**: SQLite는 주 저장소, CSV는 백업/호환성용
2. **제너레이터 스트리밍**: 저장 파일을 한 번에 모두 읽지 않고 제너레이터로 처리
3. **데코레이터 분리**: 공통 기능(예외 처리, 실행 로그, 시간 측정 등)을 데코레이터로 분리
4. **타입 힌트 적용**: 함수와 데이터 구조의 계약을 명확히
5. **모듈 분리**: 유지보수 가능한 구조 설계

---

## 2. 최종 결과물

다음 10가지 기능이 정상 동작하는 애플리케이션 1개를 완성해야 합니다.

### 2.1 거래 추가(add)

**입력/요청**: 대화형 입력(날짜, 타입, 카테고리, 금액, 메모/태그)

**출력/화면**: 저장 성공 메시지 + 생성된 거래 id

### 2.2 거래 목록(list)

**입력/요청**: `-limit` 등 옵션

**출력/화면**: 최신순 거래 리스트(스트리밍 처리)

### 2.3 거래 검색(search)

**입력/요청**: `-from`/`--to`, `-category`, `-type`, `-q`, `-tag`

**출력/화면**: 조건에 맞는 거래 리스트(최신순)

### 2.4 월별 요약(summary)

**입력/요청**: `-month YYYY-MM`, `-top N`

**출력/화면**: 총수입/총지출/잔액 + 카테고리별 지출 TOP N

### 2.5 예산 설정/조회(budget)

**입력/요청**: `budget set --month YYYY-MM --amount 금액`

**출력/화면**: 저장 성공 메시지 + summary에서 예산 사용률/초과 경고

### 2.6 카테고리 관리(category)

**입력/요청**: `category add/list/remove`

**출력/화면**: 카테고리 목록/추가/삭제 결과(사용 중 카테고리 처리 포함)

### 2.7 거래 수정(update)

**입력/요청**: `-id` 기반(옵션 방식 또는 대화형 중 1개로 고정)

**출력/화면**: 수정 성공/실패 메시지(없는 id 처리 포함)

### 2.8 거래 삭제(delete)

**입력/요청**: `delete --id <id>`

**출력/화면**: 삭제 성공/실패 메시지(없는 id 처리 포함)

### 2.9 가져오기/내보내기(import/export)

**입력/요청**: `import --from <csv>`, `export --out <csv> --month ...` 또는 `-from`/`--to`

**출력/화면**: 처리 건수 출력 + CSV 파일 생성/반영 확인

### 2.10 추가 조건(최종 결과물의 필수 구성)

- **데이터는 SQLite + CSV 듀얼 저장**되어야 한다.
  - SQLite: `budget.db` (주 저장소)
  - CSV: `transactions.csv`, `categories.csv`, `budgets.csv` (백업/호환성)
  - 3개 이상 테이블/파일로 분리: transactions, categories, budgets
- **README.md에 포함해야 할 사항**:
  - 실행 방법
  - 저장 파일 위치/형식 (SQLite + CSV)
  - 주요 명령 예시
  - import/export CSV 스키마

---

## 3. 과제 목표

이 과제를 마친 후, 학습자는 아래를 스스로 설명할 수 있어야 합니다:

### 핵심 학습 목표

1. **파일 기반 저장(SQLite + CSV)**: 
   - 데이터를 영구 저장하고, CRUD/검색/요약/입출력을 구현할 수 있다.
   - SQLite와 CSV를 듀얼 저장으로 운영하는 이유를 설명할 수 있다.

2. **하이브리드 애플리케이션 아키텍처**: 
   - CLI, GUI, 하이브리드 모드를 하나의 Service 계층으로 통합하는 방법을 설명할 수 있다.
   - 멀티스레딩과 Queue를 사용한 GUI + CLI 양방향 동기화를 구현할 수 있다.

3. **프로그램 구조화**: 
   - 클래스/모듈로 구조화하고, 각 계층(모델/저장소/서비스/CLI/GUI)의 책임을 설명할 수 있다.
   - 하나의 비즈니스 로직(Service)을 여러 인터페이스(CLI/GUI)에서 재사용하는 방법을 설명할 수 있다.

4. **제너레이터 활용**: 
   - yield 기반 제너레이터로 대용량 파일도 스트리밍 처리하는 이유와 동작 방식을 설명할 수 있다.

5. **데코레이터 분리**: 
   - 데코레이터로 공통 관심사(로그/예외/시간 측정)를 분리한 구조와 이유를 설명할 수 있다.
   - CLI와 GUI 모두에 데코레이터를 적용하는 방법을 설명할 수 있다.

6. **타입 힌트의 이점**: 
   - 타입 힌트를 통해 입출력 계약을 명확히 했을 때 얻는 이점을 실제 코드 예로 설명할 수 있다.

7. **GUI 프로그래밍 (tkinter)**: 
   - tkinter를 사용해 메뉴/버튼/텍스트 위젯을 구현할 수 있다.
   - 멀티스레드 환경에서 GUI 스레드 세이프를 유지하면서 개발할 수 있다.

8. **멀티스레딩과 동시성**: 
   - threading과 Queue를 사용해 CLI와 GUI 간의 비동기 통신을 구현할 수 있다.
   - 멀티스레드 환경에서 발생할 수 있는 문제(Race Condition)를 이해하고 대처할 수 있다.

---

## 4. 기능 요구사항

### 4.1 실행 및 입력 방식

#### 실행 모드별 명령어

**CLI 모드 (기본)**
```bash
python -m budget_app <command> [options]
python -m budget_app add
python -m budget_app list --limit 10
python -m budget_app search -category food
```

**GUI 모드**
```bash
python -m budget_app --gui
```
- tkinter 메뉴 창 열림
- 버튼과 입력 필드로 모든 명령어 실행

**하이브리드 모드**
```bash
python -m budget_app --hybrid
```
- GUI 창 + CLI 패널 동시 실행
- 양방향 동기화

#### 규칙

- 모든 명령은 `-help` 옵션으로 사용 방법이 출력되어야 합니다.
- **CLI 입력 기본 방식**: "대화형" + "옵션 방식"
  - 예: `add` 실행 시 날짜/타입/카테고리/금액 등을 `input()`으로 순차 입력 (대화형)
  - 또는 옵션으로 직접 전달 가능
- **GUI 입력 방식**: 메뉴 버튼 + 입력 필드
  - 모든 필드는 GUI 폼으로 제공
  - 검증은 GUI에서 수행
- **옵션 표기**: 리눅스 표준인 `-`로 통일해야 합니다.
  - 예: `-help`, `-limit`, `-from`, `-to`, `-month`, `--gui`, `--hybrid`

---

### 4.2 데이터 모델

**거래 내역(Transaction)**: 최소 아래 필드를 포함해야 합니다.

| 필드 | 설명 |
|------|------|
| `id` | 유일한 식별자 |
| `type` | `income` 또는 `expense` |
| `date` | YYYY-MM-DD 형식 |
| `amount` | 양수 |
| `category` | 등록된 카테고리 |
| `memo` | 선택(메모) |
| `tags` | 선택(태그) |

#### 구조화 요구사항

- 데이터 모델은 `dataclass` 또는 그에 준하는 구조로 정의해야 합니다.
- **최소 2개 이상의 클래스**를 사용해야 합니다.
  - 예시: `Transaction`, `TransactionRepository`, `BudgetStore`, `CategoryStore`, `BudgetService` 등

---

### 4.3 입력 검증

다음 항목은 재입력 요구 또는 오류 메시지 출력으로 처리합니다:

- 날짜 형식 오류
- 음수/0 금액
- 허용되지 않은 `type`
- 존재하지 않는 `category`

---

### 4.4 저장 정책

#### 저장 포맷(고정)

- **SQLite + CSV 듀얼 저장** (필수)
  - SQLite: 주 저장소 (빠른 쿼리, 인덱싱, 트랜잭션)
  - CSV: 백업/호환성용 (import/export, 외부 도구 호환)

#### 파일 분리(필수)

저장 파일은 **3개 이상**으로 분리해 영구 저장합니다:

**SQLite:**
```
budget.db
├── transactions 테이블
├── categories 테이블
└── budgets 테이블
```

**CSV 백업:**
```
transactions.csv
categories.csv
budgets.csv
```

#### 저장 폴더

- **기본**: `./data`를 권장
- **옵션**: `-data-dir`으로 변경 가능해야 합니다.

---

### 4.5 초기 실행(저장 파일이 없을 때)

- 파일이 없으면 자동 생성하거나, "초기화 안내 메시지"를 출력해야 합니다.
- 카테고리 파일이 비어있으면 아래 중 하나를 택해 동작을 명확히 하세요:
  - **(안 A)** 기본 카테고리 자동 생성(예: food, transport, rent, etc)
  - **(안 B)** `category add`를 먼저 하도록 안내하고 `add`를 막음

---

### 4.6 add(거래 추가)

- `add` 실행 후 대화형으로 필드를 입력받아 거래를 저장해야 합니다.
- **category**: 등록된 목록에 존재해야 합니다(없으면 안내 후 재입력/등록 유도).
- **저장 완료** 시 생성된 `id`를 사용자에게 출력해야 합니다.

---

### 4.7 list(목록 조회)

- **정렬**: 최신순으로 거래를 출력해야 합니다.
- **옵션**: `-limit N` 옵션을 지원해야 합니다(기본값 제공).
- **스트리밍 처리**: 파일 전체를 한 번에 로드하지 않고, 제너레이터 기반 스트리밍 처리로 구현해야 합니다.

---

### 4.8 update/delete(수정/삭제)

#### delete

- `delete --id <id>`로 특정 거래를 삭제할 수 있어야 합니다.
- 존재하지 않는 `id`는 "없는 데이터"로 처리하고 사용자 메시지를 출력해야 합니다.

#### update

아래 중 하나의 방식으로 문서에 명확히 고정해 구현해야 합니다:

- **(안 A)** 옵션 기반: `update --id <id> [--date ...] [--type ...] [--category ...] [--amount ...] [--memo ...] [--tags ...]`
- **(안 B)** 대화형 기반: 수정할 필드만 선택/재입력 받는 흐름

#### 저장 안전성

파일 기반 저장에서 `update`/`delete`는 "전체 재작성/임시 파일/원자적 교체(권장)" 등 안정성을 고려해야 합니다.

---

### 4.9 search(검색)

**조건 기반 검색**을 지원해야 합니다:

- **기간**: `-from`, `-to`
- **카테고리**: `-category`
- **타입**: `-type`
- **메모 키워드**: `-q`
- **태그**: `-tag`

#### 출력 및 처리

- 검색 결과는 **최신순**으로 출력해야 합니다.
- **스트리밍 처리**(제너레이터 기반)를 유지해야 합니다.

---

### 4.10 summary(월별 요약)

- `summary --month YYYY-MM` 입력을 받아 해당 월의 요약을 출력해야 합니다.

#### 출력 항목

- 총 수입
- 총 지출
- 잔액(총수입-총지출)
- 카테고리별 지출 합계 TOP N(`-top` 옵션 지원)

#### 예외 처리

- 데이터가 없는 달은 "데이터 없음"을 명확히 출력해야 합니다.

---

### 4.11 budget(예산)

- `budget set --month YYYY-MM --amount <금액>`으로 월 예산을 저장해야 합니다.

#### summary 연계

`summary` 실행 시 예산이 설정되어 있으면:

- 예산 대비 사용률(%)
- 초과 여부(초과 시 경고 문구)를 함께 출력해야 합니다.

#### 영구 저장

- 예산 데이터도 반드시 영구 저장되어야 합니다.

---

### 4.12 category(카테고리 관리)

- `category add`/`list`/`remove`를 제공해야 합니다.

#### 삭제 시 주의사항

카테고리 삭제 시, 해당 카테고리를 사용하는 내역이 존재하면:

- 삭제를 막거나
- 대체 카테고리를 요구해야 합니다.

---

### 4.13 import/export(가져오기/내보내기)

#### import

```bash
import --from <csv>
```

거래를 일괄 등록합니다.

#### export

```bash
export --out <csv> [--month YYYY-MM] [--from YYYY-MM-DD --to YYYY-MM-DD]
```

조건에 맞는 거래를 CSV로 저장합니다.

**필수 조건**: `--month YYYY-MM` 또는 `--from YYYY-MM-DD --to YYYY-MM-DD` 중 하나 이상을 입력받아야 합니다.

#### CSV 스키마(필수 고정)

| column | required | 설명 |
|--------|----------|------|
| `date` | Y | YYYY-MM-DD |
| `type` | Y | income / expense |
| `category` | Y | 등록된 카테고리 |
| `amount` | Y | 양수 정수 |
| `memo` | N | 문자열 |
| `tags` | N | 쉼표(,) 구분 문자열 |

#### 공통 사항

- **인코딩**: UTF-8
- **헤더**: 포함

---

### 4.14 데코레이터(Decorator)

공통 관심사(예: 예외 처리/로그/시간 측정) 데코레이터를 **1개 이상** 구현하고 실제 적용합니다.

---

### 4.15 예외 처리 및 종료 코드

- **오류 출력**: 스택트레이스 대신 원인 + 해결 힌트로 출력합니다.
- **정상 종료**: 종료 코드 `0`
- **오류 종료**: 종료 코드 `0`이 아닌 값

---

### 4.16 모듈화(구조화)

- 한 파일에 몰아넣지 않고 **최소 3개 이상 모듈로 분리**합니다.
- **(권장)** CLI / 서비스 / 저장소(파일 I/O) / 모델(데이터 구조)로 책임을 나눕니다.

---

## 5. 보너스 과제 (선택)

### 5.1 백업 기능

`backup` 실행 시 타임스탬프가 포함된 백업 파일을 생성합니다.

**배움 포인트**: 파일 처리 + 운영 안전장치(복구 가능성)

### 5.2 반복 내역 기능

월급/월세처럼 반복되는 내역을 등록하고, 특정 월에 자동 생성합니다.

**배움 포인트**: 규칙 기반 데이터 생성 + 예외 처리

### 5.3 출력 포맷 테이블 정렬

외부 라이브러리 없이 문자열 정렬로 가독성을 개선합니다.

**배움 포인트**: 콘솔 UX + 포맷터 분리

### 5.4 저장 원자성 강화

`update`/`delete` 시 임시 파일에 쓰고 `rename`으로 교체하는 방식을 적용합니다.

**배움 포인트**: 파일 기반 트랜잭션/원자성 사고

---

## 6. 개발 환경

- **Python**: 3.10 이상

---

## 7. 제약 사항

### 7.1 라이브러리

- **표준 라이브러리만 사용 가능**
- **별도 pip install이 필요한 외부 라이브러리 사용 금지**

#### 사용 가능한 표준 라이브러리 (GUI/CLI)

| 용도 | 모듈 | 비고 |
|------|------|------|
| GUI | `tkinter` | Python 기본 포함 |
| 멀티스레딩 | `threading` | GUI + CLI 동시 실행 |
| 프로세스 간 통신 | `queue.Queue` | GUI ↔ CLI 데이터 전달 |
| 데이터 저장 | `sqlite3`, `csv` | 표준 |
| 날짜/시간 | `datetime` | 표준 |
| CLI 입력 | `input()`, `sys.argv` | 표준 |
| 타입 | `typing`, `dataclasses` | 표준 |
| 함수형 | `functools`, `itertools` | 표준 |

### 7.2 저장 방식(고정)

- **SQLite + CSV 듀얼 저장** (필수)
  - SQLite는 주 저장소
  - CSV는 백업/호환성용 (import/export 지원)
- 저장 파일은 **3개 이상**(transactions/categories/budgets)으로 분리
- 모든 쓰기 작업에서 SQLite와 CSV에 동시 저장

### 7.3 CLI 규칙

- 옵션 표기는 `-`로 통일

### 7.4 오류 처리

- 스택트레이스 출력 금지(원인 + 해결 힌트 출력)
- 오류 종료 시 exit code는 0이 아니어야 함

---

## 8. 결과 예시

아래는 정답이 아니라 참고 예시입니다. 실제 문구와 디자인은 달라도 됩니다.

### 8.1 add(거래 추가) 화면

```bash
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000012
```

### 8.2 list(거래 목록) 화면

```bash
$ python -m budget_app list --limit 3
TX-000012 | 2024-01-15 | expense | food | 15000 | 점심
TX-000011 | 2024-01-14 | income  | salary | 3000000 |
TX-000010 | 2024-01-12 | expense | transport | 20000 |
```

### 8.3 category(카테고리 관리) 화면

```bash
$ python -m budget_app category add
카테고리명: food
[저장 완료] category=food

$ python -m budget_app category list
- food
- transport
```

### 8.4 budget + summary(예산 + 월별 요약) 화면

```bash
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500000원

$ python -m budget_app summary --month 2024-01 --top 3
총 수입: 3000000원
총 지출: 215000원
잔액: 2785000원
예산: 500000원 (사용률 43.0%)

지출 TOP 3
1) rent 150000원
2) food 45000원
3) transport 20000원
```

### 8.5 export / import(CSV 내보내기/가져오기) 화면

```bash
$ python -m budget_app export --out export.csv --month 2024-01
[완료] export.csv (12 records)

$ python -m budget_app import --from import.csv
[완료] imported=5, skipped=0
```

### 8.6 오류 출력(예시) 화면

```bash
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

---

## 9. 설계 규칙 (Design Rules)

### ⭐ 하이브리드 애플리케이션 아키텍처

**이 프로젝트는 CLI, GUI, 하이브리드 3가지 모드를 모두 지원합니다.**

#### 모듈 구조

```
budget_app/
├── __main__.py              # 모드 선택 진입점
├── modes.py                 # 실행 모드 처리
├── cli/
│   ├── __init__.py
│   ├── parser.py           # 옵션 파싱
│   └── cli_handler.py      # CLI 명령어 처리
├── gui/
│   ├── __init__.py
│   ├── gui_app.py          # tkinter 메인 윈도우
│   ├── widgets.py          # 커스텀 위젯
│   └── handlers.py         # GUI 이벤트 핸들러
├── service.py              # 공유 비즈니스 로직 (CLI + GUI)
├── repository/             # 저장소 (SQLite + CSV)
│   ├── __init__.py
│   ├── abstract.py
│   ├── sqlite_repo.py
│   └── csv_repo.py
├── models.py               # 데이터 모델
└── decorators.py           # 데코레이터
```

#### 모드별 흐름

**CLI 모드**
```
CLI 입력 (stdin)
  ↓
CLI Parser (argparse 대체)
  ↓
Service 로직 호출
  ↓
Repository 접근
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
Repository 접근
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

**하이브리드 모드 동기화:**
1. GUI에서 버튼 클릭 → 명령 생성 → Queue 전달
2. CLI 패널이 명령 수신 → Service 호출 → 결과를 GUI에 표시
3. CLI에서 명령 입력 (별도 스레드) → Service 호출 → GUI에 반영
4. 양방향 Queue로 비동기 통신

#### 실행 모드 선택

```bash
# CLI 모드 (기본)
python -m budget_app add
python -m budget_app list --limit 10

# GUI 모드만
python -m budget_app --gui

# 하이브리드 (GUI + CLI 동시)
python -m budget_app --hybrid

# CLI 플래그 없으면 GUI 모드 선택 가능
python -m budget_app
  → "실행 모드를 선택하세요: [1] CLI [2] GUI [3] 하이브리드"
```

#### 멀티스레딩 고려사항

- GUI는 메인 스레드에서 실행 (tkinter 요구사항)
- CLI는 별도 데몬 스레드에서 실행 (하이브리드 모드)
- `queue.Queue`로 스레드 간 안전한 통신
- Service 계층은 스레드 세이프해야 함 (Lock 사용 권장)

---

### ⭐ 저장소 선택 (필수)

**이 프로젝트는 SQLite와 CSV를 기본 저장소로 사용합니다.**

- **SQLite**: 주 저장소 (성능, 쿼리, 인덱싱, 트랜잭션)
- **CSV**: 백업 및 호환성용 (import/export, 외부 도구)
- **패턴**: 모든 쓰기 작업에서 SQLite + CSV 동시 저장 (Dual Write)

---

### 9.1 멀티 저장소 패턴 (Multi-Repository Pattern)

**SQLite와 CSV는 각각 독립적인 모듈로 분리하여 구현합니다.**

#### 저장소 모듈 구조

```
budget_app/
├── repository/
│   ├── __init__.py              # 저장소 팩토리
│   ├── abstract_repository.py   # 추상 베이스 클래스 (인터페이스)
│   ├── sqlite_repository.py     # SQLite 구현
│   └── csv_repository.py        # CSV 구현
└── models.py
```

#### 저장소 모듈 역할

**1. `abstract_repository.py` (추상 베이스)**
- 모든 저장소가 구현해야 하는 인터페이스 정의
- 메서드 명세: `add_transaction()`, `get_transaction()`, `search_transactions()` 등
- 타입 힌트 완벽하게 정의

**2. `sqlite_repository.py` (SQLite 구현)**
- SQLite 기반 저장소 구현
- 주요 저장소 역할 (빠른 쿼리, 인덱싱, 트랜잭션)
- 모든 CRUD 작업 지원
- 제너레이터 기반 스트리밍 처리

**3. `csv_repository.py` (CSV 구현)**
- CSV 파일 기반 저장소 구현
- import/export 기능에 최적화
- 행 단위 스트리밍 처리 (제너레이터)
- 메모리 효율적인 대용량 파일 처리

#### 사용 패턴

```python
from budget_app.repository import RepositoryFactory

# SQLite 사용
repo = RepositoryFactory.create('sqlite', data_dir='./data')

# CSV 사용
repo = RepositoryFactory.create('csv', data_dir='./data')

# 환경변수 또는 설정으로 선택 가능
# python -m budget_app --storage sqlite
# python -m budget_app --storage csv
```

---

### 9.2 데이터 동기화 전략 (Dual Write Pattern)

**이중 저장(Dual Write) 패턴으로 SQLite와 CSV에 동시 저장합니다.**

모든 쓰기 작업에서:
1. SQLite에 먼저 저장 (주 저장소)
2. CSV에도 동시에 저장 (백업/호환성)
3. 한쪽 실패 시: 로그 기록 후 경고

#### add_transaction() 실행 흐름

```
add_transaction() 실행
├─ SQLite에 INSERT
├─ CSV에 append (또는 append+rewrite)
├─ 모두 성공 → 반환 성공
└─ 하나 실패 → 경고 메시지 출력
```

#### CSV 쓰기 전략

- **append**: 새 거래 추가
- **full rewrite**: update/delete 후 (안정성 중심)
- 각 모듈이 독립적으로 처리

---

### 9.3 모듈별 책임 분담

| 저장소 | 주요 역할 |
|--------|---------|
| **SQLite** | 고속 쿼리 (인덱스), 복잡한 검색 조건, 트랜잭션 처리, 월별/카테고리 집계 |
| **CSV** | import/export, 외부 도구 호환성 (Excel, 텍스트), 메모리 효율적 처리 |

---

### 9.4 타입 힌트 명세

#### abstract_repository.py 메서드 시그니처

```python
from abc import ABC, abstractmethod
from typing import Generator, Optional, List
from .models import Transaction, Category, Budget

class AbstractRepository(ABC):
    
    @abstractmethod
    def add_transaction(self, transaction: Transaction) -> None:
        """거래 추가"""
        pass

    @abstractmethod
    def stream_transactions(self, limit: Optional[int] = None)
        -> Generator[Transaction, None, None]:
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
        """거래 검색"""
        pass

    @abstractmethod
    def update_transaction(self, transaction: Transaction) -> bool:
        """거래 수정 (성공 여부 반환)"""
        pass

    @abstractmethod
    def delete_transaction(self, tx_id: str) -> bool:
        """거래 삭제 (성공 여부 반환)"""
        pass

    # ... 기타 메서드
```

---

### 9.5 실행 방식

#### 저장소 선택 실행

```bash
# SQLite 사용 (기본값)
python -m budget_app add

# CSV 사용
python -m budget_app --storage csv add

# 환경변수로 지정
export BUDGET_STORAGE=sqlite
python -m budget_app add
```

#### 직접 테스트 (각 저장소 모듈)

```bash
# SQLite 저장소 단독 테스트
python budget_app/repository/sqlite_repository.py

# CSV 저장소 단독 테스트
python budget_app/repository/csv_repository.py
```

---

### 9.6 데코레이터 적용 범위

#### 적용 대상

| 메서드 | 데코레이터 |
|--------|----------|
| 모든 `add_*()` | `@handle_exceptions`, `@measure_time` |
| 모든 `search_*()` | `@measure_time` (성능 모니터링) |
| CLI 명령어 진입점 | `@handle_exceptions`, `@log_execution` |

#### 데코레이터 조합 예

```python
@handle_exceptions
@measure_time
def add_transaction(self, transaction: Transaction) -> None:
    # 구현...
    pass
```

---

### 9.7 제너레이터 스트리밍 가이드

#### 목적

- 대용량 파일도 메모리에 한 번에 로드하지 않음
- 각 거래를 하나씩 처리

#### 구현 패턴

```python
def stream_transactions(self, limit: Optional[int] = None)
    -> Generator[Transaction, None, None]:
    """최신순 거래 스트리밍"""
    for row in read_rows(limit):
        yield Transaction.from_dict(row)

# 사용 예
for tx in repo.stream_transactions(limit=10):
    print(tx.id, tx.date, tx.amount)
```

---

### 9.8 파일 저장소 위치

```
C:\cdsy\2_2_1\data\
├── budget.db           # SQLite (약 10MB~)
├── transactions.csv    # CSV 거래 내역 (백업)
├── categories.csv      # CSV 카테고리
└── budgets.csv         # CSV 예산
```

---

### 9.9 오류 처리 정책

#### 저장소별 오류 처리

| 저장소 | 처리 방식 |
|--------|---------|
| **SQLite** | 연결 오류 → 메시지 출력 후 종료코드 1 |
| **CSV** | 파일 없음 → 자동 생성, 쓰기 실패 → 경고 메시지 출력 |

#### 사용자 메시지 포맷

```
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

**스택트레이스는 절대 출력하지 않습니다.**

---

### 9.10 테스트 가능 설계

#### 각 모듈 단독 실행

```bash
python -m budget_app.repository.sqlite_repository test
python -m budget_app.repository.csv_repository test
```

#### 통합 테스트

모든 저장소가 동일한 메서드 시그니처를 구현하므로:

```python
def test_all_repositories():
    for storage_type in ['sqlite', 'csv']:
        repo = RepositoryFactory.create(storage_type)
        # 동일한 테스트 코드 실행
```

---

### 9.11 초기화 로직

- 데이터 폴더가 없으면 자동 생성
- 저장소별 초기 테이블/파일 생성 (헤더 포함)
- 기본 카테고리 자동 생성 (또는 안내)

---

### 9.12 CSV import 시 규칙

- 헤더 필수 (date, type, category, amount, memo, tags)
- 중복 id 처리 (무시 또는 업데이트)
- UTF-8 인코딩 강제

---

### 9.13 CSV export 시 규칙

- 필터 조건 반영 (월, 기간, 카테고리)
- UTF-8 BOM 없음 (Excel 호환성)
- 타임스탬프 포함 옵션

---

### 9.14 설계 요약표

| 항목 | 사항 |
|------|------|
| 주 저장소 | SQLite (성능 & 쿼리) |
| 보조 저장소 | CSV (호환성 & 백업) |
| 쓰기 전략 | 이중 저장 (듀얼 라이트) |
| 모듈 분리 | 3개 (추상/SQLite/CSV) |
| 타입 힌트 | 100% 적용 |
| 제너레이터 | 모든 조회/검색 메서드 |
| 데코레이터 | 예외/로그/시간 측정 |
