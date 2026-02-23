import MeCab
import unidic_lite
from ui_components import Colors, print_error


# --- MeCab (わかち書き) の準備 ---
try:
    tagger = MeCab.Tagger()
except RuntimeError as e:
    print_error("MeCabの初期化に失敗しました。")
    print_error("MeCabまたは辞書(unidic-lite)が正しくインストールされていない可能性があります。")
    print_error(f"詳細: {e}")
    exit()


def wakachigaki(text):
    """テキストをわかち書きする関数"""
    words = []
    node = tagger.parseToNode(str(text))
    while node:
        if node.feature.split(",")[0] not in ["BOS/EOS"]:
            words.append(node.surface)
        node = node.next

    return " ".join(words)

