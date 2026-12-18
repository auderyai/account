"""실행 모드 처리 (CLI/GUI/하이브리드)"""
import sys
from .repository.sqlite_repo import SQLiteRepository
from .service import BudgetService
from .cli.cli_handler import CLIHandler
from .gui.gui_app import BudgetGUIApp
from .cli.parser import parse_args


def run_cli_mode(argv: list) -> int:
    """CLI 모드 실행"""
    repo = SQLiteRepository(data_dir='./data')
    service = BudgetService(repo)
    cli = CLIHandler(service)

    exit_code = cli.handle_command(argv)
    service.close()
    return exit_code


def run_gui_mode() -> None:
    """GUI 모드 실행"""
    repo = SQLiteRepository(data_dir='./data')
    service = BudgetService(repo)
    app = BudgetGUIApp(service, hybrid_mode=False)
    app.run()
    service.close()


def run_hybrid_mode() -> None:
    """하이브리드 모드 실행 (GUI + CLI 양방향 동기화)"""
    repo = SQLiteRepository(data_dir='./data')
    service = BudgetService(repo)
    app = BudgetGUIApp(service, hybrid_mode=True)
    app.run()
    service.close()


def select_mode() -> str:
    """대화형 모드 선택"""
    print("\n=== 실행 모드 선택 ===")
    print("1. CLI 모드 (명령줄)")
    print("2. GUI 모드 (메뉴)")
    print("3. 하이브리드 모드 (GUI + CLI)")

    while True:
        choice = input("\n선택 (1-3): ").strip()
        if choice in ['1', '2', '3']:
            return ['cli', 'gui', 'hybrid'][int(choice) - 1]
        print("[오류] 1, 2, 3 중 하나를 선택하세요.")


def main(argv: list = None) -> int:
    """메인 진입점"""
    if argv is None:
        argv = sys.argv[1:]

    # 옵션 파싱
    parser = parse_args(argv)

    # 모드 결정
    if parser.has('gui'):
        run_gui_mode()
        return 0
    elif parser.has('hybrid'):
        run_hybrid_mode()
        return 0
    elif parser.has('help') or parser.has('h'):
        CLIHandler(BudgetService(SQLiteRepository())).print_help()
        return 0
    elif argv and not argv[0].startswith('-'):
        # 명령어가 있으면 CLI 모드
        return run_cli_mode(argv)
    else:
        # 옵션만 있거나 아무것도 없으면 모드 선택
        mode = select_mode()
        if mode == 'cli':
            return run_cli_mode([])
        elif mode == 'gui':
            run_gui_mode()
            return 0
        elif mode == 'hybrid':
            run_hybrid_mode()
            return 0

    return 0
