import json
import re

with open('downloaded_article/ball_disambiguation.txt', 'r') as file:
    content = file.read()

# print(json.dumps(build_selection_tree(content), indent=4))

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

            elif line.startswith('*'):
                node_type = "BULLET"
                relative_depth = count_depth(line)

            else:
                return None

            display_text, article = extract_display_text_and_article(line)     
            display_text = clean_display_text(display_text)       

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

menu_items = build_menu_items(content)

def display_selection_screen(menu_items: list):
    if menu_items is None:
        print("Error")

    item_id = 1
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
                print(f'{indent * depth}{formatted_id} {display_text}')
                item_id += 1
            else:
                print(f'{indent * depth}{display_text}')

display_selection_screen(menu_items)