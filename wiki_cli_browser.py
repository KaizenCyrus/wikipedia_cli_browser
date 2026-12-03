import requests
import json
import re
import unicodedata
from copy import deepcopy
from bs4 import BeautifulSoup
from urllib.parse import quote

api_url = 'https://en.wikipedia.org/w/api.php'
custom_headers = {
    "User-Agent": 'MyLearningScript'
}

""" For getting the top 5 search results """
SEARCH_PARAMS = {
    "action": "query",
    "format": "json",
    "generator": "search",
    "gsrlimit": 5,
    "prop": "pageprops"
}

""" For getting the entire wikitext """
WIKITEXT_PARAMS = {
    "action": "parse",
    "format": "json",
    "prop": "wikitext"
}

""" For checking if an article is a disambiguation page or not """
PAGE_META_PARAMS = {
    "action": "query",
    "format": "json",
    "prop": "pageprops",
    "redirects": 1
}


def is_number(value):
    try:
        float(value)
        return True
    except ValueError:
        return False

def filename_friendly(text: str):
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '_', text)
    text = text.strip('_')
    return text

def resolve_search_target(search_term: str, search_result_json: dict) -> tuple | None:
    def is_disamb_page(page: dict) -> str | None:
        if "pageprops" in page and "disambiguation" in page["pageprops"]:
            return page['title']
        return None

    disamb_page_title = ""

    if "query" not in search_result_json:
        return None
    pages = deepcopy(search_result_json["query"]["pages"])

    # DEBUG
    print(json.dumps(pages, indent=4))

    i = 1
    for page in pages:
        if i == 1:
            top_result = pages[page]['title']
        if is_disamb_page(pages[page]):
            disamb_page_title = pages[page]['title']
        if search_term == pages[page]['title']:
            if is_disamb_page(pages[page]):
                return ("DISAMB", search_term)
            return ("ARTICLE", search_term)
        i += 1
    if disamb_page_title:
        return ("DISAMB", disamb_page_title)
    return ("ARTICLE", top_result)

def clean_wikitext(wikitext: str) -> str:
    # Remove <ref>...</ref> elements
    wikitext_clean = re.sub(r'<ref\b[^>]*>.*?</ref>', '', wikitext, flags=re.DOTALL | re.IGNORECASE)

    # Remove self-closing <ref /> elements
    wikitext_clean = re.sub(r'<ref\b[^>]*/\s*>', '', wikitext_clean, flags=re.IGNORECASE)

    # Remove <gallery>...</gallery> elements
    wikitext_clean = re.sub(r'<gallery\b[^>]*>.*?</gallery>', '', wikitext_clean, flags=re.DOTALL | re.IGNORECASE)

    return wikitext_clean

