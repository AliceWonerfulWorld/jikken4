import re
import pandas as pd
from config import COLUMN_SUMMARY, COLUMN_NAME, COLUMN_TEACHER, SNIPPET_RADIUS
from ui_components import Colors, print_error, print_info, print_header


def composite_search(df_kaken):
    """複合検索（教員名 + キーワード）の関数"""
    while True:
        print()
        print_header("複合検索（教員名 + キーワード）", width=70)
        
        # 教員名の入力
        teacher_input = input(
            f"{Colors.BOLD}教員名（部分一致可、空欄可）を入力してください\n"
            f"({Colors.BOLD}q{Colors.ENDC} でメニューに戻る): {Colors.ENDC}"
        ).strip()

        if teacher_input.lower() == "q":
            print_info("メニューに戻ります。")
            break

        # キーワードの入力
        keyword_input = input(
            f"{Colors.BOLD}検索キーワードをスペース区切りで入力してください\n"
            f"({Colors.BOLD}q{Colors.ENDC} で検索をキャンセル): {Colors.ENDC}"
        ).strip()

        if keyword_input.lower() == "q":
            continue

        # 両方とも空の場合はエラー
        if not teacher_input.strip() and not keyword_input.strip():
            print_error("教員名またはキーワードのいずれかを入力してください。")
            continue

        teacher_input_lower = teacher_input.lower() if teacher_input.strip() else None
        keywords = keyword_input.split() if keyword_input.strip() else []
        keywords_lower = [kw.lower() for kw in keywords]

        # ハイライト用の正規表現パターンを作成
        all_keywords = keywords.copy()
        if teacher_input.strip():
            all_keywords.append(teacher_input)
        
        if all_keywords:
            highlight_pattern = re.compile(
                f"({'|'.join(re.escape(kw) for kw in all_keywords)})", flags=re.IGNORECASE
            )
            highlight_replacement = f"{Colors.WARNING}{Colors.BOLD}\\1{Colors.ENDC}"
        else:
            highlight_pattern = None
            highlight_replacement = None

        results = []

        # ループ処理
        for index, row in df_kaken.iterrows():
            # NaN値と空データの処理
            search_text = str(row[COLUMN_SUMMARY]) if pd.notna(row[COLUMN_SUMMARY]) else ""
            name_text = str(row[COLUMN_NAME]) if pd.notna(row[COLUMN_NAME]) else ""
            teacher_text = str(row[COLUMN_TEACHER]) if pd.notna(row[COLUMN_TEACHER]) else ""

            # 空文字列の場合はスキップ
            if not search_text.strip() and not name_text.strip() and not teacher_text.strip():
                continue

            summary_lower = search_text.lower()
            name_lower = name_text.lower()
            teacher_lower = teacher_text.lower()

            # 教員名のチェック
            teacher_match = True
            if teacher_input_lower:
                teacher_match = teacher_input_lower in teacher_lower

            # キーワードのチェック（AND検索）
            keyword_match = True
            if keywords_lower:
                keyword_match = all(
                    kw in summary_lower or kw in name_lower for kw in keywords_lower
                )

            # 両方の条件を満たす場合
            if teacher_match and keyword_match:
                snippet = ""
                first_kw_lower = keywords_lower[0] if keywords_lower else None

                # 概要(summary)にヒットした場合、スニペットを生成
                if first_kw_lower and first_kw_lower in summary_lower:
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
                elif search_text:
                    snippet = search_text[:150].replace("\n", " ") + " ..."
                else:
                    snippet = f"（研究課題名にヒット: {name_text}）"

                # ハイライト処理
                if highlight_pattern:
                    snippet = highlight_pattern.sub(highlight_replacement, snippet)

                results.append(
                    {
                        "teacher": teacher_text,
                        "name": name_text,
                        "summary_snippet": snippet,
                        "summary_full": search_text,
                        "keywords": all_keywords,  # 詳細表示時のハイライト用
                    }
                )

        # 検索履歴に追加
        from history import search_history
        query_str = f"教員名: {teacher_input}, キーワード: {keyword_input}"
        search_history.add("複合検索", query_str, len(results))

        # 出力処理
        from result_display import display_search_results
        print()
        print_header("検索結果", width=70)
        display_search_results(results, "composite")

