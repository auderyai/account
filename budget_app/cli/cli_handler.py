"""CLI 명령어 라우터 (각 명령어는 별도 모듈에서 처리)"""
from typing import Optional
from ..service import BudgetService
from .parser import parse_args
from .commands import (
    AddCommand, ListCommand, SearchCommand, SummaryCommand,
    BudgetCommand, CategoryCommand, UpdateCommand, DeleteCommand,
    ImportCommand, ExportCommand, BackupCommand, RecurringCommand
)


class CLIHandler:
    """CLI 명령어 라우터 (각 Command 객체로 위임)"""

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
        ('backup',   '데이터 백업',     '타임스탬프 백업을 생성합니다'),
        ('recurring','반복 내역 관리',  '반복 거래 등록/생성/삭제합니다'),
    ]

    def __init__(self, service: BudgetService):
        """각 명령어 객체 생성 (팩토리 패턴)"""
        self.service = service
        self.commands = {
            'add': AddCommand(service),
            'list': ListCommand(service),
            'search': SearchCommand(service),
            'summary': SummaryCommand(service),
            'budget': BudgetCommand(service),
            'category': CategoryCommand(service),
            'update': UpdateCommand(service),
            'delete': DeleteCommand(service),
            'import': ImportCommand(service),
            'export': ExportCommand(service),
            'backup': BackupCommand(service),
            'recurring': RecurringCommand(service),
        }

    def run_interactive(self) -> int:
        """대화형 메뉴로 명령어 선택 및 실행"""
        while True:
            print("\n" + "=" * 50)
            print("       가계부 - CLI 모드 (명령 선택)")
            print("=" * 50)
            for i, (_, label, desc) in enumerate(self.MENU_ITEMS, 1):
                print(f"  {i:2d}. {label:14s}  {desc}")
            print(f"   0. 종료")
            print("-" * 50)

            choice = input(f"\n실행할 명령 번호를 선택하세요 (0-{len(self.MENU_ITEMS)}): ").strip()

            if choice == '0':
                print("\n프로그램을 종료합니다.")
                return 0

            if not choice.isdigit() or int(choice) < 1 or int(choice) > len(self.MENU_ITEMS):
                print(f"[오류] 0~{len(self.MENU_ITEMS)} 사이의 번호를 입력하세요.")
                continue

            idx = int(choice) - 1
            cmd_name, label, _ = self.MENU_ITEMS[idx]
            command = self.commands[cmd_name]

            print(f"\n--- {label} ---")
            command.execute_interactive()

            input("\n[Enter]를 눌러 메뉴로 돌아갑니다...")

    def handle_command(self, argv: list) -> int:
        """명령어를 해당 Command 객체에 라우팅"""
        if not argv:
            return self.run_interactive()

        parser = parse_args(argv)
        command_name = parser.command

        command = self.commands.get(command_name)
        if command:
            options = dict(parser.args)
            if parser.sub_command:
                options['sub_command'] = parser.sub_command
            if 'from' in options:
                options['from_date'] = options['from']
            if 'to' in options:
                options['to_date'] = options['to']
            if 'type' in options:
                options['type_'] = options['type']
            return command.execute(**options)
        elif command_name in ['-help', '--help', 'help']:
            self.print_help()
            return 0
        else:
            print(f"[오류] 알 수 없는 명령어: {command_name}")
            print("[힌트] 'python -m budget_app -help' 로 도움말을 확인하세요.")
            return 1

    def print_help(self) -> None:
        """도움말 출력"""
        help_text = """
=== 가계부 애플리케이션 ===

사용법: python -m budget_app <command> [options]

명령어:
  add                    거래 추가 (대화형)
  list [--limit N]       거래 목록 (기본: 10)
  search [옵션들]        거래 검색
    -from DATE           시작 날짜 (YYYY-MM-DD)
    -to DATE             종료 날짜 (YYYY-MM-DD)
    -category CAT        카테고리
    -type TYPE           income/expense
    -q QUERY             메모 검색
    -tag TAG             태그 검색
  summary -month YYYY-MM [-top N]
                         월별 요약 (기본 TOP 5)
  budget set -month YYYY-MM -amount 금액
                         예산 설정
  category               카테고리 관리
    add                  카테고리 추가
    list                 카테고리 목록
    remove               카테고리 삭제
  update -id ID [옵션]   거래 수정
  delete -id ID          거래 삭제
  import -from CSV       CSV 가져오기
  export -out CSV        CSV 내보내기
    [-month YYYY-MM]     월별 내보내기
    [-from DATE -to DATE] 기간별 내보내기

옵션:
  -help, --help          도움말 출력
  --gui                  GUI 모드 실행
  --hybrid               GUI + CLI 하이브리드 모드

예시:
  python -m budget_app add
  python -m budget_app list --limit 20
  python -m budget_app search -category food -from 2024-01-01
  python -m budget_app summary -month 2024-01 -top 3
  python -m budget_app delete -id TX-000001
"""
        print(help_text)
