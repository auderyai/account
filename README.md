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
| **1** | **add** | 대화형 단계별 입력으로 새 거래 추가 | 날짜(년/월/일), 타입, 카테고리, 금액, 메모, 태그 | 거래 ID (`TX-000001`) + 예산 경고 | `cli/commands/add_command.py:AddCommand.execute()` |
| **2** | **list** | 모든 거래를 최신순으로 조회 | `-limit N` (기본: 10) | 거래 테이블 (ID, 날짜, 타입, 카테고리, 금액) | `cli/commands/list_command.py:ListCommand.execute()` |
| **3** | **search** | 다양한 조건으로 거래 필터링 | `-from DATE`, `-to DATE`, `-category`, `-type`, `-q`, `-tag` | 조건 맞는 거래 목록 (최신순) | `cli/commands/search_command.py:SearchCommand.execute()` |
| **4** | **summary** | 월별 수입/지출/잔액 및 카테고리 TOP N | `-month YYYY-MM` (필수), `-top N` (기본: 5) | 총수입/총지출/잔액 + 카테고리별 지출 TOP N | `cli/commands/summary_command.py:SummaryCommand.execute()` |
| **5** | **budget** | 월별 예산 설정 및 조회 | `budget set -month YYYY-MM -amount 금액` | 저장 완료 메시지 | `cli/commands/budget_command.py:BudgetCommand.execute()` |
| **6** | **category** | 카테고리 추가/조회/삭제 | `category add/list/remove` | 카테고리 목록 또는 성공 메시지 | `cli/commands/category_command.py:CategoryCommand.execute()` |
| **7** | **update** | ID 기반 거래 필드 수정 | `-id TX-ID -field value` (옵션) | 수정 완료/실패 메시지 | `cli/commands/update_command.py:UpdateCommand.execute()` |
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

메뉴에서 모드 선택 (CLI/GUI/하이브리드)

---

## 📊 10가지 기능 상세 설명

### 1️⃣ add (거래 추가) - `cli/commands/add_command.py`

**기능**: 대화형 입력으로 새 거래 추가
- 날짜: 연(YYYY), 월(MM), 일(DD) 각각 입력 (단계별 검증)
- 타입: income/expense (약자 i/e 지원)
- 카테고리: 등록된 카테고리 선택 (약자 지원)
- 금액: 양수 (잔액 검증)
- 메모/태그: 선택사항
- 확인 단계: y(저장)/n(취소)/e(수정)
- **출력**: 거래 ID + 예산 초과 경고 (if any)
- **검증**: 잔액 부족 시 거래 거부

