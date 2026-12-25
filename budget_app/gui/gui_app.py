"""GUI 애플리케이션 (tkinter 기반)"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from queue import Queue
from typing import Optional
from datetime import datetime
from ..service import BudgetService


class BudgetGUIApp:
    """가계부 GUI 애플리케이션"""

    def __init__(self, service: BudgetService, hybrid_mode: bool = False):
        self.service = service
        self.hybrid_mode = hybrid_mode
        self.command_queue: Queue = Queue()
        self.result_queue: Queue = Queue()

        # 타입 약자 매핑
        self.type_abbr_map = {'i': 'income', 'e': 'expense'}

        # 카테고리 약자 매핑
        self.category_abbr_map = {
            'bp': 'bond_profit', 'bo': 'bonus', 'bz': 'business_profit',
            'in': 'interest', 'sa': 'salary', 'st': 'stock_profit',
            'en': 'entertainment', 'fo': 'food', 'he': 'healthcare',
            'ot': 'other', 're': 'rent', 'tr': 'transport', 'ut': 'utilities'
        }

        self.root = tk.Tk()
        self.root.title("가계부 애플리케이션")
        self.root.geometry("800x600")

        self._init_ui()

        if hybrid_mode:
            self.cli_thread = None

    def _format_category_with_abbr(self, category: str) -> str:
        """카테고리를 약자와 함께 표시"""
        reverse_abbr = {v: k for k, v in self.category_abbr_map.items()}
        abbr = reverse_abbr.get(category, category[:2])
        return f"{category} ({abbr})"

    def _extract_category_name(self, category_str: str) -> str:
        """'category (abbr)' 형식에서 카테고리명 추출"""
        if '(' in category_str and ')' in category_str:
            return category_str.split('(')[0].strip()
        return category_str

    def _init_ui(self) -> None:
        """UI 초기화"""
        # 상단: 메뉴 바
        self._create_menu_bar()

        # 중앙: 메인 프레임
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 탭 생성
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 각 탭 생성
        self._create_home_tab()
        self._create_transaction_tab()
        self._create_category_tab()
        self._create_summary_tab()
        self._create_settings_tab()

        # 하단: 로그 출력 패널
        if self.hybrid_mode:
            self._create_log_panel()

    def _create_home_tab(self) -> None:
        """홈 탭 생성 (CLI 스타일 메뉴)"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="홈")

        # 메뉴 항목 정의: (번호, 라벨, 설명, 실행 함수)
        self.home_menu_items = [
            (1, "거래 추가", "새로운 수입/지출을 기록합니다", self.show_add_transaction_dialog),
            (2, "거래 목록", "최근 거래 내역을 조회합니다", self._home_show_transactions),
            (3, "거래 검색", "조건별로 거래를 검색합니다", self.show_search_dialog),
            (4, "월별 요약", "월별 수입/지출/예산 현황을 봅니다", self._home_show_summary),
            (5, "예산 설정", "월별 예산을 설정합니다", self.show_add_budget_dialog),
            (6, "카테고리 관리", "카테고리를 추가/조회/삭제합니다", self._home_show_category),
            (7, "거래 수정", "기존 거래 내역을 수정합니다", self.show_update_dialog),
            (8, "거래 삭제", "거래 내역을 삭제합니다", self.show_delete_dialog),
            (9, "CSV 가져오기", "CSV 파일에서 거래를 가져옵니다", self.import_csv),
            (10, "CSV 내보내기", "거래를 CSV 파일로 내보냅니다", self.export_csv),
            (11, "데이터 백업", "타임스탬프 백업을 생성합니다", self._home_backup),
            (12, "반복 내역 관리", "반복 거래 등록/생성/삭제합니다", self._home_recurring),
        ]

        # 타이틀
        title_frame = ttk.Frame(frame)
        title_frame.pack(fill=tk.X, padx=10, pady=(15, 5))
        ttk.Label(title_frame, text="가계부 - 명령 선택",
                  font=("맑은 고딕", 14, "bold")).pack()

        # 구분선
        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=5)

        # 리스트박스 프레임
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        # 리스트박스
        self.home_listbox = tk.Listbox(
            list_frame,
            font=("Consolas", 12),
            selectmode=tk.SINGLE,
            activestyle="dotbox",
            height=12,
            bg="#1e1e1e",
            fg="#ffffff",
            selectbackground="#264f78",
            selectforeground="#ffffff",
        )
        self.home_listbox.pack(fill=tk.BOTH, expand=True)

        # 메뉴 항목 삽입
        for num, label, desc, _ in self.home_menu_items:
            line = f" {num:2d}. {label:<14s}  {desc}"
            self.home_listbox.insert(tk.END, line)

        # 첫 번째 항목 선택
        self.home_listbox.selection_set(0)

        # 더블클릭으로 실행
        self.home_listbox.bind('<Double-1>', self._home_on_double_click)
        # Enter 키로 실행
        self.home_listbox.bind('<Return>', self._home_on_double_click)

        # 하단 버튼 프레임
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, padx=15, pady=(5, 15))

        select_btn = tk.Button(
            button_frame, text="선택", command=self._home_on_select,
            width=15, bg="#4CAF50", fg="white",
            font=("맑은 고딕", 11, "bold"), cursor="hand2"
        )
        select_btn.pack(side=tk.LEFT, padx=5)

        ttk.Label(button_frame,
                  text="더블클릭 또는 항목 선택 후 [선택] 버튼을 클릭하세요",
                  font=("맑은 고딕", 9)).pack(side=tk.LEFT, padx=10)

    def _home_on_double_click(self, event=None) -> None:
        """홈 메뉴 더블클릭 처리"""
        selection = self.home_listbox.curselection()
        if selection:
            idx = selection[0]
            _, label, _, func = self.home_menu_items[idx]
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"[메뉴] {label}\n")
                self.log_text.see(tk.END)
            func()

    def _home_on_select(self) -> None:
        """홈 메뉴 선택 버튼 클릭 처리"""
        self._home_on_double_click()

    def _home_show_transactions(self) -> None:
        """홈에서 거래 목록 탭으로 이동"""
        self.refresh_transactions()
        self.notebook.select(1)

    def _home_show_summary(self) -> None:
        """홈에서 요약 탭으로 이동"""
        self.notebook.select(3)

    def _home_show_category(self) -> None:
        """홈에서 카테고리 탭으로 이동"""
        self.refresh_categories()
        self.notebook.select(2)

    def _home_backup(self) -> None:
        """홈에서 백업 실행"""
        import shutil
        from datetime import datetime as dt
        try:
            data_dir = self.service.repo.data_dir
            timestamp = dt.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = data_dir / 'backup' / timestamp
            backup_dir.mkdir(parents=True, exist_ok=True)

            files = ['budget.db', 'transactions.csv', 'categories.csv', 'budgets.csv']
            copied = 0
            for fname in files:
                src = data_dir / fname
                if src.exists():
                    shutil.copy2(src, backup_dir / fname)
                    copied += 1

            messagebox.showinfo("백업 완료", f"백업 위치: {backup_dir}\n파일: {copied}개")
        except Exception as e:
            messagebox.showerror("오류", f"백업 실패: {str(e)}")

    def _home_recurring(self) -> None:
        """홈에서 반복 내역 관리 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("반복 내역 관리")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()

        # 목록 표시
        list_frame = ttk.Frame(dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ('id', 'type', 'category', 'amount', 'day', 'memo')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        for col, heading, width in [
            ('id', 'ID', 80), ('type', '타입', 60), ('category', '카테고리', 90),
            ('amount', '금액', 80), ('day', '매월', 40), ('memo', '메모', 100),
        ]:
            tree.heading(col, text=heading)
            tree.column(col, width=width)
        tree.pack(fill=tk.BOTH, expand=True)

        def refresh_list():
            for item in tree.get_children():
                tree.delete(item)
            for rec in self.service.get_recurring_list():
                tree.insert('', tk.END, values=(
                    rec.id, rec.type, rec.category,
                    f"{rec.amount:,}", f"{rec.day}일", rec.memo or ''
                ))

        refresh_list()

        # 버튼 프레임
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        def on_delete():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("경고", "삭제할 항목을 선택하세요.", parent=dialog)
                return
            rec_id = tree.item(sel[0], 'values')[0]
            if self.service.delete_recurring(rec_id):
                messagebox.showinfo("완료", f"삭제 완료: {rec_id}", parent=dialog)
                refresh_list()

        ttk.Button(btn_frame, text="삭제", command=on_delete).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="닫기", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

    def _create_menu_bar(self) -> None:
        """메뉴 바 생성"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 파일 메뉴
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="파일", menu=file_menu)
        file_menu.add_command(label="가져오기", command=self.import_csv)
        file_menu.add_command(label="내보내기", command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="종료", command=self.root.quit)

        # 거래 메뉴
        tx_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="거래", menu=tx_menu)
        tx_menu.add_command(label="추가", command=self.show_add_transaction_dialog)
        tx_menu.add_command(label="검색", command=self.show_search_dialog)

        # 예산 메뉴
        budget_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="예산", menu=budget_menu)
        budget_menu.add_command(label="예산 설정", command=self.show_add_budget_dialog)
        budget_menu.add_command(label="예산 조회", command=self.show_query_budget_dialog)

    def _create_transaction_tab(self) -> None:
        """거래 탭 생성"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="거래")

        # 거래 목록
        list_frame = ttk.LabelFrame(frame, text="거래 목록")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.transaction_text = scrolledtext.ScrolledText(list_frame, height=15, width=80)
        self.transaction_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 버튼 프레임
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(button_frame, text="추가", command=self.show_add_transaction_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="수정", command=self.show_update_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="새로고침", command=self.refresh_transactions).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="삭제", command=self.show_delete_dialog).pack(side=tk.LEFT, padx=2)

        self.refresh_transactions()

    def _create_category_tab(self) -> None:
        """카테고리 탭 생성"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="카테고리")

        # 카테고리 목록
        list_frame = ttk.LabelFrame(frame, text="등록된 카테고리")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.category_text = scrolledtext.ScrolledText(list_frame, height=15, width=40)
        self.category_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 버튼 프레임
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(button_frame, text="추가", command=self.show_add_category_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="새로고침", command=self.refresh_categories).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="삭제", command=self.show_delete_category_dialog).pack(side=tk.LEFT, padx=2)

        self.refresh_categories()

    def _create_summary_tab(self) -> None:
        """월별 요약 탭 생성"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="요약")

        # 월 선택
        input_frame = ttk.Frame(frame)
        input_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(input_frame, text="월 (YYYY-MM):").pack(side=tk.LEFT, padx=2)
        self.summary_month = ttk.Entry(input_frame, width=10)
        self.summary_month.pack(side=tk.LEFT, padx=2)
        self.summary_month.insert(0, "2024-01")

        ttk.Button(input_frame, text="요약 보기", command=self.show_summary).pack(side=tk.LEFT, padx=2)

        # 요약 출력
        summary_frame = ttk.LabelFrame(frame, text="요약 정보")
        summary_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=20, width=80)
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _create_settings_tab(self) -> None:
        """설정 탭 생성"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="설정")

        # 플레이스홀더 메시지
        info_frame = ttk.LabelFrame(frame, text="정보")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        info_text = tk.Text(info_frame, height=10, width=50, bg="#f0f0f0", state="disabled")
        info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 메시지 추가
        info_text.config(state="normal")
        info_text.insert(tk.END, "예산 관리\n\n")
        info_text.insert(tk.END, "메뉴 → 예산 → 예산 설정: 예산 금액 설정\n")
        info_text.insert(tk.END, "메뉴 → 예산 → 예산 조회: 예산 사용율 확인\n")
        info_text.config(state="disabled")

    def _create_log_panel(self) -> None:
        """하단 로그 패널 생성 (하이브리드 모드)"""
        log_frame = ttk.LabelFrame(self.root, text="CLI 모드")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # CLI 입력 부분
        input_frame = ttk.Frame(log_frame)
        input_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(input_frame, text="명령어:").pack(side=tk.LEFT, padx=2)
        self.cli_input = ttk.Entry(input_frame)
        self.cli_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        self.cli_input.bind('<Return>', lambda e: self.execute_cli_command())

        ttk.Button(input_frame, text="실행", command=self.execute_cli_command).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_frame, text="도움말", command=self.show_cli_help).pack(side=tk.LEFT, padx=2)

        # CLI 출력 부분
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=80)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # ===== 대화 상자 =====

    def show_add_transaction_dialog(self) -> None:
        """거래 추가 대화상자"""
        # 간단한 구현: 별도 창
        dialog = tk.Toplevel(self.root)
        dialog.title("거래 추가")
        dialog.geometry("450x350")

        # 날짜 선택 (Entry로 개선)
        ttk.Label(dialog, text="날짜:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)

        date_frame = ttk.Frame(dialog)
        date_frame.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        # 현재 날짜 가져오기
        now = datetime.now()
        current_year = now.year
        current_month = now.month
        current_day = now.day

        # 년 입력
        ttk.Label(date_frame, text="년:").pack(side=tk.LEFT, padx=2)
        year_entry = ttk.Entry(date_frame, width=5)
        year_entry.insert(0, str(current_year))
        year_entry.pack(side=tk.LEFT, padx=2)

        # 월 입력
        ttk.Label(date_frame, text="월:").pack(side=tk.LEFT, padx=2)
        month_entry = ttk.Entry(date_frame, width=3)
        month_entry.insert(0, str(current_month))
        month_entry.pack(side=tk.LEFT, padx=2)

        # 일 입력
        ttk.Label(date_frame, text="일:").pack(side=tk.LEFT, padx=2)
        day_entry = ttk.Entry(date_frame, width=3)
        day_entry.insert(0, str(current_day))
        day_entry.pack(side=tk.LEFT, padx=2)

        # 날짜 필드 자동 이동 처리
        def on_year_keyrelease(event):
            if len(year_entry.get()) == 4 and year_entry.get().isdigit():
                month_entry.focus()

        def on_month_keyrelease(event):
            if len(month_entry.get()) == 2 and month_entry.get().isdigit():
                day_entry.focus()

        def on_day_keyrelease(event):
            if len(day_entry.get()) == 2 and day_entry.get().isdigit():
                type_combo.focus()

        year_entry.bind('<KeyRelease>', on_year_keyrelease)
        year_entry.bind('<Tab>', lambda e: month_entry.focus())
        month_entry.bind('<KeyRelease>', on_month_keyrelease)
        month_entry.bind('<Tab>', lambda e: day_entry.focus())
        day_entry.bind('<KeyRelease>', on_day_keyrelease)
        day_entry.bind('<Tab>', lambda e: type_combo.focus())

        ttk.Label(dialog, text="타입:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        type_var = tk.StringVar(value="expense")
        type_combo = ttk.Combobox(dialog, textvariable=type_var, values=["income", "expense"])
        type_combo.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)

        # 카테고리: 타입에 따라 동적 업데이트
        ttk.Label(dialog, text="카테고리:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(dialog, textvariable=category_var, state="readonly", width=30)
        category_combo.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)

        def update_categories(*args):
            """타입 변경 시 카테고리 업데이트"""
            type_val = type_var.get().strip()
            if type_val in ['income', 'expense']:
                categories = self.service.get_categories(type_=type_val)
            else:
                categories = self.service.get_categories()

            category_combo['values'] = categories
            if categories:
                category_combo.current(0)

        # 초기 카테고리 로드
        update_categories()
        # 타입 변경 시 카테고리 업데이트
        type_var.trace('w', update_categories)

        ttk.Label(dialog, text="금액 (원):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        amount_entry = ttk.Entry(dialog)
        amount_entry.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="메모:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        memo_entry = ttk.Entry(dialog)
        memo_entry.grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)

        def validate_and_confirm():
            """입력값 검증 및 확인"""
            try:
                # 날짜 검증 및 자동 형식화
                year = year_entry.get().strip().zfill(4)
                month = month_entry.get().strip().zfill(2)
                day = day_entry.get().strip().zfill(2)
                date_str = f"{year}-{month}-{day}"

                # 타입 검증 및 약자 변환
                type_input = type_var.get().strip().lower()
                if type_input in self.type_abbr_map:
                    type_input = self.type_abbr_map[type_input]
                if type_input not in ['income', 'expense']:
                    messagebox.showerror("오류", "타입은 'income'(i) 또는 'expense'(e)여야 합니다.")
                    type_combo.focus()
                    return
                type_var.set(type_input)

                # 금액 검증
                try:
                    amount = int(amount_entry.get().strip())
                    if amount <= 0:
                        messagebox.showerror("오류", "금액은 양수여야 합니다.")
                        amount_entry.focus()
                        return
                except ValueError:
                    messagebox.showerror("오류", "금액은 숫자여야 합니다.")
                    amount_entry.focus()
                    return

                # 카테고리 검증
                if not category_var.get():
                    messagebox.showerror("오류", "카테고리를 선택하세요.")
                    category_combo.focus()
                    return

                # 확인 메시지
                category_display = self._extract_category_name(category_var.get())
                confirm_msg = f"""
=== 입력 내용 확인 ===

날짜: {date_str}
타입: {type_var.get()}
카테고리: {category_display}
금액: {amount:,}원
메모: {memo_entry.get() or '(없음)'}

저장하시겠습니까?

[Yes] 저장  |  [No] 취소  |  [Cancel] 수정
"""
                result = messagebox.askyesnocancel("저장 확인", confirm_msg)

                if result is True:
                    # 저장
                    category_name = self._extract_category_name(category_var.get())
                    tx_id = self.service.add_transaction(
                        date_str,
                        type_var.get(),
                        category_name,
                        amount,
                        memo_entry.get() or None,
                    )
                    success_msg = f"거래 추가 완료: {tx_id}"
                    if type_var.get() == 'expense':
                        warning = self.service.check_budget_warning(date_str)
                        if warning:
                            success_msg += f"\n\n{warning}"

                    messagebox.showinfo("성공", success_msg)

                    # 하이브리드 모드: 로그 패널에 출력
                    if self.hybrid_mode and hasattr(self, 'log_text'):
                        self.log_text.insert(tk.END, f"$ add\n")
                        self.log_text.insert(tk.END, f"[저장 완료] id={tx_id}\n")
                        if warning:
                            self.log_text.insert(tk.END, f"{warning}\n")
                        self.log_text.see(tk.END)

                    self.refresh_transactions()
                    dialog.destroy()
                elif result is False:
                    # 취소
                    messagebox.showinfo("취소", "거래 추가가 취소되었습니다.")
                # None이면 아무것도 하지 않음 (수정)
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="저장", command=validate_and_confirm).grid(row=5, column=0, columnspan=2, pady=10)

    def show_search_dialog(self) -> None:
        """검색 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("거래 검색")
        dialog.geometry("600x550")

        # 검색 조건들
        # 시작 날짜
        ttk.Label(dialog, text="시작 날짜:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        from_date_frame = ttk.Frame(dialog)
        from_date_frame.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        now = datetime.now()

        ttk.Label(from_date_frame, text="년:").pack(side=tk.LEFT, padx=2)
        from_year_entry = ttk.Entry(from_date_frame, width=5)
        from_year_entry.insert(0, str(now.year))
        from_year_entry.pack(side=tk.LEFT, padx=2)

        ttk.Label(from_date_frame, text="월:").pack(side=tk.LEFT, padx=2)
        from_month_entry = ttk.Entry(from_date_frame, width=3)
        from_month_entry.insert(0, str(now.month))
        from_month_entry.pack(side=tk.LEFT, padx=2)

        ttk.Label(from_date_frame, text="일:").pack(side=tk.LEFT, padx=2)
        from_day_entry = ttk.Entry(from_date_frame, width=3)
        from_day_entry.insert(0, str(now.day))
        from_day_entry.pack(side=tk.LEFT, padx=2)

        # 종료 날짜
        ttk.Label(dialog, text="종료 날짜:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        to_date_frame = ttk.Frame(dialog)
        to_date_frame.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)

        ttk.Label(to_date_frame, text="년:").pack(side=tk.LEFT, padx=2)
        to_year_entry = ttk.Entry(to_date_frame, width=5)
        to_year_entry.insert(0, str(now.year))
        to_year_entry.pack(side=tk.LEFT, padx=2)

        ttk.Label(to_date_frame, text="월:").pack(side=tk.LEFT, padx=2)
        to_month_entry = ttk.Entry(to_date_frame, width=3)
        to_month_entry.insert(0, str(now.month))
        to_month_entry.pack(side=tk.LEFT, padx=2)

        ttk.Label(to_date_frame, text="일:").pack(side=tk.LEFT, padx=2)
        to_day_entry = ttk.Entry(to_date_frame, width=3)
        to_day_entry.insert(0, str(now.day))
        to_day_entry.pack(side=tk.LEFT, padx=2)

        # 날짜 필드 자동 이동 처리
        def on_from_year_keyrelease(event):
            if len(from_year_entry.get()) == 4 and from_year_entry.get().isdigit():
                from_month_entry.focus()

        def on_from_month_keyrelease(event):
            if len(from_month_entry.get()) == 2 and from_month_entry.get().isdigit():
                from_day_entry.focus()

        def on_from_day_keyrelease(event):
            if len(from_day_entry.get()) == 2 and from_day_entry.get().isdigit():
                to_year_entry.focus()

        def on_to_year_keyrelease(event):
            if len(to_year_entry.get()) == 4 and to_year_entry.get().isdigit():
                to_month_entry.focus()

        def on_to_month_keyrelease(event):
            if len(to_month_entry.get()) == 2 and to_month_entry.get().isdigit():
                to_day_entry.focus()

        def on_to_day_keyrelease(event):
            if len(to_day_entry.get()) == 2 and to_day_entry.get().isdigit():
                type_combo.focus()

        from_year_entry.bind('<KeyRelease>', on_from_year_keyrelease)
        from_year_entry.bind('<Tab>', lambda e: from_month_entry.focus())
        from_month_entry.bind('<KeyRelease>', on_from_month_keyrelease)
        from_month_entry.bind('<Tab>', lambda e: from_day_entry.focus())
        from_day_entry.bind('<KeyRelease>', on_from_day_keyrelease)
        from_day_entry.bind('<Tab>', lambda e: to_year_entry.focus())
        to_year_entry.bind('<KeyRelease>', on_to_year_keyrelease)
        to_year_entry.bind('<Tab>', lambda e: to_month_entry.focus())
        to_month_entry.bind('<KeyRelease>', on_to_month_keyrelease)
        to_month_entry.bind('<Tab>', lambda e: to_day_entry.focus())
        to_day_entry.bind('<KeyRelease>', on_to_day_keyrelease)
        to_day_entry.bind('<Tab>', lambda e: type_combo.focus())

        ttk.Label(dialog, text="타입:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        type_var = tk.StringVar()
        type_combo = ttk.Combobox(dialog, textvariable=type_var, values=["", "income", "expense"])
        type_combo.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="카테고리:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(dialog, textvariable=category_var, state="readonly", width=30)
        category_combo.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)

        def update_categories(*args):
            """타입 변경 시 카테고리 업데이트"""
            type_val = type_var.get().strip()
            if type_val in ['income', 'expense']:
                categories = self.service.get_categories(type_=type_val)
            else:
                categories = self.service.get_categories()
            category_combo['values'] = [""] + categories

        # 초기 카테고리 로드
        update_categories()
        # 타입 변경 시 카테고리 업데이트
        type_var.trace('w', update_categories)

        ttk.Label(dialog, text="메모 검색:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        query_entry = ttk.Entry(dialog)
        query_entry.grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)

        # 검색 결과 표시 영역
        result_frame = ttk.LabelFrame(dialog, text="검색 결과")
        result_frame.grid(row=5, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=10)
        dialog.grid_rowconfigure(5, weight=1)
        dialog.grid_columnconfigure(1, weight=1)

        result_text = scrolledtext.ScrolledText(result_frame, height=12, width=70)
        result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        def search():
            try:
                # 날짜 조합 (자동 형식화)
                from_year = from_year_entry.get().strip().zfill(4)
                from_month = from_month_entry.get().strip().zfill(2)
                from_day = from_day_entry.get().strip().zfill(2)
                from_date = f"{from_year}-{from_month}-{from_day}" if from_year and from_year != "0000" else None

                to_year = to_year_entry.get().strip().zfill(4)
                to_month = to_month_entry.get().strip().zfill(2)
                to_day = to_day_entry.get().strip().zfill(2)
                to_date = f"{to_year}-{to_month}-{to_day}" if to_year and to_year != "0000" else None

                category_input = category_var.get()
                category_name = self._extract_category_name(category_input) if category_input else None

                type_input = type_var.get().strip().lower()
                if type_input in self.type_abbr_map:
                    type_input = self.type_abbr_map[type_input]

                results = self.service.search_transactions(
                    from_date=from_date,
                    to_date=to_date,
                    category=category_name,
                    type_=type_input or None,
                    query=query_entry.get() or None,
                )

                result_list = list(results)

                # 대화상자의 검색 결과 표시
                result_text.delete(1.0, tk.END)
                if result_list:
                    result_text.insert(tk.END, f"검색 결과: {len(result_list)}개\n")
                    result_text.insert(tk.END, "-" * 70 + "\n")
                    for tx in result_list:
                        memo_str = f" | {tx.memo}" if tx.memo else ""
                        result_text.insert(tk.END, f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}\n")
                else:
                    result_text.insert(tk.END, "[정보] 검색 결과가 없습니다.")

                # 거래 탭으로도 결과 표시
                self.transaction_text.delete(1.0, tk.END)
                if result_list:
                    for tx in result_list:
                        memo_str = f" | {tx.memo}" if tx.memo else ""
                        self.transaction_text.insert(tk.END, f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}\n")
                else:
                    self.transaction_text.insert(tk.END, "[정보] 검색 결과가 없습니다.")

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    # CLI 명령어 조합
                    cmd_parts = ["$ search"]
                    if from_date:
                        cmd_parts.append(f"-from {from_date}")
                    if to_date:
                        cmd_parts.append(f"-to {to_date}")
                    if category_var.get():
                        cmd_parts.append(f"-category {category_var.get()}")
                    if type_var.get():
                        cmd_parts.append(f"-type {type_var.get()}")
                    if query_entry.get():
                        cmd_parts.append(f"-q {query_entry.get()}")

                    self.log_text.insert(tk.END, f"{' '.join(cmd_parts)}\n")
                    self.log_text.insert(tk.END, f"[검색] {len(result_list)}개 결과\n")
                    self.log_text.see(tk.END)

            except Exception as e:
                result_text.delete(1.0, tk.END)
                result_text.insert(tk.END, f"[오류] {str(e)}")
                messagebox.showerror("오류", str(e))

        # 버튼 프레임
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)
        tk.Button(button_frame, text="검색", command=search, width=15, bg="#2196F3", fg="white", font=("Arial", 10, "bold")).pack()

    def show_update_dialog(self) -> None:
        """거래 수정 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("거래 수정")
        dialog.geometry("450x350")

        ttk.Label(dialog, text="거래 ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        id_entry = ttk.Entry(dialog)
        id_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="날짜 (YYYY-MM-DD):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        date_entry = ttk.Entry(dialog)
        date_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="타입:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        type_var = tk.StringVar()
        type_combo = ttk.Combobox(dialog, textvariable=type_var, values=["", "income", "expense"], state="readonly")
        type_combo.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="카테고리:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(dialog, textvariable=category_var, state="readonly", width=30)
        category_combo.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)

        def update_categories(*args):
            """타입 변경 시 카테고리 업데이트"""
            type_val = type_var.get().strip()
            if type_val in ['income', 'expense']:
                categories = self.service.get_categories(type_=type_val)
            else:
                categories = self.service.get_categories()
            category_combo['values'] = [""] + categories

        # 초기 카테고리 로드
        update_categories()
        # 타입 변경 시 카테고리 업데이트
        type_var.trace('w', update_categories)

        ttk.Label(dialog, text="금액 (원):").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        amount_entry = ttk.Entry(dialog)
        amount_entry.grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)

        ttk.Label(dialog, text="메모:").grid(row=5, column=0, sticky=tk.W, padx=5, pady=5)
        memo_entry = ttk.Entry(dialog)
        memo_entry.grid(row=5, column=1, sticky=tk.EW, padx=5, pady=5)

        def update():
            try:
                tx_id = id_entry.get()
                if not tx_id:
                    messagebox.showerror("오류", "거래 ID를 입력하세요.")
                    return

                # 비어있지 않은 필드만 업데이트
                self.service.update_transaction(
                    tx_id,
                    date=date_entry.get() or None,
                    type_=type_var.get() or None,
                    category=category_var.get() or None,
                    amount=int(amount_entry.get()) if amount_entry.get() else None,
                    memo=memo_entry.get() or None,
                )
                message = f"거래 수정 완료: {tx_id}"
                messagebox.showinfo("성공", message)

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    # CLI 명령어 조합
                    cmd_parts = [f"$ update -id {tx_id}"]
                    if date_entry.get():
                        cmd_parts.append(f"-date {date_entry.get()}")
                    if type_var.get():
                        cmd_parts.append(f"-type {type_var.get()}")
                    if category_var.get():
                        cmd_parts.append(f"-category {category_var.get()}")
                    if amount_entry.get():
                        cmd_parts.append(f"-amount {amount_entry.get()}")
                    if memo_entry.get():
                        cmd_parts.append(f"-memo {memo_entry.get()}")

                    self.log_text.insert(tk.END, f"{' '.join(cmd_parts)}\n")
                    self.log_text.insert(tk.END, f"[수정 완료] {message}\n")
                    self.log_text.see(tk.END)

                self.refresh_transactions()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="수정", command=update).grid(row=6, column=0, columnspan=2, pady=10)

    def show_delete_dialog(self) -> None:
        """삭제 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("거래 삭제")
        dialog.geometry("300x100")

        ttk.Label(dialog, text="삭제할 거래 ID:").pack(padx=5, pady=5)
        id_entry = ttk.Entry(dialog)
        id_entry.pack(padx=5, pady=5)

        def delete():
            try:
                tx_id = id_entry.get()
                if self.service.delete_transaction(tx_id):
                    message = "거래 삭제 완료"
                    messagebox.showinfo("성공", message)

                    # 하이브리드 모드: 로그 패널에 출력
                    if self.hybrid_mode and hasattr(self, 'log_text'):
                        self.log_text.insert(tk.END, f"$ delete -id {tx_id}\n")
                        self.log_text.insert(tk.END, f"[삭제 완료] {tx_id}\n")
                        self.log_text.see(tk.END)

                    self.refresh_transactions()
                    dialog.destroy()
                else:
                    messagebox.showerror("오류", "거래를 찾을 수 없습니다.")
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="삭제", command=delete).pack(pady=10)

    def show_add_category_dialog(self) -> None:
        """카테고리 추가 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("카테고리 추가")
        dialog.geometry("300x100")

        ttk.Label(dialog, text="카테고리명:").pack(padx=5, pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.pack(padx=5, pady=5)

        def add():
            try:
                cat_name = name_entry.get()
                self.service.add_category(cat_name)
                message = "카테고리 추가 완료"
                messagebox.showinfo("성공", message)

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"$ category add\n")
                    self.log_text.insert(tk.END, f"[저장 완료] category={cat_name}\n")
                    self.log_text.see(tk.END)

                self.refresh_categories()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="추가", command=add).pack(pady=10)

    def show_delete_category_dialog(self) -> None:
        """카테고리 삭제 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("카테고리 삭제")
        dialog.geometry("300x100")

        ttk.Label(dialog, text="삭제할 카테고리:").pack(padx=5, pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.pack(padx=5, pady=5)

        def delete():
            try:
                cat_name = name_entry.get()
                self.service.delete_category(cat_name)
                message = "카테고리 삭제 완료"
                messagebox.showinfo("성공", message)

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"$ category remove\n")
                    self.log_text.insert(tk.END, f"[삭제 완료] {cat_name}\n")
                    self.log_text.see(tk.END)

                self.refresh_categories()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="삭제", command=delete).pack(pady=10)

    # ===== 화면 갱신 =====

    def refresh_transactions(self) -> None:
        """거래 목록 갱신"""
        self.transaction_text.delete(1.0, tk.END)
        try:
            # 하이브리드 모드: CLI 명령어 표시
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"$ list\n")

            transactions = self.service.get_transactions(limit=50)
            for tx in transactions:
                memo_str = f" | {tx.memo}" if tx.memo else ""
                self.transaction_text.insert(tk.END, f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}\n")

            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.see(tk.END)
        except Exception as e:
            self.transaction_text.insert(tk.END, f"[오류] {str(e)}")

    def refresh_categories(self) -> None:
        """카테고리 목록 갱신"""
        self.category_text.delete(1.0, tk.END)
        try:
            categories = self.service.get_categories()
            for cat in categories:
                self.category_text.insert(tk.END, f"- {cat}\n")
        except Exception as e:
            self.category_text.insert(tk.END, f"[오류] {str(e)}")

    def show_summary(self) -> None:
        """월별 요약 표시"""
        self.summary_text.delete(1.0, tk.END)
        try:
            month = self.summary_month.get()
            summary = self.service.get_month_summary(month, top_n=5)

            output = f"=== {summary['month']} 월별 요약 ===\n"
            output += f"총 수입: {summary['income']:,}원\n"
            output += f"총 지출: {summary['expense']:,}원\n"
            output += f"잔액: {summary['balance']:,}원\n"

            if summary['budget']:
                budget = summary['budget']
                rate = budget['rate']
                status = "초과" if budget['exceeded'] else "정상"
                output += f"\n예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]\n"
                if budget['exceeded']:
                    excess = budget['used'] - budget['amount']
                    output += f"[경고] 예산을 {excess:,}원 초과했습니다!\n"
            else:
                output += "\n예산: 설정되지 않음\n"

            if summary['category_top']:
                output += f"\n지출 TOP {len(summary['category_top'])}\n"
                for i, (cat, amount) in enumerate(summary['category_top'], 1):
                    output += f"{i}) {cat:12} {amount:>10,}원\n"
            else:
                output += "\n[정보] 해당 월의 거래가 없습니다.\n"

            self.summary_text.insert(tk.END, output)

            # 하이브리드 모드: 로그 패널에 출력
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"$ summary -month {month}\n")
                self.log_text.insert(tk.END, f"{output}\n")
                self.log_text.see(tk.END)
        except Exception as e:
            error_msg = f"[오류] {str(e)}"
            self.summary_text.insert(tk.END, error_msg)
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"$ summary -month {self.summary_month.get()}\n")
                self.log_text.insert(tk.END, f"{error_msg}\n")
                self.log_text.see(tk.END)

    def save_budget(self) -> None:
        """예산 저장"""
        try:
            month = self.budget_month.get()
            amount = int(self.budget_amount.get())
            self.service.set_budget(month, amount)
            message = f"{month} 예산 {amount:,}원이 저장되었습니다."
            messagebox.showinfo("성공", message)

            # 하이브리드 모드: 로그 패널에 출력
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"$ budget set -month {month} -amount {amount}\n")
                self.log_text.insert(tk.END, f"[저장 완료] {message}\n")
                self.log_text.see(tk.END)

            # 조회 결과 초기화
            self.budget_result_text.delete(1.0, tk.END)
        except Exception as e:
            messagebox.showerror("오류", str(e))

    def query_budget(self) -> None:
        """예산 조회"""
        try:
            month = self.budget_query_month.get()
            budget = self.service.get_budget(month)

            self.budget_result_text.delete(1.0, tk.END)

            if budget:
                output = f"=== {month} 예산 조회 ===\n"
                output += f"설정 예산: {budget.amount:,}원\n"
                self.budget_result_text.insert(tk.END, output)
            else:
                self.budget_result_text.insert(tk.END, f"[정보] {month}의 예산이 설정되지 않았습니다.")
        except Exception as e:
            self.budget_result_text.delete(1.0, tk.END)
            self.budget_result_text.insert(tk.END, f"[오류] {str(e)}")

    def show_add_budget_dialog(self) -> None:
        """예산 설정 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("예산 설정")
        dialog.geometry("350x180")

        ttk.Label(dialog, text="월 (YYYY-MM):").pack(padx=10, pady=5)
        month_entry = ttk.Entry(dialog, width=20)
        month_entry.pack(padx=10, pady=5)
        month_entry.insert(0, datetime.now().strftime("%Y-%m"))

        ttk.Label(dialog, text="금액 (원):").pack(padx=10, pady=5)
        amount_entry = ttk.Entry(dialog, width=20)
        amount_entry.pack(padx=10, pady=5)

        def save():
            try:
                month = month_entry.get()
                amount = int(amount_entry.get())
                self.service.set_budget(month, amount)
                message = f"{month} 예산 {amount:,}원이 저장되었습니다."
                messagebox.showinfo("성공", message)

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"$ budget set -month {month} -amount {amount}\n")
                    self.log_text.insert(tk.END, f"[저장 완료] {message}\n")
                    self.log_text.see(tk.END)

                dialog.destroy()
            except Exception as e:
                messagebox.showerror("오류", str(e))

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=15)
        tk.Button(button_frame, text="저장", command=save, width=15, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack()

    def show_query_budget_dialog(self) -> None:
        """예산 조회 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("예산 조회")
        dialog.geometry("450x350")

        # 월 입력
        input_frame = ttk.Frame(dialog)
        input_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(input_frame, text="월 (YYYY-MM):").pack(side=tk.LEFT, padx=5)
        month_entry = ttk.Entry(input_frame, width=15)
        month_entry.pack(side=tk.LEFT, padx=5)
        month_entry.insert(0, datetime.now().strftime("%Y-%m"))

        # 조회 버튼
        def query():
            try:
                month = month_entry.get()
                budget = self.service.get_budget(month)

                # 결과 프레임 초기화
                result_text.config(state="normal")
                result_text.delete(1.0, tk.END)

                if not budget:
                    result_text.insert(tk.END, f"[정보] {month}의 예산이 설정되지 않았습니다.")
                    result_text.config(state="disabled")
                    return

                # 월별 거래 조회
                summary = self.service.get_month_summary(month)
                total_expense = summary['expense']
                budget_amount = budget.amount

                # 사용율 계산
                usage_rate = (total_expense / budget_amount * 100) if budget_amount > 0 else 0
                is_exceeded = usage_rate > 100

                # 결과 출력
                result_text.insert(tk.END, f"=== {month} 예산 조회 ===\n\n")
                result_text.insert(tk.END, f"예산: {budget_amount:,}원\n")
                result_text.insert(tk.END, f"사용: {total_expense:,}원\n")
                result_text.insert(tk.END, f"사용율: {usage_rate:.1f}%\n\n")

                if is_exceeded:
                    excess_rate = usage_rate - 100
                    excess_amount = total_expense - budget_amount
                    result_text.insert(tk.END, "초과: ", "normal")
                    result_text.insert(tk.END, f"{excess_rate:.1f}%", "excess")
                    result_text.insert(tk.END, f" ({excess_amount:,}원)\n", "normal")
                else:
                    remaining = budget_amount - total_expense
                    result_text.insert(tk.END, f"남은예산: {remaining:,}원\n", "normal")

                # 프로그레스 바 표시
                bar_length = 30
                filled = min(int(usage_rate / 100 * bar_length), bar_length)
                bar = "█" * filled + "░" * (bar_length - filled)
                result_text.insert(tk.END, f"\n[{bar}]\n")

                result_text.config(state="disabled")
            except Exception as e:
                result_text.config(state="normal")
                result_text.delete(1.0, tk.END)
                result_text.insert(tk.END, f"[오류] {str(e)}")
                result_text.config(state="disabled")

        button_frame = ttk.Frame(input_frame)
        button_frame.pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="조회", command=query, width=10, bg="#2196F3", fg="white", font=("Arial", 10, "bold")).pack()

        # 결과 표시
        result_frame = ttk.LabelFrame(dialog, text="조회 결과")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        result_text = tk.Text(result_frame, height=12, width=50, state="disabled")
        result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 태그 설정 (색상)
        result_text.tag_config("excess", foreground="red", font=("Arial", 10, "bold"))
        result_text.tag_config("normal", foreground="black")

        # 초기 조회
        query()

    def import_csv(self) -> None:
        """CSV 가져오기"""
        from tkinter.filedialog import askopenfilename

        file_path = askopenfilename(filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not file_path:
            return

        try:
            imported, skipped, error_report = self.service.import_transactions(file_path)
            message = f"{file_path} (imported={imported}, skipped={skipped})"
            messagebox.showinfo("완료", message)

            # 하이브리드 모드: 로그 패널에 출력
            if self.hybrid_mode and hasattr(self, 'log_text'):
                self.log_text.insert(tk.END, f"$ import -from {file_path}\n")
                self.log_text.insert(tk.END, f"[완료] {message}\n")
                self.log_text.see(tk.END)

            self.refresh_transactions()
        except Exception as e:
            messagebox.showerror("오류", str(e))

    def export_csv(self) -> None:
        """CSV 내보내기"""
        from tkinter.filedialog import asksaveasfilename

        # 월 또는 기간 선택 대화상자
        dialog = tk.Toplevel(self.root)
        dialog.title("CSV 내보내기")
        dialog.geometry("350x200")

        ttk.Label(dialog, text="내보내기 방식:").pack(padx=5, pady=5)
        export_type = tk.StringVar(value="month")
        ttk.Radiobutton(dialog, text="월별", variable=export_type, value="month").pack(anchor=tk.W, padx=10)
        ttk.Radiobutton(dialog, text="기간별", variable=export_type, value="range").pack(anchor=tk.W, padx=10)

        ttk.Label(dialog, text="월 (YYYY-MM):").pack(padx=5, pady=5)
        month_entry = ttk.Entry(dialog)
        month_entry.pack(padx=5, pady=5)
        month_entry.insert(0, datetime.now().strftime("%Y-%m"))

        ttk.Label(dialog, text="시작 날짜 (YYYY-MM-DD):").pack(padx=5, pady=5)
        from_entry = ttk.Entry(dialog)
        from_entry.pack(padx=5, pady=5)

        ttk.Label(dialog, text="종료 날짜 (YYYY-MM-DD):").pack(padx=5, pady=5)
        to_entry = ttk.Entry(dialog)
        to_entry.pack(padx=5, pady=5)

        def export():
            file_path = asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            try:
                if export_type.get() == "month":
                    count = self.service.export_transactions(file_path, month=month_entry.get())
                    # 하이브리드 모드: CLI 명령어 표시
                    cmd = f"$ export -out {file_path} -month {month_entry.get()}"
                else:
                    count = self.service.export_transactions(
                        file_path,
                        from_date=from_entry.get(),
                        to_date=to_entry.get()
                    )
                    # 하이브리드 모드: CLI 명령어 표시
                    cmd = f"$ export -out {file_path} -from {from_entry.get()} -to {to_entry.get()}"

                message = f"{file_path} ({count} records)"
                messagebox.showinfo("완료", message)

                # 하이브리드 모드: 로그 패널에 출력
                if self.hybrid_mode and hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"{cmd}\n")
                    self.log_text.insert(tk.END, f"[완료] {message}\n")
                    self.log_text.see(tk.END)

                dialog.destroy()
            except Exception as e:
                messagebox.showerror("오류", str(e))

        ttk.Button(dialog, text="내보내기", command=export).pack(pady=10)

        dialog.transient(self.root)
        dialog.grab_set()
        self.root.wait_window(dialog)

    # ===== CLI 명령어 처리 =====

    def execute_cli_command(self) -> None:
        """CLI 명령어 실행"""
        if not self.hybrid_mode or not hasattr(self, 'cli_input'):
            return

        command_str = self.cli_input.get().strip()
        if not command_str:
            return

        self.log_text.insert(tk.END, f"\n$ {command_str}\n")
        self.cli_input.delete(0, tk.END)

        try:
            # 명령어 파싱
            parts = command_str.split()
            if not parts:
                return

            cmd = parts[0]
            args = parts[1:]

            # CLI 명령어 처리
            if cmd == 'add':
                self._cli_add()
            elif cmd == 'list':
                self._cli_list(args)
            elif cmd == 'search':
                self._cli_search(args)
            elif cmd == 'summary':
                self._cli_summary(args)
            elif cmd == 'budget':
                self._cli_budget(args)
            elif cmd == 'category':
                self._cli_category(args)
            elif cmd == 'update':
                self._cli_update(args)
            elif cmd == 'delete':
                self._cli_delete(args)
            elif cmd == 'import':
                self._cli_import(args)
            elif cmd == 'export':
                self._cli_export(args)
            elif cmd in ['-help', '--help', 'help']:
                self.show_cli_help()
            else:
                self.log_text.insert(tk.END, f"[오류] 알 수 없는 명령어: {cmd}\n")

            self.log_text.see(tk.END)
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")
            self.log_text.see(tk.END)

    def _cli_add(self) -> None:
        """CLI: 거래 추가 (대화형)"""
        # 대화상자 표시
        self.show_add_transaction_dialog()

    def _cli_list(self, args: list) -> None:
        """CLI: 거래 목록"""
        limit = 10
        for i, arg in enumerate(args):
            if arg in ['--limit', '-limit'] and i + 1 < len(args):
                try:
                    limit = int(args[i + 1])
                except:
                    pass

        transactions = self.service.get_transactions(limit=limit)
        if not transactions:
            self.log_text.insert(tk.END, "[정보] 거래가 없습니다.\n")
            return

        for tx in transactions:
            memo_str = f" | {tx.memo}" if tx.memo else ""
            tags_str = f" [{tx.tags}]" if tx.tags else ""
            self.log_text.insert(tk.END, f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}{tags_str}\n")

    def _cli_search(self, args: list) -> None:
        """CLI: 거래 검색"""
        # 간단한 파싱
        from_date = None
        to_date = None
        category = None
        type_ = None
        query = None
        tag = None

        i = 0
        while i < len(args):
            if args[i] in ['-from', '--from'] and i + 1 < len(args):
                from_date = args[i + 1]
                i += 2
            elif args[i] in ['-to', '--to'] and i + 1 < len(args):
                to_date = args[i + 1]
                i += 2
            elif args[i] in ['-category'] and i + 1 < len(args):
                category = args[i + 1]
                i += 2
            elif args[i] in ['-type'] and i + 1 < len(args):
                type_ = args[i + 1]
                i += 2
            elif args[i] in ['-q'] and i + 1 < len(args):
                query = args[i + 1]
                i += 2
            elif args[i] in ['-tag'] and i + 1 < len(args):
                tag = args[i + 1]
                i += 2
            else:
                i += 1

        results = self.service.search_transactions(
            from_date=from_date,
            to_date=to_date,
            category=category,
            type_=type_,
            query=query,
            tag=tag,
        )

        result_list = list(results)
        if not result_list:
            self.log_text.insert(tk.END, "[정보] 검색 결과가 없습니다.\n")
            return

        for tx in result_list:
            memo_str = f" | {tx.memo}" if tx.memo else ""
            self.log_text.insert(tk.END, f"{tx.id} | {tx.date} | {tx.type:8} | {tx.category:12} | {tx.amount:>12,}{memo_str}\n")

    def _cli_summary(self, args: list) -> None:
        """CLI: 월별 요약"""
        month = None
        top_n = 5

        i = 0
        while i < len(args):
            if args[i] in ['-month', '--month'] and i + 1 < len(args):
                month = args[i + 1]
                i += 2
            elif args[i] in ['-top'] and i + 1 < len(args):
                try:
                    top_n = int(args[i + 1])
                except:
                    pass
                i += 2
            else:
                i += 1

        if not month:
            self.log_text.insert(tk.END, "[오류] -month YYYY-MM 옵션이 필수입니다.\n")
            return

        try:
            summary = self.service.get_month_summary(month, top_n=top_n)

            output = f"=== {summary['month']} 월별 요약 ===\n"
            output += f"총 수입: {summary['income']:,}원\n"
            output += f"총 지출: {summary['expense']:,}원\n"
            output += f"잔액: {summary['balance']:,}원\n"

            if summary['budget']:
                budget = summary['budget']
                rate = budget['rate']
                status = "초과" if budget['exceeded'] else "정상"
                output += f"\n예산: {budget['amount']:,}원 (사용률 {rate:.1f}%) [{status}]\n"
                if budget['exceeded']:
                    excess = budget['used'] - budget['amount']
                    output += f"[경고] 예산을 {excess:,}원 초과했습니다!\n"
            else:
                output += "\n예산: 설정되지 않음\n"

            if summary['category_top']:
                output += f"\n지출 TOP {len(summary['category_top'])}\n"
                for i, (cat, amount) in enumerate(summary['category_top'], 1):
                    output += f"{i}) {cat:12} {amount:>10,}원\n"
            else:
                output += "\n[정보] 해당 월의 거래가 없습니다.\n"

            self.log_text.insert(tk.END, output)
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def _cli_budget(self, args: list) -> None:
        """CLI: 예산 설정"""
        if not args or args[0] != 'set':
            self.log_text.insert(tk.END, "[오류] 'budget set -month YYYY-MM -amount <금액>' 형식으로 사용하세요.\n")
            return

        month = None
        amount = None

        i = 1
        while i < len(args):
            if args[i] in ['-month', '--month'] and i + 1 < len(args):
                month = args[i + 1]
                i += 2
            elif args[i] in ['-amount'] and i + 1 < len(args):
                try:
                    amount = int(args[i + 1])
                except:
                    pass
                i += 2
            else:
                i += 1

        if not month or not amount:
            self.log_text.insert(tk.END, "[오류] -month와 -amount 옵션이 필수입니다.\n")
            return

        try:
            self.service.set_budget(month, amount)
            self.log_text.insert(tk.END, f"[저장 완료] {month} 예산 {amount:,}원\n")
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def _cli_category(self, args: list) -> None:
        """CLI: 카테고리 관리"""
        if not args:
            self.log_text.insert(tk.END, "[오류] 'category add/list/remove' 형식으로 사용하세요.\n")
            return

        sub_cmd = args[0]

        try:
            if sub_cmd == 'list':
                categories = self.service.get_categories()
                self.log_text.insert(tk.END, "\n등록된 카테고리:\n")
                for cat in categories:
                    self.log_text.insert(tk.END, f"- {cat}\n")
            elif sub_cmd == 'add':
                # 대화상자 표시
                self.show_add_category_dialog()
            elif sub_cmd == 'remove':
                # 대화상자 표시
                self.show_delete_category_dialog()
            else:
                self.log_text.insert(tk.END, "[오류] 'category add/list/remove' 형식으로 사용하세요.\n")
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def _cli_update(self, args: list) -> None:
        """CLI: 거래 수정"""
        # 대화상자 표시
        self.show_update_dialog()

    def _cli_delete(self, args: list) -> None:
        """CLI: 거래 삭제"""
        tx_id = None

        i = 0
        while i < len(args):
            if args[i] in ['-id'] and i + 1 < len(args):
                tx_id = args[i + 1]
                i += 2
            else:
                i += 1

        if not tx_id:
            self.log_text.insert(tk.END, "[오류] -id <거래ID> 옵션이 필수입니다.\n")
            return

        try:
            if self.service.delete_transaction(tx_id):
                self.log_text.insert(tk.END, f"[삭제 완료] {tx_id}\n")
                self.refresh_transactions()
            else:
                self.log_text.insert(tk.END, f"[오류] 거래를 찾을 수 없습니다: {tx_id}\n")
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def _cli_import(self, args: list) -> None:
        """CLI: CSV 가져오기"""
        from_file = None

        i = 0
        while i < len(args):
            if args[i] in ['-from'] and i + 1 < len(args):
                from_file = args[i + 1]
                i += 2
            else:
                i += 1

        if not from_file:
            self.log_text.insert(tk.END, "[오류] -from <csv파일> 옵션이 필수입니다.\n")
            return

        try:
            imported, skipped, error_report = self.service.import_transactions(from_file)
            self.log_text.insert(tk.END, f"[완료] {from_file} (imported={imported}, skipped={skipped})\n")
            self.refresh_transactions()
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def _cli_export(self, args: list) -> None:
        """CLI: CSV 내보내기"""
        out_file = None
        month = None
        from_date = None
        to_date = None

        i = 0
        while i < len(args):
            if args[i] in ['-out'] and i + 1 < len(args):
                out_file = args[i + 1]
                i += 2
            elif args[i] in ['-month', '--month'] and i + 1 < len(args):
                month = args[i + 1]
                i += 2
            elif args[i] in ['-from'] and i + 1 < len(args):
                from_date = args[i + 1]
                i += 2
            elif args[i] in ['-to'] and i + 1 < len(args):
                to_date = args[i + 1]
                i += 2
            else:
                i += 1

        if not out_file:
            self.log_text.insert(tk.END, "[오류] -out <csv파일> 옵션이 필수입니다.\n")
            return

        try:
            count = self.service.export_transactions(out_file, month=month, from_date=from_date, to_date=to_date)
            self.log_text.insert(tk.END, f"[완료] {out_file} ({count} records)\n")
        except Exception as e:
            self.log_text.insert(tk.END, f"[오류] {str(e)}\n")

    def show_cli_help(self) -> None:
        """CLI 도움말"""
        help_text = """
=== 가계부 CLI 명령어 ===

기본 명령어:
  add                        거래 추가 (대화형)
  list [--limit N]           거래 목록 (기본: 10)
  search [옵션들]            거래 검색
    -from DATE               시작 날짜
    -to DATE                 종료 날짜
    -category CAT            카테고리
    -type TYPE               income/expense
    -q QUERY                 메모 검색
    -tag TAG                 태그 검색
  summary -month YYYY-MM     월별 요약
    -top N                   TOP N (기본: 5)
  budget set -month -amount  예산 설정
  category [add/list/remove] 카테고리 관리
  update -id ID              거래 수정
  delete -id ID              거래 삭제
  import -from CSV           CSV 가져오기
  export -out CSV            CSV 내보내기
    [-month YYYY-MM]         월별
    [-from DATE -to DATE]    기간별

예시:
  list --limit 20
  search -category food -from 2024-01-01
  summary -month 2024-01 -top 3
  budget set -month 2024-01 -amount 500000
  delete -id TX-000001
"""
        self.log_text.insert(tk.END, help_text + "\n")
        self.log_text.see(tk.END)

    # ===== 실행 =====

    def run(self) -> None:
        """GUI 실행"""
        self.root.mainloop()
