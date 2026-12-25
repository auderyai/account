"""백업 명령어"""
import shutil
from pathlib import Path
from datetime import datetime
from .base_command import BaseCommand


class BackupCommand(BaseCommand):
    """데이터 백업 (타임스탬프 포함)"""

    def execute_interactive(self) -> int:
        """대화형: 백업 실행"""
        return self.execute()

    def execute(self, **kwargs) -> int:
        """백업 실행 — data 폴더의 모든 파일을 타임스탬프 디렉토리로 복사"""
        try:
            data_dir = self.service.repo.data_dir
            if not data_dir.exists():
                print("[오류] 데이터 폴더가 존재하지 않습니다.")
                return 1

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = data_dir / 'backup' / timestamp
            backup_dir.mkdir(parents=True, exist_ok=True)

            files = ['budget.db', 'transactions.csv', 'categories.csv', 'budgets.csv']
            copied = 0
            for fname in files:
                src = data_dir / fname
                if src.exists():
                    shutil.copy2(src, backup_dir / fname)
                    copied += 1

            if copied == 0:
                print("[정보] 백업할 파일이 없습니다.")
                return 0

            print(f"\n[백업 완료]")
            print(f"  위치: {backup_dir}")
            print(f"  파일: {copied}개")
            for f in sorted(backup_dir.iterdir()):
                size = f.stat().st_size
                if size >= 1024:
                    print(f"    {f.name} ({size / 1024:.1f} KB)")
                else:
                    print(f"    {f.name} ({size} B)")

            return 0
        except Exception as e:
            print(f"[오류] 백업 실패: {str(e)}")
            return 1
