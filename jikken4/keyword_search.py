import re
import pandas as pd
from config import COLUMN_SUMMARY, COLUMN_NAME, COLUMN_TEACHER, SNIPPET_RADIUS
from ui_components import Colors, print_error, print_info, print_header


def simple_keyword_search(df_kaken):
    """キーワード検索（AND/OR検索）の関数"""
    while True:
        # 検索モードの選択
        print()
        print_header("キーワード検索", width=70)
        from ui_components import print_box
        mode_content = (
            f"{Colors.BOLD}1{Colors.ENDC}  AND検索（すべてのキーワードを含む）\n"
            f"{Colors.BOLD}2{Colors.ENDC}  OR検索（いずれかのキーワードを含む）"
        )
        print_box("検索モードを選択", mode_content, width=50)
        mode_input = input(
            f"{Colors.BOLD}選択してください ({Colors.BOLD}q{Colors.ENDC} でメニューに戻る): {Colors.ENDC}"
        ).strip()
        
        if mode_input.lower() == "q":
            print_info("メニューに戻ります。")
            break
            
        if mode_input not in ["1", "2"]:
            print_error("1 または 2 を入力してください。")
            continue
            
        search_mode = "AND" if mode_input == "1" else "OR"
        
        # キーワード入力
        keyword_input = input(
            f"{Colors.BOLD}検索キーワードをスペース区切りで入力してください ({search_mode}検索)\n"
            f"({Colors.BOLD}q{Colors.ENDC} で検索モード選択に戻る): {Colors.ENDC}"
        ).strip()

        # 終了コマンド (q または 空入力)
        if keyword_input.lower() == "q":
            continue  # 検索モード選択に戻る

        # 空入力の場合はエラーとし、ループを続ける
        if not keyword_input:
            print_error("キーワードが入力されていません。")
            continue  # while True: ループの先頭に戻る

        # キーワードリストを作成
        keywords = keyword_input.split()  # スペースで分割
        keywords_lower = [kw.lower() for kw in keywords]  # 検索比較用 (小文字)

        # ハイライト用の正規表現パターンを作成
        # (キーワード1|キーワード2|...) というパターンを大文字小文字無視で作成
        highlight_pattern = re.compile(
            f"({'|'.join(re.escape(kw) for kw in keywords)})", flags=re.IGNORECASE
        )
        # 置換後の文字列 (\1 はマッチした文字列そのもの)
        highlight_replacement = f"{Colors.WARNING}{Colors.BOLD}\\1{Colors.ENDC}"

        # 結果を保存 (検索のたびにリセット)
        results = []

        # ループ処理
        for index, row in df_kaken.iterrows():
            # NaN値と空データの処理
            search_text = str(row[COLUMN_SUMMARY]) if pd.notna(row[COLUMN_SUMMARY]) else ""
            name_text = str(row[COLUMN_NAME]) if pd.notna(row[COLUMN_NAME]) else ""
            teacher_text = str(row[COLUMN_TEACHER]) if pd.notna(row[COLUMN_TEACHER]) else ""
            
            # 空文字列の場合はスキップ
            if not search_text.strip() and not name_text.strip():
                continue
                
            summary_lower = search_text.lower()
            name_lower = name_text.lower()

            # 検索モードに応じた判定
            if search_mode == "AND":
                # AND検索: すべてのキーワードが含まれている
                matches = all(kw in summary_lower or kw in name_lower for kw in keywords_lower)
            else:
                # OR検索: いずれかのキーワードが含まれている
                matches = any(kw in summary_lower or kw in name_lower for kw in keywords_lower)
                
            if matches:

                snippet = ""
                first_kw_lower = keywords_lower[0]  # 最初のキーワード

                # 概要(summary)にヒットした場合、スニペットを生成
                if first_kw_lower in summary_lower:
                    keyword_index = summary_lower.find(first_kw_lower)
                    start = max(0, keyword_index - SNIPPET_RADIUS)
                    end = min(
                        len(search_text),
                        keyword_index + len(keywords[0]) + SNIPPET_RADIUS,
                    )
                    snippet = search_text[start:end]

                    if start > 0:
                        snippet = "... " + snippet
                    if end < len(search_text):
                        snippet = snippet + " ..."
                else:
                    snippet = f"（研究課題名にヒット: {name_text}）"

                # ハイライト処理を正規表現 (re.sub) に変更
                snippet = highlight_pattern.sub(highlight_replacement, snippet)

                results.append(
                    {
                        "teacher": teacher_text,
                        "name": name_text,
                        "summary_snippet": snippet,  # ← 一覧表示用のスニペット
                        "summary_full": search_text,  # ← 詳細表示用の概要全文
                        "keywords": keywords,  # ← 詳細表示時のハイライト用
                    }
                )

        # 検索履歴に追加
        from history import search_history
        search_history.add("キーワード検索", keyword_input, len(results))

        # 出力処理
        from result_display import display_search_results
        print()
        print_header("検索結果", width=70)
        display_search_results(results, "keyword")

