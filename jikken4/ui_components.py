"""再利用可能なUIコンポーネントライブラリ"""
import re


def get_display_width(text):
    """表示幅を計算（全角文字は2文字分、カラーコードは除外）"""
    # カラーコードを除去
    text = re.sub(r'\033\[[0-9;]*m', '', str(text))
    width = 0
    for char in text:
        # 全角文字の判定（日本語、中国語、韓国語など）
        if ord(char) > 0x7F:
            width += 2
        else:
            width += 1
    return width


def get_text_without_colors(text):
    """カラーコードを除去したテキストを取得"""
    return re.sub(r'\033\[[0-9;]*m', '', str(text))


class Colors:
    """拡張カラーパレット"""
    WARNING = "\033[93m"  # 黄色
    FAIL = "\033[91m"  # 赤色
    SUCCESS = "\033[92m"  # 緑色
    INFO = "\033[94m"  # 青色
    CYAN = "\033[96m"  # シアン
    ENDC = "\033[0m"  # リセット
    BOLD = "\033[1m"  # 太字
    UNDERLINE = "\033[4m"  # 下線


def print_box(title, content="", width=70, style="double"):
    """ボックス形式でテキストを表示"""
    if style == "double":
        top_border = "╔" + "═" * (width - 2) + "╗"
        bottom_border = "╚" + "═" * (width - 2) + "╝"
        side = "║"
    else:
        top_border = "┌" + "─" * (width - 2) + "┐"
        bottom_border = "└" + "─" * (width - 2) + "┘"
        side = "│"

    print(f"{Colors.BOLD}{Colors.CYAN}{top_border}{Colors.ENDC}")
    if title:
        title_text = f"{Colors.BOLD}{title}{Colors.ENDC}"
        title_display_width = get_display_width(title)
        # 左側: side(1) + スペース(1) = 2文字、右側: スペース(1) + side(1) = 2文字
        padding = width - title_display_width - 4
        print(f"{Colors.CYAN}{side} {title_text}{' ' * padding} {side}{Colors.ENDC}")
        if content:
            print(f"{Colors.CYAN}{side}{'─' * (width - 2)}{side}{Colors.ENDC}")

    if content:
        for line in content.split("\n"):
            if line.strip():
                # カラーコードを除去してから折り返し
                line_clean = get_text_without_colors(line)
                wrapped_clean = wrap_text(line_clean, width - 4)
                
                for wline_clean in wrapped_clean:
                    # 元の行のカラーコードを保持（簡易版：最初のカラーコードを適用）
                    color_start = ""
                    color_end = Colors.ENDC
                    if re.search(r'\033\[[0-9;]*m', line):
                        # 最初のカラーコードを取得
                        first_color = re.search(r'\033\[[0-9;]*m', line)
                        if first_color:
                            color_start = first_color.group()
                    
                    wline = f"{color_start}{wline_clean}{color_end}"
                    wline_display_width = get_display_width(wline_clean)
                    # 左側: side(1) + スペース(1) = 2文字、右側: スペース(1) + side(1) = 2文字
                    padding = width - wline_display_width - 4
                    if padding < 0:
                        padding = 0
                    print(f"{Colors.CYAN}{side} {wline}{' ' * padding} {side}{Colors.ENDC}")
            else:
                print(f"{Colors.CYAN}{side}{' ' * (width - 2)}{side}{Colors.ENDC}")

    print(f"{Colors.BOLD}{Colors.CYAN}{bottom_border}{Colors.ENDC}")


def print_separator(char="─", width=70, color=None):
    """区切り線を表示"""
    if color is None:
        color = Colors.WARNING
    print(f"{color}{char * width}{Colors.ENDC}")


def print_header(text, width=70, align="center"):
    """ヘッダーを表示"""
    text_display_width = get_display_width(text)
    header_text = f"{Colors.BOLD}{Colors.WARNING}{text}{Colors.ENDC}"
    if align == "center":
        # 左側: │(1)、右側: │(1) = 合計2文字
        total_padding = width - text_display_width - 2
        left_padding = total_padding // 2
        right_padding = total_padding - left_padding
        header = f"{' ' * left_padding}{header_text}{' ' * right_padding}"
    else:
        # 左側: │(1)、右側: │(1) = 合計2文字
        padding = width - text_display_width - 2
        header = f"{header_text}{' ' * padding}"
    print(f"{Colors.WARNING}{'═' * width}{Colors.ENDC}")
    print(f"{Colors.WARNING}│{header}│{Colors.ENDC}")
    print(f"{Colors.WARNING}{'═' * width}{Colors.ENDC}")


def print_success(message):
    """成功メッセージを表示"""
    print(f"{Colors.SUCCESS}{Colors.BOLD}✓ {message}{Colors.ENDC}")


def print_error(message):
    """エラーメッセージを表示"""
    print(f"{Colors.FAIL}{Colors.BOLD}✗ {message}{Colors.ENDC}")


