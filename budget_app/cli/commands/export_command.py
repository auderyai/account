"""CSV 내보내기 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class ExportCommand(BaseCommand):
    """거래 내보내기 (CSV 파일)"""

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