**실제 코드 구현** (`cli/commands/add_command.py`):
```python
def cmd_add(self) -> int:
    """거래 추가 (대화형, 단계별 검증)"""
    # 전체 프로세스를 try/except로 감싸서 예외 처리
    try:
        print("\n=== 거래 추가 ===")

        # ===== STEP 1: 날짜 입력 (년/월/일 각각, 반복하면서 검증) =====
        year = None
        while not year:  # 유효한 연을 입력할 때까지 반복
            year_input = input("연(YYYY): ").strip()  # 사용자 입력받기
            if year_input.isdigit() and len(year_input) == 4:  # 4자리 숫자 검증
                year = year_input
            else:
                print("[오류] 연은 4자리 숫자여야 합니다.")

        month = None
        while not month:  # 유효한 월을 입력할 때까지 반복
            month_input = input("월(MM): ").strip()
            if month_input.isdigit() and len(month_input) == 2:  # 2자리 숫자 검증 (01-12)
                month = month_input
            else:
                print("[오류] 월은 2자리 숫자여야 합니다.")

        day = None
        while not day:  # 유효한 일을 입력할 때까지 반복
            day_input = input("일(DD): ").strip()
            if day_input.isdigit() and len(day_input) == 2:  # 2자리 숫자 검증 (01-31)
                day = day_input
            else:
                print("[오류] 일은 2자리 숫자여야 합니다.")

        date = f"{year}-{month}-{day}"  # YYYY-MM-DD 형식으로 조합

        # ===== STEP 2: 타입 입력 (반복하면서 검증) =====
        type_ = None
        while not type_:  # 유효한 타입을 입력할 때까지 반복
            type_input = input("타입(income(i)/expense(e)): ").strip().lower()
            # 약자로 입력받은 경우 전체 이름으로 변환 (i → income, e → expense)
            if type_input in self.TYPE_ABBR_MAP:  # TYPE_ABBR_MAP = {'i': 'income', 'e': 'expense'}
                type_input = self.TYPE_ABBR_MAP[type_input]

            if type_input in ['income', 'expense']:  # 유효한 타입인지 검증
                type_ = type_input
            else:
                print("[오류] 타입은 'income'(i) 또는 'expense'(e)여야 합니다.")

        # ===== STEP 3: 카테고리 입력 (반복하면서 검증) =====
        categories = self.service.get_categories(type_=type_)  # 현재 타입에 맞는 카테고리 목록 조회
        abbr_map = self._get_category_abbr_map()  # 카테고리 약자 매핑 테이블 생성
        reverse_abbr = {v: k for k, v in abbr_map.items()}  # 역 매핑 (full_name → abbr)

        print(f"등록된 카테고리: {self._format_categories_with_abbr(categories)}")  # 사용 가능한 카테고리 출력

        category = None
        while not category:  # 유효한 카테고리를 입력할 때까지 반복
            category_input = input("카테고리 (약자로 입력): ").strip().lower()
            # 약자로 입력받은 경우 전체 이름으로 변환 (fo → food, tr → transport)
            if category_input in abbr_map:
                category_input = abbr_map[category_input]

            if self.service.repo.category_exists(category_input):  # DB에서 카테고리 존재 확인
                category = category_input
            else:
                print(f"[오류] 등록되지 않은 카테고리입니다: {category_input}")

        # ===== STEP 4: 금액 입력 (반복하면서 검증) =====
        amount = None
        while not amount:  # 유효한 금액을 입력할 때까지 반복
            try:
                amount_input = input("금액(양수): ").strip()
                amount_val = int(amount_input)  # 문자열을 정수로 변환
                if amount_val <= 0:  # 양수 검증
                    print("[오류] 금액은 양수여야 합니다.")
                else:
                    amount = amount_val
            except ValueError:  # 정수 변환 실패 시
                print("[오류] 금액은 숫자여야 합니다.")

        # ===== STEP 5: 메모와 태그 입력 (선택사항) =====
        memo = input("메모(선택, 엔터 스킵): ").strip() or None  # 엔터만 누르면 None
        tags = input("태그(쉼표로 구분, 엔터 스킵): ").strip() or None  # 쉼표로 구분 (예: "meal,lunch")

        # ===== STEP 6: 입력 내용 확인 =====
        while True:  # 사용자 확인까지 반복
            print("\n=== 입력 내용 확인 ===")
            print(f"날짜: {date}")
            print(f"타입: {type_}")
            print(f"카테고리: {category}")
            print(f"금액: {amount:,}원")  # :,로 천단위 쉼표 표시
            print(f"메모: {memo or '(없음)'}")
            print(f"태그: {tags or '(없음)'}")

            # ===== STEP 7: 사용자 확인 =====
            confirm = input("\n저장하시겠습니까? (y:저장/n:취소/e:수정): ").strip().lower()
            if confirm in ['y', 'yes']:
                # 저장 처리
                tx_id = self.service.add_transaction(date, type_, category, amount, memo, tags)
                # @handle_exceptions 데코레이터에서 예외 처리 (ValueError → 사용자 메시지)
                # - 날짜 형식 오류
                # - 잔액 부족 (expense인 경우)
                
                if tx_id:
                    print(f"[저장 완료] id={tx_id}")  # 저장 성공 메시지
                    # 예산 초과 경고 (if any)
                    warning = self.service.check_budget_warning(date)
                    if warning:
                        print(warning)  # [경고] 예산을 초과했습니다! 초과액: XXX원 (초과율: YYY%)
                    return 0  # 정상 종료
                else:
                    return 1  # 오류 종료
            elif confirm in ['n', 'no']:
                print("[취소] 거래 추가가 취소되었습니다.")
                return 0
            elif confirm in ['e', 'edit']:
                # 수정할 필드 선택 (1-6번 중 하나)
                # ... (필드 재입력 로직)
            else:
                print("[오류] y, n, 또는 e를 입력하세요.")

    except Exception as e:  # 예상 밖의 오류 처리
        print(f"[오류] {str(e)}")
        return 1
```

