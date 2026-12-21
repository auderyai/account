"""CSV 내보내기 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class ExportCommand(BaseCommand):
    """거래 내보내기 (CSV 파일)"""

    def execute_interactive(self) -> int:
        """대화형: 내보내기 옵션을 단계별로 입력"""
        out_path = input("내보낼 CSV 파일 경로 (예: export.csv): ").strip()
        if not out_path:
            print("[오류] 파일 경로는 필수입니다.")
            return 1

        print("\n범위를 선택하세요:")
        print("  1. 전체 내보내기")
        print("  2. 월별 내보내기")
        print("  3. 기간별 내보내기")
        choice = input("\n선택 (1-3): ").strip()

        opts = {'out': out_path}
        if choice == '2':
            month = input("월 (YYYY-MM): ").strip()
            if month:
                opts['month'] = month
        elif choice == '3':
            from_date = input("시작 날짜 (YYYY-MM-DD): ").strip()
            to_date = input("종료 날짜 (YYYY-MM-DD): ").strip()
            if from_date:
                opts['from'] = from_date
            if to_date:
                opts['to'] = to_date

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
