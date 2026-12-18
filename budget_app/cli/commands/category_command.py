"""카테고리 관리 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class CategoryCommand(BaseCommand):
    """카테고리 관리 (add/list/remove)"""

    @handle_exceptions
    def execute(self, sub_command: Optional[str] = None, **kwargs) -> int:
        """카테고리 관리 (add/list/remove)"""
        try:
            # 서브 명령어 확인
            if sub_command == 'add':
                # ===== 카테고리 추가 =====
                name = input("카테고리명: ").strip()
                self.service.add_category(name)
                print(f"[저장 완료] category={name}")
                return 0

            elif sub_command == 'list':
                # ===== 카테고리 목록 조회 =====
                categories = self.service.get_categories()
                print("\n등록된 카테고리:")
                for cat in categories:
                    print(f"- {cat}")
                return 0

            elif sub_command == 'remove':
                # ===== 카테고리 삭제 =====
                name = input("삭제할 카테고리명: ").strip()
                self.service.delete_category(name)
                print(f"[삭제 완료] {name}")
                return 0
            else:
                # 지원하지 않는 서브 명령어
                print("[오류] 'category add/list/remove' 형식으로 사용하세요.")
                return 1
        except Exception as e:
            print(f"[오류] {str(e)}")
            return 1