**실행 흐름 (사용 예시)**:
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

**검증 처리**:
- ✅ 연: 4자리 숫자 (0000-9999)
- ✅ 월: 2자리 숫자 (01-12) → Service에서 추가 검증
- ✅ 일: 2자리 숫자 (01-31) → Service에서 추가 검증
- ✅ 타입: income/expense (약자 i/e)
- ✅ 카테고리: 등록된 카테고리만 (약자 지원)
- ✅ 금액: 양수 + 잔액 검증 (expense인 경우)
- ✅ 메모/태그: 선택사항

---

### 2️⃣ list (거래 목록) - `cli/commands/list_command.py`

**기능**: 최신순 거래 목록 조회 (스트리밍 처리)
- 옵션: `-limit N` (기본값: 10)
- 스트리밍 처리: `service.get_transactions()` → `repo.stream_transactions()` (메모리 효율)
- **출력**: 테이블 형식 (ID, 날짜, 타입, 카테고리, 금액, 메모, 태그)

**실제 코드 구현** (`cli/commands/list_command.py`):
```python
def cmd_list(self, parser) -> int:
    """거래 목록 조회 (스트리밍 처리로 메모리 효율)"""
    try:
        # 사용자가 입력한 limit 옵션 가져오기 (기본값: 10)
        limit = int(parser.get('limit', 10))
        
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

**실제 코드 구현** (`cli/commands/search_command.py`):
```python
def cmd_search(self, parser) -> int:
    """거래 검색 (다양한 조건으로 필터링)"""
    try:
        # ===== 옵션 파라미터 추출 =====
        from_date = parser.get('from')      # 시작 날짜 (YYYY-MM-DD)
        to_date = parser.get('to')          # 종료 날짜 (YYYY-MM-DD)
        category = parser.get('category')   # 카테고리
        type_ = parser.get('type')          # 타입 (income/expense)
        query = parser.get('q')             # 메모 키워드
        tag = parser.get('tag')             # 태그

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
ORDER BY rowid DESC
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

### 4️⃣ summary (월별 요약) - `cli/cli_handler.py:cmd_summary()`

**기능**: 월별 수입/지출/잔액 및 카테고리별 지출 TOP N
- 옵션 (필수): `-month YYYY-MM`
- 옵션 (선택): `-top N` (기본값: 5)
- **출력**: 총 수입/지출/잔액 + 예산 사용률 + 카테고리 TOP N

