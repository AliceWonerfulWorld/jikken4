"""ヘルプ機能"""
from ui_components import print_box, print_header, Colors, print_info, print_separator


def show_help():
    """ヘルプメニューを表示"""
    while True:
        print()
        help_content = (
            f"{Colors.BOLD}1{Colors.ENDC}  各検索モードの使い方\n"
            f"{Colors.BOLD}2{Colors.ENDC}  キーボードショートカット\n"
            f"{Colors.BOLD}3{Colors.ENDC}  よくある質問（FAQ）\n"
            f"{Colors.BOLD}q{Colors.ENDC}  メニューに戻る"
        )
        print_box("ヘルプ", help_content, width=60)

        choice = input(f"\n{Colors.BOLD}選択してください (1-3, q): {Colors.ENDC}").strip()

        if choice == "1":
            show_search_guides()
        elif choice == "2":
            show_shortcuts()
        elif choice == "3":
            show_faq()
        elif choice.lower() == "q":
            break
        else:
            from ui_components import print_error
            print_error("1, 2, 3, q のいずれかを入力してください。")


def show_search_guides():
    """各検索モードの使い方を表示"""
    print()
    print_header("検索モードの使い方", width=70)

    guides = [
        ("キーワード検索", [
            "研究概要や研究課題名からキーワードで検索します",
            "AND検索: すべてのキーワードを含む研究を検索",
            "OR検索: いずれかのキーワードを含む研究を検索",
            "例: 「AI 機械学習」→ AND検索なら両方を含む、OR検索ならどちらかを含む"
        ]),
        ("類似度検索", [
            "文章の意味的な類似度で検索します",
            "自然な文章を入力できます",
            "TF-IDFとコサイン類似度を使用",
            "例: 「人工知能を使った画像認識の研究」"
        ]),
        ("教員名検索", [
            "教員名から研究を検索します",
            "部分一致で検索可能",
            "例: 「田中」→ 「田中太郎」「田中花子」などがヒット"
        ]),
        ("複合検索", [
            "教員名とキーワードを組み合わせて検索",
            "教員名とキーワードの両方の条件を満たす研究を検索",
            "教員名またはキーワードのどちらか一方だけでも検索可能"
        ])
    ]

    for title, items in guides:
        print(f"\n{Colors.BOLD}{Colors.WARNING}{title}{Colors.ENDC}")
        print_separator("─", 70, Colors.WARNING)
        for item in items:
            print(f"  • {item}")

    input(f"\n{Colors.INFO}Enterキーで戻る{Colors.ENDC}")


def show_shortcuts():
    """キーボードショートカットを表示"""
    print()
    print_header("キーボードショートカット", width=70)

    shortcuts = [
        ("q", "メニューに戻る / 検索をキャンセル"),
        ("Enter", "デフォルト操作を実行"),
        ("番号", "詳細表示（検索結果から）"),
        ("n", "次ページ（ページング時）"),
        ("p", "前ページ（ページング時）"),
        ("y", "エクスポートする（確認時）"),
        ("h", "ヘルプを表示")
    ]

    print()
    for key, desc in shortcuts:
        print(f"  {Colors.BOLD}{key:10}{Colors.ENDC} → {desc}")

    input(f"\n{Colors.INFO}Enterキーで戻る{Colors.ENDC}")


def show_faq():
    """よくある質問を表示"""
    print()
    print_header("よくある質問（FAQ）", width=70)

    faqs = [
        ("Q: 検索結果が多すぎます", [
            "A: 検索結果が10件を超える場合、自動的にページング表示されます。",
            "   また、より具体的なキーワードで検索すると結果を絞り込めます。"
        ]),
        ("Q: 検索結果を保存したい", [
            "A: 検索結果表示後にエクスポートオプションが表示されます。",
            "   CSV形式で保存できます。"
        ]),
        ("Q: 類似度検索とキーワード検索の違いは？", [
            "A: キーワード検索は文字列の完全一致や部分一致で検索します。",
            "   類似度検索は文章の意味的な類似度で検索するため、",
            "   より柔軟な検索が可能です。"
        ]),
        ("Q: 検索が遅い", [
            "A: 初回起動時は前処理に時間がかかりますが、",
            "   2回目以降はキャッシュが使用されるため高速です。"
        ])
    ]

    for q, answers in faqs:
        print(f"\n{Colors.BOLD}{q}{Colors.ENDC}")
        for answer in answers:
            print(f"  {answer}")

    input(f"\n{Colors.INFO}Enterキーで戻る{Colors.ENDC}")

