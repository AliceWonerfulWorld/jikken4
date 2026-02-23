"""検索結果表示の統一関数"""
from ui_components import Colors, print_card, print_separator, print_info, print_success
from display import show_details
from pagination import paginate_results
from export import ask_export
from sorting import ask_sort


def display_search_results(results, search_type="keyword"):
    """検索結果を表示し、ページング・エクスポート・詳細表示を統合"""
    if not results:
        from ui_components import print_warning
        print_warning("一致する研究が見つかりませんでした。")
        return

    total = len(results)
    print_success(f"{total}件ヒットしました。")

    # ソートオプション
    results = ask_sort(results)

    # 10件を超える場合はページング、それ以下は全件表示
    if total > 10:
        print_info("検索結果が10件を超えているため、ページング表示します。")
        paginate_results(results)
    else:
        # 10件以下の場合は全件表示
        print()
        for i, res in enumerate(results):
            content_dict = {
                "教員名": res.get('teacher', 'N/A'),
                "研究課題名": res.get('name', 'N/A'),
            }
            if "similarity" in res:
                content_dict["類似度"] = f"{res['similarity'] * 100:.2f}%"
            
            snippet = res.get("summary_snippet", res.get("summary", "N/A"))
            if snippet and snippet != "N/A":
                content_dict["研究概要(抜粋)"] = snippet[:100] + "..." if len(snippet) > 100 else snippet
            
            print_card(f"検索結果 [{i+1}/{total}]", content_dict)
            print()

        # 詳細表示（エクスポートオプションは詳細表示内で選択可能）
        show_details(results)

