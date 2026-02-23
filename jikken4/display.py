import re
from config import COLUMN_SUMMARY, COLUMN_NAME, COLUMN_TEACHER
from ui_components import Colors, print_card, print_separator, print_success, print_info


def display_single_detail(results, index):
    """指定されたインデックスの研究詳細を表示する関数"""
    if 0 <= index < len(results):
        res = results[index]
        
        # --- 詳細表示用のハイライト処理 ---
        if res.get('keywords'):
            highlight_pattern = re.compile(
                f"({'|'.join(re.escape(kw) for kw in res['keywords'])})",
                flags=re.IGNORECASE,
            )
            highlight_replacement = (
                f"{Colors.WARNING}{Colors.BOLD}\\1{Colors.ENDC}"
            )
            full_summary_highlighted = highlight_pattern.sub(
                highlight_replacement, res["summary_full"]
            )
        else:
            full_summary_highlighted = res["summary_full"]

        # --- 詳細の出力（カード形式） ---
        print()
        content_dict = {
            "教員名": res['teacher'],
            "研究課題名": res['name'],
        }
        if "similarity" in res:
            content_dict["類似度"] = f"{res['similarity'] * 100:.2f}%"
        
        print_card(f"研究詳細 [{index + 1}/{len(results)}]", content_dict)
        
        print(f"\n{Colors.BOLD}研究概要 (全文):{Colors.ENDC}")
        print_separator("─", 70, Colors.WARNING)
        print(full_summary_highlighted)
        print_separator("─", 70, Colors.WARNING)
        return True
    return False


def show_details(results):
    """検索結果の詳細を表示する関数"""
    while True:
        try:
            # 番号入力を促す
            print()
            choice = input(
                f"{Colors.BOLD}詳細を見たい研究の番号を入力してください ({Colors.WARNING}1{Colors.ENDC}〜{Colors.WARNING}{len(results)}{Colors.ENDC})\n"
                f"({Colors.BOLD}e{Colors.ENDC} エクスポート, {Colors.BOLD}q{Colors.ENDC} または {Colors.BOLD}Enterのみ{Colors.ENDC} で検索に戻る): "
            )

            # q または Enterのみ でループを抜ける
            if choice.lower() == "q" or not choice:
                break
            
            # e でエクスポート
            if choice.lower() == "e":
                from export import ask_export
                ask_export(results)
                continue

            index = int(choice) - 1  # ユーザー入力 (1始まり) をインデックス (0始まり) に変換

            if display_single_detail(results, index):
                # 詳細表示後、続けて他の操作ができるようにする
                print()
                next_choice = input(
                    f"{Colors.BOLD}続けて操作しますか？ ({Colors.BOLD}番号{Colors.ENDC} 他の詳細, {Colors.BOLD}e{Colors.ENDC} エクスポート, {Colors.BOLD}q{Colors.ENDC} または {Colors.BOLD}Enter{Colors.ENDC} で検索に戻る): "
                ).strip().lower()
                
                if next_choice == "q" or not next_choice:
                    break
                elif next_choice == "e":
                    from export import ask_export
                    ask_export(results)
                    break
                elif next_choice.isdigit():
                    idx = int(next_choice) - 1
                    if display_single_detail(results, idx):
                        continue
                    else:
                        from ui_components import print_error
                        print_error(f"1 から {len(results)} の間の番号を入力してください。")
                else:
                    break
            else:
                # 範囲外の番号が入力された場合
                from ui_components import print_error
                print_error(f"1 から {len(results)} の間の番号を入力してください。")

        except ValueError:
            # 数字以外が入力された場合 (q 以外)
            from ui_components import print_error
            print_error("番号または 'q' を入力してください。")

