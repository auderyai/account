"""카테고리 관리 명령어"""
from typing import Optional
from .base_command import BaseCommand
from ...decorators import handle_exceptions


class CategoryCommand(BaseCommand):
    """카테고리 관리 (add/list/remove)"""

    def execute_interactive(self) -> int:
        """대화형: 서브 명령 선택 (오류 시 재입력)"""
        print("  1. 카테고리 추가")
        print("  2. 카테고리 목록")
        print("  3. 카테고리 삭제")
        choice = self._input_choice("\n선택 (1-3): ", range(1, 4))
        sub_map = {1: 'add', 2: 'list', 3: 'remove'}
        return self.execute(sub_command=sub_map[choice])

    @handle_exceptions
    def execute(self, sub_command: Optional[str] = None, **kwargs) -> int:
        """카테고리 관리 (add/list/remove)"""
        try:
            # 서브 명령어 확인
            if sub_command == 'add':
                # ===== 카테고리 추가 =====
                while True:
                    name = input("카테고리명: ").strip()
                    if not name:
                        print("[오류] 카테고리명은 필수입니다. 다시 입력하세요.")
                        continue
                    if self.service.repo.category_exists(name):
                        print(f"[오류] 이미 존재하는 카테고리입니다: {name}")
                        continue
                    break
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
                categories = self.service.get_categories()
                print(f"등록된 카테고리: {', '.join(categories)}")
                while True:
                    name = input("삭제할 카테고리명: ").strip()
                    if not name:
                        print("[오류] 카테고리명은 필수입니다. 다시 입력하세요.")
                        continue
                    if not self.service.repo.category_exists(name):
                        print(f"[오류] 존재하지 않는 카테고리입니다: {name}")
                        print(f"  사용 가능: {', '.join(categories)}")
                        continue
                    break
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
