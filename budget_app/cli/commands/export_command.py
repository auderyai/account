"""CSV 내보내기 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class ExportCommand(BaseCommand):
    """거래 내보내기 (CSV 파일)"""

    def execute_interactive(self) -> int:
        """대화형: 내보내기 옵션을 단계별로 입력 (각 단계에서 오류 검증)"""
        out_path = self._input_file_path("내보낼 CSV 파일 경로 (예: export.csv): ", must_exist=False)

        print("\n범위를 선택하세요:")
        print("  1. 전체 내보내기")
        print("  2. 월별 내보내기")
        print("  3. 기간별 내보내기")
        choice = self._input_choice("\n선택 (1-3): ", range(1, 4))

        opts = {'out': out_path}
        if choice == 2:
            opts['month'] = self._input_month("월 (YYYY-MM): ", required=True)
        elif choice == 3:
            opts['from'] = self._input_date("시작 날짜 (YYYY-MM-DD): ", required=True)
            opts['to'] = self._input_date("종료 날짜 (YYYY-MM-DD): ", required=True)
            if opts['from'] > opts['to']:
                print("[경고] 시작 날짜가 종료 날짜보다 늦습니다. 자동으로 교환합니다.")
                opts['from'], opts['to'] = opts['to'], opts['from']

        return self.execute(**opts)

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 내보내기 (CSV 파일)"""
        try:
            # -out <csv파일> 옵션 (필수)
            out_path = kwargs.get('out')
            if not out_path:
                print("[오류] -out <csv파일> 옵션이 필수입니다.")
                return 1

            # 범위 옵션 추출 (월 또는 기간)
            month = kwargs.get('month')           # -month YYYY-MM
            from_date = kwargs.get('from')        # -from YYYY-MM-DD
            to_date = kwargs.get('to')            # -to YYYY-MM-DD

            # Service 계층에서 CSV 파일 내보내기
            count = self.service.export_transactions(out_path, month=month, from_date=from_date, to_date=to_date)

            # 완료 메시지
            print(f"[완료] {out_path} ({count} records)")
            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
