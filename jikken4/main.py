import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from config import COLUMN_SUMMARY, COLUMN_NAME, COLUMN_TEACHER
from ui_components import Colors, print_box, print_header, print_separator, print_success, print_info, print_error
from japanese_processing import wakachigaki
from keyword_search import simple_keyword_search
from similarity_search import similarity_search
from teacher_search import teacher_search
from advanced_search import composite_search
from cache import load_cache, save_cache


def main():
    """メイン処理（プログラム実行時に呼ばれる）"""
    try:
        df_kaken = pd.read_csv("kaken_data.csv", encoding="utf-8")
    except FileNotFoundError:
        print_error("'kaken_data.csv'が見つかりません。")
        print_info("同じディレクトリに kaken_data.csv を配置してください。")
        exit()
    except Exception as e:
        print_error(f"データファイルの読み込みに失敗しました: {e}")
        exit()

    # データ品質チェックと統計情報の表示
    total_rows = len(df_kaken)
    missing_summary = df_kaken[COLUMN_SUMMARY].isna().sum()
    missing_name = df_kaken[COLUMN_NAME].isna().sum()
    missing_teacher = df_kaken[COLUMN_TEACHER].isna().sum()
    
    stats_content = (
        f"総データ件数: {total_rows}件\n"
        f"研究概要の欠損値: {missing_summary}件\n"
        f"研究課題名の欠損値: {missing_name}件\n"
        f"研究代表者の欠損値: {missing_teacher}件"
    )
    print_box("データ統計情報", stats_content)
    
    df_kaken[COLUMN_SUMMARY] = df_kaken[COLUMN_SUMMARY].fillna("")
    df_kaken[COLUMN_NAME] = df_kaken[COLUMN_NAME].fillna("")
    df_kaken[COLUMN_TEACHER] = df_kaken[COLUMN_TEACHER].fillna("")

    # キャッシュから前処理結果を読み込みを試みる
    vectorizer, tfidf_matrix = load_cache(df_kaken)

    if vectorizer is None or tfidf_matrix is None:
        # キャッシュがない、または無効な場合は前処理を実行
        print_info("研究概要のわかち書きとベクトル化（TF-IDF）を開始します。")
        print_info("データ量によって時間がかかる場合があります...")

        # 1. わかち書きの実行
        try:
            df_kaken["wakachi_summary"] = df_kaken[COLUMN_SUMMARY].apply(
                lambda x: wakachigaki(x) if x and str(x).strip() else ""
            )
        except Exception as e:
            print_error(f"わかち書き処理中にエラーが発生しました: {e}")
            print_info("MeCabが正しくインストールされているか確認してください。")
            exit()

        # 2. Tfidfベクトル化の実行
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(df_kaken["wakachi_summary"])

        print_success("ベクトル化が完了しました。")

        # キャッシュに保存
        save_cache(df_kaken, vectorizer, tfidf_matrix)

    while True:
        # メニュー表示
        print()
        menu_content = (
            f"{Colors.BOLD}1{Colors.ENDC}  キーワード検索（概要・課題名、AND/OR検索）\n"
            f"     {Colors.INFO}→ 研究概要や課題名からキーワードで検索{Colors.ENDC}\n\n"
            f"{Colors.BOLD}2{Colors.ENDC}  類似度検索\n"
            f"     {Colors.INFO}→ 文章の意味的な類似度で検索{Colors.ENDC}\n\n"
            f"{Colors.BOLD}3{Colors.ENDC}  教員名検索\n"
            f"     {Colors.INFO}→ 教員名から研究を検索{Colors.ENDC}\n\n"
            f"{Colors.BOLD}4{Colors.ENDC}  複合検索（教員名 + キーワード）\n"
            f"     {Colors.INFO}→ 教員名とキーワードを組み合わせて検索{Colors.ENDC}\n\n"
            f"{Colors.BOLD}h{Colors.ENDC}  ヘルプ\n"
            f"{Colors.BOLD}s{Colors.ENDC}  検索履歴\n"
            f"{Colors.BOLD}q{Colors.ENDC}  終了"
        )
        print_box("検索システム メニュー", menu_content, width=72)

        # プロンプトも色付け
        mode = input(
            f"\n{Colors.BOLD}実行するモードを選択してください (1-4, h, s, q): {Colors.ENDC}"
        ).strip()

        if mode == "1":
            simple_keyword_search(df_kaken)

        elif mode == "2":
            similarity_search(df_kaken, vectorizer, tfidf_matrix)

        elif mode == "3":
            teacher_search(df_kaken)

        elif mode == "4":
            composite_search(df_kaken)

        elif mode.lower() == "h":
            from help import show_help
            show_help()
            continue

        elif mode.lower() == "s":
            from history import search_history
            selected = search_history.show()
            if selected:
                # 検索履歴から再利用
                print_info(f"検索を再実行: [{selected['type']}] {selected['query']}")
                
                # 検索タイプに応じて適切な検索関数を呼び出す
                if selected['type'] == "キーワード検索":
                    # キーワード検索の再実行（AND/ORの選択が必要なため、通常の検索に誘導）
                    print_info("キーワード検索を開始します。")
                    simple_keyword_search(df_kaken)
                elif selected['type'] == "類似度検索":
                    # 類似度検索の再実行
                    keyword_input = selected['query']
                    from sklearn.metrics.pairwise import cosine_similarity
                    
                    keyword_wakachi = wakachigaki(keyword_input)
                    keyword_vector = vectorizer.transform([keyword_wakachi])
                    similarities = cosine_similarity(keyword_vector, tfidf_matrix)
                    sorted_indices = similarities[0].argsort()[::-1]
                    
                    results = []
                    input_keywords = keyword_input.split()
                    for i in sorted_indices[:10]:
                        if similarities[0][i] > 0.0:
                            summary_text = str(df_kaken.iloc[i][COLUMN_SUMMARY]) if pd.notna(df_kaken.iloc[i][COLUMN_SUMMARY]) else ""
                            name_text = str(df_kaken.iloc[i][COLUMN_NAME]) if pd.notna(df_kaken.iloc[i][COLUMN_NAME]) else ""
                            teacher_text = str(df_kaken.iloc[i][COLUMN_TEACHER]) if pd.notna(df_kaken.iloc[i][COLUMN_TEACHER]) else ""
                            if not summary_text.strip():
                                continue
                            results.append({
                                "index": i,
                                "similarity": similarities[0][i],
                                "teacher": teacher_text,
                                "name": name_text,
                                "summary": summary_text[:150].replace("\n", " ") + " ...",
                                "summary_full": summary_text,
                                "keywords": input_keywords,
                            })
                    
                    from result_display import display_search_results
                    print()
                    print_header("検索結果 (類似度順)", width=70)
                    display_search_results(results, "similarity")
                elif selected['type'] == "教員名検索":
                    # 教員名検索の再実行
                    teacher_input = selected['query']
                    # 一時的に検索を実行
                    results = []
                    for index, row in df_kaken.iterrows():
                        teacher_text = str(row[COLUMN_TEACHER]) if pd.notna(row[COLUMN_TEACHER]) else ""
                        if teacher_input.lower() in teacher_text.lower():
                            summary_text = str(row[COLUMN_SUMMARY]) if pd.notna(row[COLUMN_SUMMARY]) else ""
                            name_text = str(row[COLUMN_NAME]) if pd.notna(row[COLUMN_NAME]) else ""
                            results.append({
                                "teacher": teacher_text,
                                "name": name_text,
                                "summary_snippet": summary_text[:150].replace("\n", " ") + " ..." if summary_text else "（研究概要なし）",
                                "summary_full": summary_text,
                                "keywords": [teacher_input],
                            })
                    
                    from result_display import display_search_results
                    print()
                    print_header("検索結果", width=70)
                    display_search_results(results, "teacher")
                elif selected['type'] == "複合検索":
                    # 複合検索の再実行（クエリから教員名とキーワードを抽出する必要がある）
                    print_info("複合検索は手動で再実行してください。")
            continue

        elif mode.lower() == "q":
            print()
            print_box("", "システムを終了します。ありがとうございました！", width=50)
            break

        else:
            # エラーメッセージも色付け
            print_error("1, 2, 3, 4, h, s, q のいずれかを入力してください。")


# プログラムの開始点
if __name__ == "__main__":
    main()

