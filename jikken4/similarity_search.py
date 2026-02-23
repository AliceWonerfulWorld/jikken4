import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from config import COLUMN_TEACHER, COLUMN_NAME, COLUMN_SUMMARY
from ui_components import Colors, print_error, print_info, print_header
from japanese_processing import wakachigaki


def similarity_search(df_kaken, vectorizer, tfidf_matrix):
    """類似度検索の関数"""
    while True:
        print()
        print_header("類似度検索", width=70)
        keyword_input = input(
            f"{Colors.BOLD}検索キーワード（文章も可）を入力してください\n"
            f"({Colors.BOLD}q{Colors.ENDC} でメニューに戻る): {Colors.ENDC}"
        )

        if keyword_input.lower() == "q":
            print_info("メニューに戻ります。")
            break  # 内部の while ループを抜ける

        if not keyword_input:
            print_error("キーワードが入力されていません。")
            continue

        # 1. 入力されたキーワードも「わかち書き」する
        keyword_wakachi = wakachigaki(keyword_input)

        # 2. わかち書きしたキーワードを「ベクトル化」する
        #    transform() を使う (fit_transform() ではない点に注意)
        try:
            keyword_vector = vectorizer.transform([keyword_wakachi])
        except Exception as e:
            print_error(f"入力キーワードのベクトル化に失敗しました: {e}")
            continue

        # 3. 類似度（コサイン類似度）を計算する
        #    入力ベクトル (1 x N) と 全研究の行列 (M x N) で計算
        similarities = cosine_similarity(keyword_vector, tfidf_matrix)

        # 4. 類似度が高い順にソートする
        #    similarities[0] に全研究との類似度リストが入っている
        #    .argsort() でインデックスを取得し、[::-1] で降順にする
        sorted_indices = similarities[0].argsort()[::-1]

        # 結果を保存
        results = []
        # 入力キーワードを単語に分割（ハイライト用）
        input_keywords = keyword_input.split()
        
        # 上位10件まで表示
        for i in sorted_indices[:10]:
            # 類似度が0より大きいものだけを結果に追加
            if similarities[0][i] > 0.0:
                # NaN値と空データの処理
                summary_text = str(df_kaken.iloc[i][COLUMN_SUMMARY]) if pd.notna(df_kaken.iloc[i][COLUMN_SUMMARY]) else ""
                name_text = str(df_kaken.iloc[i][COLUMN_NAME]) if pd.notna(df_kaken.iloc[i][COLUMN_NAME]) else ""
                teacher_text = str(df_kaken.iloc[i][COLUMN_TEACHER]) if pd.notna(df_kaken.iloc[i][COLUMN_TEACHER]) else ""
                
                # 空データの場合はスキップ
                if not summary_text.strip():
                    continue
                    
                results.append(
                    {
                        "index": i,
                        "similarity": similarities[0][i],
                        "teacher": teacher_text,
                        "name": name_text,
                        "summary": summary_text[:150].replace("\n", " ") + " ...",  # 一覧表示用
                        "summary_full": summary_text,  # 詳細表示用の概要全文
                        "keywords": input_keywords,  # 詳細表示時のハイライト用
                    }
                )

        # 検索履歴に追加
        from history import search_history
        search_history.add("類似度検索", keyword_input, len(results))

        # 出力処理
        from result_display import display_search_results
        print()
        print_header("検索結果 (類似度順)", width=70)
        display_search_results(results, "similarity")

        # この後、while True: に戻り、次の入力を待つ