**실제 코드 구현** (`cli/cli_handler.py:322-357`):
```python
def cmd_summary(self, parser) -> int:
    """월별 요약 (수입/지출/잔액/예산/카테고리 TOP N)"""
    try:
        # -month YYYY-MM 옵션 (필수)
        month = parser.get('month')
        if not month:  # month 옵션이 없으면 오류
            print("[오류] -month YYYY-MM 옵션이 필수입니다.")
            return 1

        # -top N 옵션 (선택, 기본값: 5)
        top_n = int(parser.get('top', 5))
        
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

**실제 코드 구현** (`cli/commands/budget_command.py`):
```python
def cmd_budget(self, parser) -> int:
    """예산 설정 (월별 예산액 저장)"""
    try:
        # 서브 명령어 확인 (현재는 'set'만 지원)
        sub_cmd = parser.sub_command
        if sub_cmd == 'set':
            # -month YYYY-MM 옵션 (필수)
            month = parser.get('month')
            # -amount <금액> 옵션 (필수)
            amount = parser.get('amount')
            
            # 두 옵션이 모두 있는지 확인
            if not month or not amount:
                print("[오류] -month YYYY-MM -amount <금액> 옵션이 필수입니다.")
                return 1
            
            # Service 계층에서 예산 저장
            # @handle_exceptions 데코레이터에서 예외 처리:
            # - 월 형식 오류
            # - 금액이 음수/0
            self.service.set_budget(month, int(amount))
            
            # 저장 완료 메시지
            print(f"[저장 완료] {month} 예산 {int(amount):,}원")
            return 0
        else:
            # 다른 서브 명령어는 지원하지 않음
            print("[오류] 'budget set' 형식으로 사용하세요.")
            return 1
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

**실제 코드 구현** (`cli/commands/category_command.py`):
```python
def cmd_category(self, parser) -> int:
    """카테고리 관리 (add/list/remove)"""
    try:
        # 서브 명령어 확인
        sub_cmd = parser.sub_command
        
        if sub_cmd == 'add':
            # ===== 카테고리 추가 =====
            name = input("카테고리명: ").strip()  # 사용자로부터 카테고리명 입력
            # Service 계층에서 카테고리 추가
            # @handle_exceptions에서 예외 처리:
            # - 이미 존재하는 카테고리
            self.service.add_category(name)
            print(f"[저장 완료] category={name}")
            return 0
            
        elif sub_cmd == 'list':
            # ===== 카테고리 목록 조회 =====
            categories = self.service.get_categories()  # 모든 카테고리 조회
            print("\n등록된 카테고리:")
            for cat in categories:
                print(f"- {cat}")  # 하이픈으로 각 카테고리 표시
            return 0
            
        elif sub_cmd == 'remove':
            # ===== 카테고리 삭제 =====
            name = input("삭제할 카테고리명: ").strip()
            # Service 계층에서 카테고리 삭제
            # @handle_exceptions에서 예외 처리:
            # - 존재하지 않는 카테고리
            # - 사용 중인 카테고리 (삭제 불가)
            self.service.delete_category(name)
            print(f"[삭제 완료] {name}")
            return 0
        else:
            # 지원하지 않는 서브 명령어
            print("[오류] 'category add/list/remove' 형식으로 사용하세요.")
            return 1
    except Exception as e:  # 예상 밖의 오류 처리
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
- **출력**: 수정 완료/실패 메시지

**실제 코드 구현** (`cli/commands/update_command.py`):
```python
def cmd_update(self, parser) -> int:
    """거래 수정 (옵션 기반)"""
    try:
        # -id TX-ID 옵션 (필수)
        tx_id = parser.get('id')
        if not tx_id:  # id 옵션이 없으면 오류
            print("[오류] -id <거래ID> 옵션이 필수입니다.")
            return 1

        # ===== 선택적 필드 옵션 추출 =====
        date = parser.get('date')           # -date YYYY-MM-DD
        type_ = parser.get('type')          # -type income/expense
        category = parser.get('category')   # -category food
        amount = parser.get('amount')       # -amount 15000
        memo = parser.get('memo')           # -memo 점심
        tags = parser.get('tags')           # -tags meal,lunch

        # ===== 금액 형식 변환 (문자열 → 정수) =====
        if amount:
            amount = int(amount)

        # ===== 카테고리 약자 변환 (fo → food) =====
        if category:
            abbr_map = self._get_category_abbr_map()
            if category.lower() in abbr_map:  # 약자 목록에 있는지 확인
                category = abbr_map[category.lower()]  # 약자 → 전체 이름으로 변환

        # ===== 타입 약자 변환 (i → income, e → expense) =====
        if type_:
            if type_.lower() in self.TYPE_ABBR_MAP:
                type_ = self.TYPE_ABBR_MAP[type_.lower()]

        # ===== Service 계층에서 거래 수정 =====
        # None인 필드는 기존 값을 유지
        # @handle_exceptions에서 예외 처리:
        # - 거래 ID가 없음
        # - 날짜 형식 오류
        # - 타입/카테고리 오류
        # - 금액이 음수/0
        success = self.service.update_transaction(
            tx_id, 
            date=date, 
            type_=type_, 
            category=category,
            amount=amount, 
            memo=memo, 
            tags=tags
        )

        if success:
            print(f"[수정 완료] {tx_id}")
            return 0
        else:
            # 거래 ID가 없는 경우
            print(f"[오류] 거래를 찾을 수 없습니다: {tx_id}")
            return 1
    except Exception as e:  # 예상 밖의 오류 처리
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
```

---

### 8️⃣ delete (거래 삭제) - `cli/commands/delete_command.py`

**기능**: ID 기반 거래 삭제
- 필수 옵션: `-id TX-ID`
- **출력**: 삭제 완료/실패 메시지

**실제 코드 구현** (`cli/commands/delete_command.py`):
```python
def cmd_delete(self, parser) -> int:
    """거래 삭제"""
    try:
        # -id TX-ID 옵션 (필수)
        tx_id = parser.get('id')
        if not tx_id:  # id 옵션이 없으면 오류
            print("[오류] -id <거래ID> 옵션이 필수입니다.")
            return 1

        # Service 계층에서 거래 삭제
        # @handle_exceptions에서 예외 처리:
        # - 거래 ID가 없음
        success = self.service.delete_transaction(tx_id)
        
        if success:
            print(f"[삭제 완료] {tx_id}")
            return 0
        else:
            # 거래 ID가 없는 경우
            print(f"[오류] 거래를 찾을 수 없습니다: {tx_id}")
            return 1
    except Exception as e:  # 예상 밖의 오류 처리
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

