"""가계부 애플리케이션 진입점"""
import sys
from .modes import main


if __name__ == '__main__':
    exit_code = main(sys.argv[1:])
    sys.exit(exit_code)