def build_selection_tree(wikitext: str) -> dict:
    """Translates parsed Wikitext lines into the nested selection_tree."""

    def parse_line(line: str, in_top_section: bool = False) -> tuple[str, int, str, str] | None:
        """
        Parses a line of Wikitext into (node_type, level, display_text, article_name).
        Returns None for lines that should be excluded from selection_tree.
        """

        def extract_text_and_article(raw_text: str) -> tuple[str, str]:
            """
            Extracts the target article name (left of pipe) and builds clean
            display text (retaining right of pipe and stripping Wikitext markup).
            """
            link_match = re.search(r"\[\[([^|\]]+)(?:\|([^\]]+))?\]\]", raw_text)
            article_name = link_match.group(1).strip() if link_match else ""
            if article_name.startswith(":"):
                article_name = article_name.lstrip(":")

            display_text = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", raw_text)
            display_text = display_text.replace("[[", "").replace("]]", "")

            display_text = display_text.replace("'''", "").replace("''", "").strip()

            return display_text, article_name

        line = line.strip()
        if not line:
            return None

        # 1. Headings (e.g., ==Places==, ===Music===)
        if line.startswith("=") and line.endswith("="):
            level = len(line) - len(line.lstrip("="))
            display_text = line.strip("= ").strip()
            return ("heading", level, display_text, "")

        # 2. Bullet points (e.g., * [[Baseball (ball)]], ** [[Ball (baseball statistics)]])
        if line.startswith("*"):
            if "{{" in line and "}}" in line:
                return None

            level = len(line) - len(line.lstrip("*"))
            raw_text = line.lstrip("* ").strip()
            display_text, article_name = extract_text_and_article(raw_text)
            return ("bullet", level, display_text, article_name)

        if in_top_section and "[[" in line and "]]" in line:
            display_text, article_name = extract_text_and_article(line)
            return ("top_item", 1, display_text, article_name)

        return None
    
    _selection_tree = {}

    heading_stack = [(0, _selection_tree)]
    bullet_stack = []
    in_top_section = False

    for raw_line in wikitext.splitlines():
        stripped = raw_line.strip()

        if re.match(r"^\{\{\s*wiktionary\b.*?\}\}$", stripped, re.IGNORECASE):
            in_top_section = True
            continue

        if re.match(r"^\{\{\s*toc\s*right\s*\}\}$", stripped, re.IGNORECASE):
            in_top_section = False
            continue

        parsed = parse_line(stripped, in_top_section=in_top_section)
        if not parsed:
            continue

        node_type, level, display_text, article_name = parsed

        if node_type == "heading" and in_top_section:
            in_top_section = False

        new_node = {
            "article_name": article_name,
            "subitems": {},
        }

        if node_type == "top_item":
            if "top" not in _selection_tree:
                _selection_tree["top"] = {
                    "article_name": "",
                    "subitems": {},
                }
            _selection_tree["top"]["subitems"][display_text] = new_node

        elif node_type == "heading":
            while heading_stack[-1][0] >= level:
                heading_stack.pop()

            parent_subitems = heading_stack[-1][1]
            parent_subitems[display_text] = new_node

            heading_stack.append((level, new_node["subitems"]))
            bullet_stack.clear()

        elif node_type == "bullet":
            while bullet_stack and bullet_stack[-1][0] >= level:
                bullet_stack.pop()

            if bullet_stack:
                parent_subitems = bullet_stack[-1][1]
            else:
                parent_subitems = heading_stack[-1][1]

            parent_subitems[display_text] = new_node
            bullet_stack.append((level, new_node["subitems"]))

    return _selection_tree

def build_selection_list(_selection_tree, _selection_list=None) -> list:
    if _selection_list is None:
        _selection_list = []

    for _, details in _selection_tree.items():
        if details["article_name"]:
            _selection_list.append(details["article_name"])
        if details["subitems"]:
            build_selection_list(details["subitems"], _selection_list)

    return _selection_list

def display_selection_screen(_selection_tree, _selection_list, depth=0, id=None, num_of_digits_of_max_id=None):
    if not _selection_tree or not _selection_list:
        print("Error")
        return None

    if id is None:
        id = [1]
    
    if num_of_digits_of_max_id is None:
        num_of_digits_of_max_id = len(str(len(_selection_list)))
    
    for key, details in _selection_tree.items():
        article_name, subitems = details.values()
        formatted_id = f"[{id[0]:>{num_of_digits_of_max_id}}]"

        # Heading or subheading
        if not article_name:
            if depth == 0:
                print(f"=== {key} ===")
            else:
                print(f"{"  " * depth}{key}:")
        # Selectable item
        else:
            print(f"{"  " * depth}{formatted_id} {key}")
            id[0] += 1
        
        if subitems:
            display_selection_screen(subitems, _selection_list, depth+1, id, num_of_digits_of_max_id)

