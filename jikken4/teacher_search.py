import pandas as pd
from config import COLUMN_TEACHER, COLUMN_NAME, COLUMN_SUMMARY
from ui_components import Colors, print_error, print_info, print_header


def teacher_search(df_kaken):
    """教員名検索の関数"""
    while True:
        print()
        print_header("教員名検索", width=70)
        teacher_input = input(
            f"{Colors.BOLD}教員名（部分一致可）を入力してください\n"
            f"({Colors.BOLD}q{Colors.ENDC} でメニューに戻る): {Colors.ENDC}"
        ).strip()

        if teacher_input.lower() == "q":
            print_info("メニューに戻ります。")
            break

        if not teacher_input:
            print_error("教員名が入力されていません。")
            continue

        teacher_input_lower = teacher_input.lower()
        results = []

        # ループ処理
        for index, row in df_kaken.iterrows():
            # NaN値と空データの処理
            teacher_text = str(row[COLUMN_TEACHER]) if pd.notna(row[COLUMN_TEACHER]) else ""
            name_text = str(row[COLUMN_NAME]) if pd.notna(row[COLUMN_NAME]) else ""
            summary_text = str(row[COLUMN_SUMMARY]) if pd.notna(row[COLUMN_SUMMARY]) else ""

            # 空文字列の場合はスキップ
            if not teacher_text.strip():
                continue

            teacher_lower = teacher_text.lower()

            # 教員名にキーワードが含まれているかチェック（部分一致）
            if teacher_input_lower in teacher_lower:
                # スニペット生成（研究概要の冒頭）
                snippet = summary_text[:150].replace("\n", " ") + " ..." if summary_text else "（研究概要なし）"

                results.append(
                    {
                        "teacher": teacher_text,
                        "name": name_text,
                        "summary_snippet": snippet,
                        "summary_full": summary_text,
                        "keywords": [teacher_input],  # 詳細表示時のハイライト用
                    }
                )

        # 検索履歴に追加
        from history import search_history
        search_history.add("教員名検索", teacher_input, len(results))

        # 出力処理
        from result_display import display_search_results
        print()
        print_header("検索結果", width=70)
        display_search_results(results, "teacher")

