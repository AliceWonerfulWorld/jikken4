"""検索結果のソート機能"""
from ui_components import Colors, print_info


def sort_results(results, sort_key="default"):
    """検索結果をソート"""
    if not results:
        return results

    if sort_key == "teacher":
        return sorted(results, key=lambda x: x.get('teacher', ''))
    elif sort_key == "name":
        return sorted(results, key=lambda x: x.get('name', ''))
    elif sort_key == "similarity":
        return sorted(results, key=lambda x: x.get('similarity', 0), reverse=True)
    else:
        return results


def ask_sort(results):
    """ユーザーにソート方法を尋ねる"""
    if not results or len(results) <= 1:
        return results

    print()
    sort_options = (
        f"{Colors.BOLD}1{Colors.ENDC}  教員名順（あいうえお順）\n"
        f"{Colors.BOLD}2{Colors.ENDC}  研究課題名順（あいうえお順）\n"
    )
    
    if any("similarity" in r for r in results):
        sort_options += f"{Colors.BOLD}3{Colors.ENDC}  類似度順（高い順）\n"
    
    sort_options += f"{Colors.BOLD}n{Colors.ENDC}  ソートしない（現在の順序）\n"
    
    from ui_components import print_box
    print_box("検索結果のソート", sort_options, width=50)
    
    choice = input(f"{Colors.BOLD}選択してください: {Colors.ENDC}").strip().lower()
    
    if choice == "1":
        sorted_results = sort_results(results, "teacher")
        print_info("教員名順にソートしました。")
        return sorted_results
    elif choice == "2":
        sorted_results = sort_results(results, "name")
        print_info("研究課題名順にソートしました。")
        return sorted_results
    elif choice == "3" and any("similarity" in r for r in results):
        sorted_results = sort_results(results, "similarity")
        print_info("類似度順にソートしました。")
        return sorted_results
    else:
        return results

