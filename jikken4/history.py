"""検索履歴機能"""
from ui_components import Colors, print_box, print_info, print_success
from datetime import datetime


class SearchHistory:
    """検索履歴を管理するクラス"""
    def __init__(self):
        self.history = []

    def add(self, search_type, query, result_count):
        """検索履歴を追加"""
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": search_type,
            "query": query,
            "result_count": result_count
        }
        self.history.append(entry)
        # 最新20件まで保持
        if len(self.history) > 20:
            self.history = self.history[-20:]

    def show(self):
        """検索履歴を表示"""
        if not self.history:
            print_info("検索履歴がありません。")
            return None

        print()
        history_content = ""
        for i, entry in enumerate(reversed(self.history[-10:]), 1):  # 最新10件を表示
            history_content += (
                f"{Colors.BOLD}{i}{Colors.ENDC}  [{entry['type']}] {entry['query']}\n"
                f"     {Colors.INFO}→ {entry['result_count']}件ヒット ({entry['timestamp']}){Colors.ENDC}\n\n"
            )
        
        print_box("検索履歴（最新10件）", history_content.rstrip(), width=70)
        
        choice = input(f"{Colors.BOLD}再利用する検索の番号を入力してください (Enterで戻る): {Colors.ENDC}").strip()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < min(10, len(self.history)):
                return self.history[-(idx + 1)]
        
        return None

    def clear(self):
        """検索履歴をクリア"""
        self.history = []
        print_success("検索履歴をクリアしました。")


# グローバルな検索履歴インスタンス
search_history = SearchHistory()