def print_info(message):
    """情報メッセージを表示"""
    print(f"{Colors.INFO}{Colors.BOLD}ℹ {message}{Colors.ENDC}")


def print_warning(message):
    """警告メッセージを表示"""
    print(f"{Colors.WARNING}{Colors.BOLD}⚠ {message}{Colors.ENDC}")


def wrap_text(text, max_width):
    """テキストを指定幅で折り返す（全角文字を考慮、カラーコードは除去済みを想定）"""
    words = text.split()
    lines = []
    current_line = ""
    current_width = 0

    for word in words:
        word_width = get_display_width(word)
        space_width = 1 if current_line else 0
        
        if current_width + space_width + word_width <= max_width:
            if current_line:
                current_line += " " + word
                current_width += space_width + word_width
            else:
                current_line = word
                current_width = word_width
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
            current_width = word_width

    if current_line:
        lines.append(current_line)

    return lines if lines else [""]


def print_table(headers, rows, max_width=70):
    """テーブル形式でデータを表示"""
    if not rows:
        return

    # 列幅を計算
    num_cols = len(headers)
    col_widths = [len(str(h)) for h in headers]

    for row in rows:
        for i, cell in enumerate(row[:num_cols]):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # テーブル幅を調整
    total_width = sum(col_widths) + (num_cols - 1) * 3 + 4
    if total_width > max_width:
        scale = (max_width - 4 - (num_cols - 1) * 3) / sum(col_widths)
        col_widths = [int(w * scale) for w in col_widths]

    # ヘッダーを表示
    header_line = "│"
    separator_line = "├"
    for i, header in enumerate(headers):
        header_str = str(header)[:col_widths[i]]
        header_line += f" {Colors.BOLD}{header_str}{Colors.ENDC}{' ' * (col_widths[i] - len(header_str))} │"
        separator_line += "─" * (col_widths[i] + 2) + "┼"
    separator_line = separator_line[:-1] + "┤"

    print(f"{Colors.CYAN}{'┌' + '─' * (len(header_line) - 2) + '┐'}{Colors.ENDC}")
    print(f"{Colors.CYAN}{header_line}{Colors.ENDC}")
    print(f"{Colors.CYAN}{separator_line}{Colors.ENDC}")

    # データ行を表示
    for row in rows:
        row_line = "│"
        for i, cell in enumerate(row[:num_cols]):
            cell_str = str(cell)[:col_widths[i]]
            row_line += f" {cell_str}{' ' * (col_widths[i] - len(cell_str))} │"
        print(f"{Colors.CYAN}{row_line}{Colors.ENDC}")

    print(f"{Colors.CYAN}{'└' + '─' * (len(header_line) - 2) + '┘'}{Colors.ENDC}")


def print_progress_bar(current, total, width=50, prefix="", suffix=""):
    """プログレスバーを表示"""
    if total == 0:
        return

    percent = current / total
    filled = int(width * percent)
    bar = "█" * filled + "░" * (width - filled)

    print(f"\r{prefix}[{Colors.SUCCESS}{bar}{Colors.ENDC}] {percent * 100:.1f}% {suffix}", end="", flush=True)
    if current >= total:
        print()  # 改行


def print_card(title, content_dict, width=70):
    """カード形式で情報を表示"""
    print(f"{Colors.WARNING}{'┌' + '─' * (width - 2) + '┐'}{Colors.ENDC}")
    
    # タイトル
    title_text = f"{Colors.BOLD}{Colors.WARNING}{title}{Colors.ENDC}"
    title_display_width = get_display_width(title)
    # 左側: │(1) + スペース(1) = 2文字、右側: スペース(1) + │(1) = 2文字
    padding = width - title_display_width - 4
    print(f"{Colors.WARNING}│ {title_text}{' ' * padding} │{Colors.ENDC}")
    print(f"{Colors.WARNING}{'├' + '─' * (width - 2) + '┤'}{Colors.ENDC}")
    
    # コンテンツ
    for key, value in content_dict.items():
        key_text = f"{Colors.BOLD}{key}:{Colors.ENDC}"
        value_str = str(value)
        # カラーコードを除去して幅を計算
        key_display_width = get_display_width(key)
        value_display_width = get_display_width(value_str)
        total_display_width = key_display_width + 1 + value_display_width  # +1はスペース
        
        # 左側: │(1) + スペース(1) = 2文字、右側: スペース(1) + │(1) = 2文字
        padding = width - total_display_width - 4
        if padding < 0:
            padding = 0
        
        line_text = f"{key_text} {value_str}"
        print(f"{Colors.WARNING}│ {line_text}{' ' * padding} │{Colors.ENDC}")
    
    print(f"{Colors.WARNING}{'└' + '─' * (width - 2) + '┘'}{Colors.ENDC}")

