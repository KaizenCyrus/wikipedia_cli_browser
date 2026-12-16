**NOTES
Using gsrsearch isn't always accurate with case-insensitive searches

Elements used in `response["parse"]["wikitext"]["*"]`:
<ref>
<small>
<gallery>
<blockquote> #preserve content
<poem>       #preserve content


Articles have sections enclosed with equal signs.
==tocLevel1==
===tocLevel2===
====tocLevel3====


List items are preceded by an asterist (*).
* list_item_level1
** list_item_levl2


Regex strings:
Top section:
r'^\{\{wiktionary(?:\|.*)?\}\}$(.*?)^\{\{toc\s*right\}\}$' | re.INGORECASE | re.MULTILINE
Sentence containing double square brackets:
r'[^.?!\n]*\[\[.*?\]\].*?[.?!]'
Display text and article in double square brackets:
r'\[\[(?P<article>.*?)(\|(?P<display>.*?))?\]\]'
List item containing double curly braces:
r'^\*\s\{\{((?P<left>.*?)\|(?P<right>.*?))\}\}'
Wikitext heading format:
r'=+(.*?)='
Debug lines:
r'^.*#\s*debug\b\r?\n?'


selection_tree keys:
text_display: The text to display in the CLI.
article_name: The article name to go to. Empty if not selectable.
subitems: Self-explanatory.


Conceptual flow / Pseudocode:
START
  Verify internet connection (if offline, notify user and exit)

  LOOP FOREVER (Search Loop):
      Prompt user for a search query (or quit command)
      If quit -> EXIT PROGRAM

      Query Wikipedia (top 5 results)
      If no results or request error -> continue Search Loop

      Initialize empty history_stack

      If a disambiguation page exists in top 5:
          PUSH state ("DISAMBIG", disambig_title) onto history_stack
      Else:
          Display intro summary (section 0) for top_result_title
          PUSH state ("ARTICLE_TOC", top_result_title) onto history_stack

      LOOP WHILE history_stack is NOT empty (Navigation State Machine):
          current_state = PEEK at top of history_stack

          CASE current_state is ("DISAMBIG", page_title):
              Run disambiguation screen -> returns user_action

              If user_action is BACK:
                  POP from history_stack
              Else if user_action is SELECT(target_title):
                  Check metadata of target_title (following redirects)
                  If target_title is a disambiguation page:
                      PUSH ("DISAMBIG", resolved_title) onto history_stack
                  Else:
                      Display intro summary (section 0) for resolved_title
                      PUSH ("ARTICLE_TOC", resolved_title) onto history_stack

          CASE current_state is ("ARTICLE_TOC", article_title):
              Run table-of-contents menu -> returns user_action

              If user_action is BACK:
                  POP from history_stack
              Else if user_action is DOWNLOAD_HTML:
                  Fetch and save full raw HTML for article_title
              Else if user_action is SELECT_SECTION(section_index):
                  PUSH ("ARTICLE_SECTION", article_title, section_index) onto history_stack

          CASE current_state is ("ARTICLE_SECTION", article_title, section_index):
              Run section reader screen -> returns user_action

              If user_action is BACK:
                  POP from history_stack   # Returns directly to ARTICLE_TOC
              Else if user_action is DOWNLOAD_HTML:
                  Fetch and save full raw HTML for article_title

      # Once history_stack is empty, user backed out of the initial screen;
      # loop naturally repeats back to the Search Prompt.
END



Notable disambiguations:
Planet (dsiambiguation)