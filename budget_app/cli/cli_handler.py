"""CLI 명령어 라우터 (각 명령어는 별도 모듈에서 처리)"""
from typing import Optional
from ..service import BudgetService
from .parser import parse_args
from .commands import (
    AddCommand, ListCommand, SearchCommand, SummaryCommand,
    BudgetCommand, CategoryCommand, UpdateCommand, DeleteCommand,
    ImportCommand, ExportCommand
)


class CLIHandler:
    """CLI 명령어 라우터 (각 Command 객체로 위임)"""

    def __init__(self, service: BudgetService):
        """각 명령어 객체 생성 (팩토리 패턴)"""
        self.service = service
        # 각 명령어 객체 생성 (Service 계층 주입)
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
        }

    def handle_command(self, argv: list) -> int:
        """명령어를 해당 Command 객체에 라우팅"""
        if not argv:
            self.print_help()
            return 0

        parser = parse_args(argv)
        command_name = parser.command

        # 해당 Command 객체 조회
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
