"""CSV 가져오기 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class ImportCommand(BaseCommand):
    """거래 가져오기 (CSV 파일)"""

    def execute_interactive(self) -> int:
        """대화형: CSV 파일 경로 입력"""
        from_path = input("가져올 CSV 파일 경로: ").strip()
        if not from_path:
            print("[오류] 파일 경로는 필수입니다.")
            return 1
        return self.execute(**{'from': from_path})

    @handle_exceptions
    def execute(self, **kwargs) -> int:
        """거래 가져오기 (CSV 파일)"""
        try:
            # -from <csv파일> 옵션 (필수)
            from_path = kwargs.get('from')
            if not from_path:
                print("[오류] -from <csv파일> 옵션이 필수입니다.")
                return 1

            # Service 계층에서 CSV 파일 가져오기 (부분 성공 허용)
            imported, skipped, error_report = self.service.import_transactions(from_path)

            # 처리 결과 출력
            print(f"[완료] {from_path} (imported={imported}, skipped={skipped})")

            # 깨진 행 리포트 출력
            if error_report:
                print(f"\n[리포트] 건너뛴 행 상세 ({len(error_report)}건):")
                for entry in error_report:
                    print(f"  행 {entry['line']}: id={entry['id']} → {entry['reason']}")

            return 0
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
