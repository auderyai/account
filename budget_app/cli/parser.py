"""CLI 명령줄 옵션 파서"""
import sys
from typing import Dict, List, Any, Optional


class ArgumentParser:
    """간단한 명령줄 옵션 파서"""

    def __init__(self):
        self.args: Dict[str, Any] = {}
        self.command: Optional[str] = None
        self.sub_command: Optional[str] = None

    def parse(self, argv: List[str]) -> None:
        """명령줄 인자 파싱"""
        if not argv:
            return

        idx = 0

        # 첫 번째 인자: 주 명령어
        if idx < len(argv) and not argv[idx].startswith('-'):
            self.command = argv[idx]
            idx += 1

        # 두 번째 인자: 서브 명령어 (category, budget 등)
        if idx < len(argv) and not argv[idx].startswith('-'):
            self.sub_command = argv[idx]
            idx += 1

        # 옵션 파싱
        while idx < len(argv):
            arg = argv[idx]

            if arg.startswith('--'):
                # 긴 옵션 (--month, --gui, --hybrid 등)
                key = arg[2:]  # '--' 제거
                if '=' in key:
                    k, v = key.split('=', 1)
                    self.args[k] = v
                    idx += 1
                else:
                    if idx + 1 < len(argv) and not argv[idx + 1].startswith('-'):
                        self.args[key] = argv[idx + 1]
                        idx += 2
                    else:
                        self.args[key] = True
                        idx += 1

            elif arg.startswith('-') and arg != '-':
                # 짧은 옵션 (-m, -c, -t 등)
                key = arg[1:]  # '-' 제거
                if idx + 1 < len(argv) and not argv[idx + 1].startswith('-'):
                    self.args[key] = argv[idx + 1]
                    idx += 2
                else:
                    self.args[key] = True
                    idx += 1
            else:
                idx += 1

    def get(self, key: str, default: Any = None) -> Any:
        """옵션 값 조회"""
        return self.args.get(key, default)

    def has(self, key: str) -> bool:
        """옵션 존재 여부 확인"""
        return key in self.args


def parse_args(argv: List[str]) -> ArgumentParser:
    """명령줄 인자 파싱"""
    parser = ArgumentParser()
    parser.parse(argv)
    return parser
