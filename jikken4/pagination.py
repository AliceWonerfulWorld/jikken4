from ui_components import Colors, print_card, print_separator, print_info, print_error


def paginate_results(results, page_size=10):
    """検索結果をページング表示する関数"""
    total_results = len(results)
    if total_results == 0:
        return

    total_pages = (total_results + page_size - 1) // page_size
    current_page = 1

    while True:
        start_idx = (current_page - 1) * page_size
        end_idx = min(start_idx + page_size, total_results)
        page_results = results[start_idx:end_idx]

        # ページ情報の表示
        print()
        from ui_components import print_header
        print_header(f"ページ {current_page} / {total_pages} (全{total_results}件中 {start_idx+1}-{end_idx}件を表示)", width=70)

        # 結果の表示（カード形式）
        for i, res in enumerate(page_results):
            global_idx = start_idx + i
            content_dict = {
                "教員名": res.get('teacher', 'N/A'),
                "研究課題名": res.get('name', 'N/A'),
            }
            if "similarity" in res:
                content_dict["類似度"] = f"{res['similarity'] * 100:.2f}%"
            
            snippet = res.get("summary_snippet", res.get("summary", "N/A"))
            if snippet and snippet != "N/A":
                content_dict["研究概要(抜粋)"] = snippet[:100] + "..." if len(snippet) > 100 else snippet
            
            print_card(f"検索結果 [{global_idx+1}/{total_results}]", content_dict)
            print()

        # ナビゲーション
        if total_pages > 1:
            nav_options = []
            if current_page < total_pages:
                nav_options.append(f"{Colors.BOLD}n{Colors.ENDC} 次ページ")
            if current_page > 1:
                nav_options.append(f"{Colors.BOLD}p{Colors.ENDC} 前ページ")
            nav_options.append(f"{Colors.BOLD}番号{Colors.ENDC} 詳細表示")
            nav_options.append(f"{Colors.BOLD}e{Colors.ENDC} エクスポート")
            nav_options.append(f"{Colors.BOLD}q{Colors.ENDC} 検索に戻る")
            
            print(f"{Colors.INFO}{' | '.join(nav_options)}{Colors.ENDC}")
            choice = input(f"\n{Colors.BOLD}操作を選択してください: {Colors.ENDC}").lower().strip()

            if choice == "q":
                break
            elif choice == "e":
                from export import ask_export
                ask_export(results)
                continue
            elif choice == "n" and current_page < total_pages:
                current_page += 1
            elif choice == "p" and current_page > 1:
                current_page -= 1
            elif choice.isdigit():
                idx = int(choice) - 1
                # ページ内のインデックスをチェック
                if 0 <= idx < len(page_results):
                    # グローバルインデックスに変換
                    global_idx = start_idx + idx
                    if 0 <= global_idx < total_results:
                        # 直接詳細を表示
                        from display import display_single_detail
                        if display_single_detail(results, global_idx):
                            # 詳細表示後、続けて操作できるようにする
                            print()
                            next_choice = input(
                                f"{Colors.BOLD}続けて操作しますか？ ({Colors.BOLD}番号{Colors.ENDC} 他の詳細, {Colors.BOLD}e{Colors.ENDC} エクスポート, {Colors.BOLD}q{Colors.ENDC} または {Colors.BOLD}Enter{Colors.ENDC} でページに戻る): "
                            ).strip().lower()
                            
                            if next_choice == "q" or not next_choice:
                                continue  # ページに戻る
                            elif next_choice == "e":
                                from export import ask_export
                                ask_export(results)
                                continue
                            elif next_choice.isdigit():
                                detail_idx = int(next_choice) - 1
                                if 0 <= detail_idx < total_results:
                                    display_single_detail(results, detail_idx)
                                    continue
                                else:
                                    print_error(f"1 から {total_results} の間の番号を入力してください。")
                                    continue
                            else:
                                continue
                        continue
                print_error(f"1 から {len(page_results)} の間の番号を入力してください。")
            else:
                print_error("無効な入力です。")
        else:
            # 1ページのみの場合は詳細表示を直接呼び出す
            from display import show_details
            show_details(results)
            break