def main():
    exit = False
    back = False
    while True:
        user_article_search = input("Enter the Wikipedia page title (case sensitive): ")
        if user_article_search.strip() == "":
            break

        history_stack = []

        SEARCH_PARAMS["gsrsearch"] = user_article_search
        query_response = requests.get(api_url, headers=custom_headers, params=SEARCH_PARAMS)

        if query_response.status_code == 200:
            print("Searching...")
            query_json = json.loads(query_response.text)
            query_result = resolve_search_target(user_article_search, query_json)

            # DEBUG
            print(query_result)

            if not query_result:
                print("Something went wrong")
                continue

            match query_result[0]:
                case "DISAMB":
                    print(f"Disambiguation page found: {query_result[1]}")
                    history_stack.append(query_result)
                case "ARTICLE":
                    history_stack.append(query_result)
        else:
            print(f'Something went wrong: {query_response.status_code}')
            continue

        while history_stack:
            current_screen = history_stack[-1]

            # DEBUG
            screen_type, screen_title = current_screen
            print(history_stack, current_screen)

            match screen_type:
                case "DISAMB":
                    WIKITEXT_PARAMS["page"] = screen_title
                    disamb_response = requests.get(api_url, headers=custom_headers, params=WIKITEXT_PARAMS)
                    disamb_json = json.loads(disamb_response.text)
                    disamb_wikitext = disamb_json["parse"]["wikitext"]["*"]
                    wikitext_clean = clean_wikitext(disamb_wikitext)
                    selection_tree = build_selection_tree(wikitext_clean)
                    selection_list = build_selection_list(selection_tree)
                    num_of_selections = len(selection_list)
                    display_selection_screen(selection_tree, selection_list)
                    print()

                    while True:
                        # Ask user to choose from selection screen
                        disamb_page_article_selection = input("Enter the appropriate number to choose an article: ")

                        if disamb_page_article_selection.strip() == "":
                            exit = True
                            break

                        elif query_result and disamb_page_article_selection.strip() == '__save__':
                            article_filename = filename_friendly(query_result) + ".txt"
                            with open(f'downloaded_article/{article_filename}', 'w', encoding='utf-8') as file:
                                file.write(wikitext_clean)
                            print(f"{article_filename} created!")
                            continue

                        if disamb_page_article_selection.strip().lower() == "_back":
                            history_stack.pop()
                            if len(history_stack) == 0:
                                print("Starting from the beginning...")
                            else:
                                print(f"Returning to {history_stack[-1]}")
                            back = True
                            break
                        
                        if not is_number(disamb_page_article_selection):
                            print("User input is not valid!")
                            continue

                        disamb_page_article_selection = int(disamb_page_article_selection)
                                            
                        if disamb_page_article_selection < 1 or num_of_selections <= disamb_page_article_selection:
                            print(f"{disamb_page_article_selection} is out of bound! Only enter from 1 to {num_of_selections}.")
                            continue

                        break

                    if back:
                        continue
                    if exit:
                        history_stack = []
                        print("History emptied")
                        break

                    selected_from_list = selection_list[disamb_page_article_selection-1]
                    print(f"Chosen number is {disamb_page_article_selection}: {selected_from_list}")

                    PAGE_META_PARAMS["titles"] = selected_from_list
                    selection_response = requests.get(api_url, headers=custom_headers, params=PAGE_META_PARAMS)
                    selection_json = json.loads(selection_response.text)
                    selection_search_result = resolve_search_target(selected_from_list, selection_json)

                    # DEBUG
                    print(query_result)

                    if selection_search_result:
                        history_stack.append(selection_search_result)
                    else:
                        print("Something went wrong")

                case "ARTICLE":
                    WIKITEXT_PARAMS["page"] = screen_title
                    article_response = requests.get(api_url, headers=custom_headers, params=WIKITEXT_PARAMS)
            
                    if article_response.status_code == 200:
                        json_data = json.loads(article_response.text)
                        article_title = json_data["parse"]["title"]
                        print(f"ARTICLE TITLE: {article_title}")
                        wikitext = json_data["parse"]["wikitext"]["*"]
                        wikitext_clean = clean_wikitext(wikitext)
                        print(wikitext_clean, end="\n\n")
                    else:
                        print(f'Something went wrong: {article_response.status_code}')
                        continue

                    user_article_search = input("Enter the Wikipedia page title (case sensitive): ")
                    if user_article_search.strip() == "":
                        break
                    elif article_title and user_article_search.strip() == '__save__':
                        article_filename = filename_friendly(article_title) + ".txt"
                        with open(f'downloaded_article/{article_filename}', 'w', encoding='utf-8') as file:
                            file.write(wikitext_clean)
                        print(f"{article_filename} created!")
                    elif user_article_search.strip().lower() == "_back":
                        history_stack.pop()
                        print(f"Returning to {history_stack[-1]}")
                        continue

                    SEARCH_PARAMS["gsrsearch"] = user_article_search
                    query_response = requests.get(api_url, headers=custom_headers, params=SEARCH_PARAMS)
            
                    if query_response.status_code == 200:
                        print("Searching...")
                        query_json = json.loads(query_response.text)
                        query_result = resolve_search_target(user_article_search, query_json)

                        # DEBUG
                        print(query_result)

                        if not query_result:
                            print("Something went wrong")
                            continue
                        
                        match query_result[0]:
                            case "DISAMB":
                                print(f"Disambiguation page found: {query_result[1]}")
                                history_stack.append(query_result)
                            case "ARTICLE":
                                history_stack.append(query_result)
                    else:
                        print(f'Something went wrong: {query_response.status_code}')
                        continue

        if exit:
            history_stack = []
            print("History emptied")

    print("Exiting the Wikipedia fetcher.")

if __name__ == "__main__":
    main()