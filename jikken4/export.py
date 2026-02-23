import pandas as pd
from datetime import datetime
from ui_components import Colors, print_box, print_success, print_error, print_info


def export_results(results, filename=None):
    """検索結果をCSVファイルにエクスポートする関数"""
    if not results:
        print_error("エクスポートする結果がありません。")
        return False

    # ファイル名が指定されていない場合は自動生成
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"search_results_{timestamp}.csv"

    # 結果をDataFrameに変換
    export_data = []
    for res in results:
        row = {
            "教員名": res.get("teacher", ""),
            "研究課題名": res.get("name", ""),
            "研究概要": res.get("summary_full", res.get("summary", "")),
        }
        # 類似度がある場合は追加
        if "similarity" in res:
            row["類似度"] = f"{res['similarity'] * 100:.2f}%"
        export_data.append(row)

    df_export = pd.DataFrame(export_data)

    try:
        # CSVファイルに保存
        df_export.to_csv(filename, index=False, encoding="utf-8-sig")
        print()
        export_info = f"ファイル名: {filename}\n件数: {len(results)}件"
        print_box("エクスポート完了", export_info, width=50)
        print_success(f"検索結果を {filename} に保存しました。")
        return True
    except Exception as e:
        print_error(f"エクスポートに失敗しました: {e}")
        return False


def ask_export(results):
    """ユーザーにエクスポートを確認する関数"""
    if not results:
        return

    print()
    export_options = (
        f"{Colors.BOLD}y{Colors.ENDC}  エクスポートする\n"
        f"{Colors.BOLD}n{Colors.ENDC}  スキップ"
    )
    print_box("検索結果のエクスポート", export_options, width=40)
    
    choice = input(f"{Colors.BOLD}選択してください: {Colors.ENDC}").strip().lower()

    if choice == "y":
        filename = input(
            f"{Colors.INFO}ファイル名を入力してください（Enterで自動生成）: {Colors.ENDC}"
        ).strip()
        if not filename:
            filename = None
        elif not filename.endswith(".csv"):
            filename += ".csv"
        export_results(results, filename)

