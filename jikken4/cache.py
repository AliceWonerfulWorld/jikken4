import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from ui_components import Colors, print_success, print_warning, print_error
from config import COLUMN_SUMMARY


CACHE_DIR = "cache"
WAKACHI_CACHE_FILE = os.path.join(CACHE_DIR, "wakachi_cache.pkl")
TFIDF_CACHE_FILE = os.path.join(CACHE_DIR, "tfidf_cache.pkl")
VECTORIZER_CACHE_FILE = os.path.join(CACHE_DIR, "vectorizer_cache.pkl")
DATA_HASH_FILE = os.path.join(CACHE_DIR, "data_hash.pkl")


def get_data_hash(df):
    """データフレームのハッシュ値を計算（データが変更されたかチェック用）"""
    import hashlib
    data_str = str(df[COLUMN_SUMMARY].values.tolist())
    return hashlib.md5(data_str.encode()).hexdigest()


def save_cache(df, vectorizer, tfidf_matrix):
    """前処理結果をキャッシュに保存"""
    try:
        # キャッシュディレクトリの作成
        os.makedirs(CACHE_DIR, exist_ok=True)

        # データハッシュの保存
        data_hash = get_data_hash(df)
        with open(DATA_HASH_FILE, "wb") as f:
            pickle.dump(data_hash, f)

        # わかち書き結果の保存
        if "wakachi_summary" in df.columns:
            with open(WAKACHI_CACHE_FILE, "wb") as f:
                pickle.dump(df["wakachi_summary"].values, f)

        # TF-IDF行列とベクトライザーの保存
        with open(TFIDF_CACHE_FILE, "wb") as f:
            pickle.dump(tfidf_matrix, f)

        with open(VECTORIZER_CACHE_FILE, "wb") as f:
            pickle.dump(vectorizer, f)

        print_success("キャッシュを保存しました。")
        return True
    except Exception as e:
        print_warning(f"キャッシュの保存に失敗しました: {e}")
        return False


def load_cache(df):
    """キャッシュから前処理結果を読み込み"""
    try:
        # キャッシュファイルの存在確認
        if not all(
            os.path.exists(f)
            for f in [DATA_HASH_FILE, WAKACHI_CACHE_FILE, TFIDF_CACHE_FILE, VECTORIZER_CACHE_FILE]
        ):
            return None, None

        # データハッシュの確認
        with open(DATA_HASH_FILE, "rb") as f:
            cached_hash = pickle.load(f)

        current_hash = get_data_hash(df)
        if cached_hash != current_hash:
            print_warning("データが変更されているため、キャッシュを無効化します。")
            return None, None

        # わかち書き結果の読み込み
        with open(WAKACHI_CACHE_FILE, "rb") as f:
            wakachi_values = pickle.load(f)
        df["wakachi_summary"] = wakachi_values

        # TF-IDF行列とベクトライザーの読み込み
        with open(TFIDF_CACHE_FILE, "rb") as f:
            tfidf_matrix = pickle.load(f)

        with open(VECTORIZER_CACHE_FILE, "rb") as f:
            vectorizer = pickle.load(f)

        print_success("キャッシュから前処理結果を読み込みました。")
        return vectorizer, tfidf_matrix

    except Exception as e:
        print_warning(f"キャッシュの読み込みに失敗しました: {e}")
        return None, None


def clear_cache():
    """キャッシュをクリア"""
    try:
        cache_files = [
            WAKACHI_CACHE_FILE,
            TFIDF_CACHE_FILE,
            VECTORIZER_CACHE_FILE,
            DATA_HASH_FILE,
        ]
        for file in cache_files:
            if os.path.exists(file):
                os.remove(file)
        print_success("キャッシュをクリアしました。")
        return True
    except Exception as e:
        print_error(f"キャッシュのクリアに失敗しました: {e}")
        return False

