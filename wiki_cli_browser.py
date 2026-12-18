import os
import time
import requests
import json
import re
import unicodedata
from dotenv import load_dotenv
from copy import deepcopy
from bs4 import BeautifulSoup
from urllib.parse import quote

load_dotenv()
contact_email = os.getenv("MY_EMAIL")
if not contact_email:
    raise RuntimeError("MY_EMAIL is not configured. Please check your .env file.")

API_URL = 'https://en.wikipedia.org/w/api.php'
CUSTOM_HEADERS = {
    "User-Agent": f"WikiCLIBrowser/0.1 ({contact_email}) python-requests/{requests.__version__}"
}
MIN_REQUEST_INTERVAL = 1.0
DEFAULT_TIMEOUT = (5, 15)

_last_request_time: float | None = None
_blocked_until: float | None = None

session = requests.Session()
session.headers.update(CUSTOM_HEADERS)

class RateLimitError(Exception):
    """For 429 status code"""

    def __init__(self, message: str, retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after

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

def _parse_retry_after(header_value: str | None) -> float | None:
    if not header_value:
        return None
    try:
        seconds = float(header_value)
    except ValueError:
        return None
    return max(0.0, seconds)

def fetch_json(url: str, params: dict, timeout: float | tuple[float, float] = DEFAULT_TIMEOUT):
    global _last_request_time, _blocked_until

    now = time.monotonic()
    if _blocked_until is not None and now < _blocked_until:
        remaining = _blocked_until - now
        raise RateLimitError(
            f'Cooldown active. Wait {remaining:.0f}s before retrying.',
            retry_after=remaining
        )

    if _last_request_time is not None:
        elapsed = now - _last_request_time
        wait = MIN_REQUEST_INTERVAL - elapsed
        if wait > 0:
            time.sleep(wait)

    _last_request_time = time.monotonic()

    response = session.get(url, params=params, timeout=timeout)

    if response.status_code == 429:
        raw_retry = response.headers.get("Retry-After")
        retry_after = _parse_retry_after(raw_retry)
        if retry_after is not None:
            _blocked_until = time.monotonic() + retry_after
        raise RateLimitError(
            f'HTTP 429 Too Many Requests (Retry-After: {raw_retry})',
            retry_after=retry_after
        )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as e:
        preview = response.text[:200].replace("\n", " ")
        raise ValueError(f'Expected JSON, got: {preview!r}') from e

    if isinstance(dict, data) and "error" in data:
        err = data["error"]
        raise RuntimeError(f"API error ({err.get('code')}): {err.get('info')}")

    return data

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

def build_menu_items(wikitext: str) -> list:
    """Translates parsed Wikitext lines into the selection_tree."""

    def parse_line(line: str, in_top_section: bool) -> tuple[str, int, str, str]:

        def clean_display_text(text: str) -> str:
            return re.sub(r"'{2,5}", "", text).strip()
        
        def extract_display_text_and_article(raw_text: str) -> tuple[str, str]:

            if link_match := re.search(r'\[\[(?P<article>.*?)(?:\|(?P<display>.*?))?\]\]', raw_text):
                article = link_match.group("article")
                display = link_match.group("display") or article
                display = raw_text.replace(
                    link_match.group(),
                    clean_display_text(display)
                )
                return display.lstrip("*").strip(), article

            if template_match := re.search(r'^\*\s\{\{((?P<left>.*?)\|(?P<right>.*?))\}\}', raw_text):
                article = template_match.group(1)
                template_name = template_match.group("left")
                term = template_match.group("right")

                if template_name == "look from":
                    return f'All page titles beginning with "{term}"', article
                elif template_name == "in title":
                    return f'All page titles containing "{term}"', article

            if heading := re.search(r'=+(.*?)=', raw_text):
                return heading.group(1), ""

        def count_depth(raw_text: str) -> int:

            count = 0
            for ch in raw_text:
                if ch == raw_text[0]:
                    count += 1
                else:
                    break

            if raw_text[0] == "=":
                depth = count - 2
            elif raw_text[0] == "*":
                depth = count
            return depth

        line = line.strip()
        if not line:
            return None

        relative_depth = 0
        if in_top_section:
            top_link_pattern = r'[^.?!\n]*(?P<dbl_squ_bracket>\[\[.*?\]\]).*?(?=[.?!:]|$)'
            top_line_match = re.search(top_link_pattern, line)
            if top_line_match:
                top_section_line = top_line_match.group().strip()
                node_type = "BULLET"
                relative_depth = 1
                if top_section_line.startswith('*'):
                    top_section_line = top_section_line.lstrip("*").strip()
                    relative_depth = count_depth(line)
                display_text, article = extract_display_text_and_article(top_line_match.group("dbl_squ_bracket"))
                display_text = top_section_line.replace(
                    top_line_match.group("dbl_squ_bracket"),
                    display_text
                )
                display_text = clean_display_text(display_text)
            else:
                return None

        else:
            if line.startswith('=') and line.endswith('='):
                node_type = "HEADING"
                relative_depth = count_depth(line)  
                display_text, article = extract_display_text_and_article(line)     
                display_text = clean_display_text(display_text)      

            elif line.startswith('*'):
                node_type = "BULLET"
                relative_depth = count_depth(line)

                link_pattern = r'\[\[.+?\]\]|\{\{.+?\|.+?\}\}'
                link_match = re.search(link_pattern, line)
                if link_match:
                    display_text, article = extract_display_text_and_article(line)     
                    display_text = clean_display_text(display_text)  
                else:
                    article = ""
                    display_text = clean_display_text(line).lstrip("*").strip()

            else:
                return None 

        return (node_type, relative_depth, display_text, article)

    top_section_pattern = r'^\{\{wiktionary(?:\|.*)?\}\}$(.*?)^\{\{toc\s*right\}\}$'
    match = re.search(top_section_pattern, wikitext, re.DOTALL | re.IGNORECASE | re.MULTILINE)

    if match:
        top_section = match.group()
        toc_text = wikitext[match.end():]
    else:
        top_section = ""
        toc_text = wikitext

    menu_items = []
    heading_depth = 0

    sections = []
    if top_section:
        menu_items.append(("HEADING", 0, "top", ""))
        sections.append((top_section, True))
    sections.append((toc_text, False))

    for text_block, is_top in sections:
        for line in text_block.splitlines():
            parsed = parse_line(line, is_top)
            if parsed is None:
                continue
            node_type, depth, *rest = parsed
            if node_type == "HEADING":
                heading_depth = depth
            if node_type == "BULLET":
                depth += heading_depth
            menu_items.append((node_type, depth, *rest))
    
    return menu_items

def display_selection_screen(menu_items: list):
    if not menu_items:
        print("Error")
        return None

    item_id = 0
    indent = "  "
    for branch in menu_items:
        *_, article = branch
        if article:
            item_id += 1
    id_width = len(str(item_id))

    item_id = 1
    for branch in menu_items:
        node_type, depth, display_text, article = branch
        formatted_id = f"[{item_id:>{id_width}}]"

        if node_type == "HEADING":
            print(f'{(indent * depth)}== {display_text} ==')
            continue
        if node_type == "BULLET":
            if article:
                print(f'{indent * depth}- {formatted_id} {display_text}')
                item_id += 1
            else:
                print(f'{indent * depth}- {display_text}')

def main():
    exit = False
    back = False
    while True:
        user_article_search = input("Enter the Wikipedia page title (case sensitive): ")
        if user_article_search.strip() == "":
            break

        history_stack = []

        print("Searching...")
        try:
            query_json = fetch_json(
                API_URL,
                {**SEARCH_PARAMS, "gsrsearch": user_article_search}
            )
        except RateLimitError as e:
            print(f'Rate limit reached: {e}')
            continue
        except (requests.RequestException, ValueError, RuntimeError) as e:
            print(f'Search failed: {e}')
            continue

        query_result = resolve_search_target(user_article_search, query_json)
        print(query_result) # DEBUG

        if not query_result:
            print("No results found.")
            continue

        if query_result[0] == "DISAMB":
            print(f'Disambiguation page found: {query_result[1]}')
        history_stack.append(query_result)

        while history_stack:
            current_screen = history_stack[-1]

            screen_type, screen_title = current_screen # DEBUG
            print(history_stack, current_screen) # DEBUG

            match screen_type:
                case "DISAMB":
                    try:
                        disamb_json = fetch_json(
                            API_URL,
                            {**WIKITEXT_PARAMS, "page": screen_title}
                        )
                    except RateLimitError as e:
                        print(f'Rate limit reached: {e}')
                        break
                    except (requests.RequestException, ValueError, RuntimeError) as e:
                        print(f"Could not load '{screen_title}': {e}")
                        break

                    disamb_wikitext = disamb_json["parse"]["wikitext"]["*"]
                    wikitext_clean = clean_wikitext(disamb_wikitext)
                    print(wikitext_clean) # debug
                    menu_items = build_menu_items(wikitext_clean)
                    selection_list = [article for *_, article in menu_items if article]
                    num_of_selections = len(selection_list)
                    display_selection_screen(menu_items)
                    print()

                    while True:
                        # Ask user to choose from selection screen
                        disamb_page_article_selection = input("Enter the appropriate number to choose an article: ")

                        if disamb_page_article_selection.strip() == "":
                            exit = True
                            break

                        elif disamb_page_article_selection.strip() == "__save__":
                            article_filename = filename_friendly(screen_title) + ".txt"
                            with open(f"downloaded_article/{article_filename}", "w", encoding="utf-8") as file:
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
                                            
                        if disamb_page_article_selection < 1 or disamb_page_article_selection > num_of_selections:
                            print(f"{disamb_page_article_selection} is out of bound! Only enter from 1 to {num_of_selections}.")
                            continue

                        break

                    if back:
                        back = False
                        continue
                    if exit:
                        history_stack = []
                        exit = False
                        print("History emptied")
                        break

                    selected_from_list = selection_list[disamb_page_article_selection-1]
                    print(f"Chosen number is {disamb_page_article_selection}: {selected_from_list}")

                    try:
                        selection_json = fetch_json(
                            API_URL,
                            {**PAGE_META_PARAMS, "titles": selected_from_list}
                        )
                    except RateLimitError as e:
                        print(f'Rate limit reached: {e}')
                        break
                    except (requests.RequestException, ValueError, RuntimeError) as e:
                        print(f"Could not load '{selected_from_list}': {e}")
                        break

                    selection_search_result = resolve_search_target(selected_from_list, selection_json)
                    print(selection_search_result) # DEBUG

                    if selection_search_result:
                        history_stack.append(selection_search_result)
                    else:
                        print("Something went wrong")

                case "ARTICLE":
                    try:
                        json_data = fetch_json(
                            API_URL,
                            {**WIKITEXT_PARAMS, "page": screen_title}
                        )
                    except RateLimitError as e:
                        print(f'Rate limit reached: {e}')
                        break
                    except (requests.RequestException, ValueError, RuntimeError) as e:
                        print(f"Could not load '{screen_title}': {e}")
                        break

                    article_title = json_data["parse"]["title"]
                    print(f"ARTICLE TITLE: {article_title}")
                    wikitext = json_data["parse"]["wikitext"]["*"]
                    wikitext_clean = clean_wikitext(wikitext)
                    print(wikitext_clean, end="\n\n")

                    while True:
                        user_article_search = input("Enter the Wikipedia page title (case sensitive): ")
                        cmd = user_article_search.strip()

                        if cmd == "":
                            history_stack.clear()
                            break
                        if cmd == "__save__":
                            article_filename = filename_friendly(article_title) + '.txt'
                            with open(f'downloaded_article/{article_filename}', 'w', encoding='utf-8') as file:
                                file.write(wikitext_clean)
                            print(f"{article_filename} created!")
                            continue
                        if cmd.lower() == "_back":
                            history_stack.pop()
                            if not history_stack:
                                print("Starting from the beginning")
                            else:
                                print(f"Returning to {history_stack[-1]}")
                            break

                        print("Searching...")
                        try:
                            query_json = fetch_json(
                                API_URL,
                                {**SEARCH_PARAMS, "gsrsearch": user_article_search}
                            )
                        except RateLimitError as e:
                            print(f'Rate limit reached: {e}')
                            history_stack.clear()
                            break
                        except (requests.RequestException, ValueError, RuntimeError) as e:
                            print(f"Search failed: {e}")
                            continue

                        query_result = resolve_search_target(user_article_search, query_json)
                        print(query_result) # debug

                        if not query_result:
                            print("No results found.")
                            continue

                        if query_result[0] == "DISAMB":
                            print(f"Disambiguation page found: {query_result[1]}")
                        history_stack.append(query_result)
                        break

        if exit:
            history_stack = []
            print("History emptied")

    print("Exiting the Wikipedia fetcher.")

if __name__ == "__main__":
    main()