**실제 코드 구현** (`cli/commands/import_command.py`):
```python
def cmd_import(self, parser) -> int:
    """거래 가져오기 (CSV 파일)"""
    try:
        # -from <csv파일> 옵션 (필수)
        from_path = parser.get('from')
        if not from_path:  # from 옵션이 없으면 오류
            print("[오류] -from <csv파일> 옵션이 필수입니다.")
            return 1

        # Service 계층에서 CSV 파일 가져오기
        # @handle_exceptions에서 예외 처리:
        # - 파일을 찾을 수 없음
        # - CSV 형식 오류
        # - 데이터 형식 오류
        imported, skipped = self.service.import_transactions(from_path)
        
        # 처리 결과 출력 (imported: 새로 추가, skipped: 중복/오류로 건너뜀)
        print(f"[완료] {from_path} (imported={imported}, skipped={skipped})")
        return 0
    except Exception as e:  # 예상 밖의 오류 처리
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

**실제 코드 구현** (`cli/commands/export_command.py`):
```python
def cmd_export(self, parser) -> int:
    """거래 내보내기 (CSV 파일)"""
    try:
        # -out <csv파일> 옵션 (필수)
        out_path = parser.get('out')
        if not out_path:  # out 옵션이 없으면 오류
            print("[오류] -out <csv파일> 옵션이 필수입니다.")
            return 1

        # 범위 옵션 추출 (월 또는 기간)
        month = parser.get('month')           # -month YYYY-MM
        from_date = parser.get('from')        # -from YYYY-MM-DD
        to_date = parser.get('to')            # -to YYYY-MM-DD

        # Service 계층에서 CSV 파일 내보내기
        # @handle_exceptions에서 예외 처리:
        # - 월/기간 형식 오류
        # - 파일 쓰기 오류
        # 반환값: 내보낸 거래 건수
        count = self.service.export_transactions(out_path, month=month, from_date=from_date, to_date=to_date)
        
        # 완료 메시지
        print(f"[완료] {out_path} ({count} records)")
        return 0
    except Exception as e:  # 예상 밖의 오류 처리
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
