import json
import re
import unicodedata
from urllib.parse import quote

import requests

custom_headers = {
    "User-Agent": 'MyLearningScript/3.0 (learning_http@example.com)'
}

# Wikipedia Action API
api_url = 'https://en.wikipedia.org/w/api.php'

while(True):
    article = input("What article would you like: ")
    if article.lower() == "":
        break
    search_term = quote(re.sub(r"\s+", "_", article.strip()))

    """ For retrieving page properties using an exact page title """
    # query_params = {
    #     "action": "query",
    #     "format": "json",
    #     "titles": search_term,
    #     "prop": "pageprops"           # `"prop": "sections"` is deprecated
    # }

    """ For getting 5 top results with the search term """
    # query_params = {
    #     "action": "query",
    #     "format": "json",
    #     "generator": "search",       # Tell the API to run a search instead of looking up a title
    #     "gsrsearch": search_term,    # The actual search term (Generator Search Request)
    #     "gsrlimit": 5,               # Limit to the top 5 closest matches
    #     "prop": "pageprops"          # `"prop": "sections"` is deprecated
    # }

    """ For retrieving the table of contents of a specific page """
    # query_params = {
    #     "action": "parse",
    #     "format": "json",
    #     "page": search_term,
    #     "prop": "tocdata"            # `"prop": "sections"` is deprecated
    # }

    """ For getting section content """
    # query_params = {
    #     "action": "parse",
    #     "format": "json",
    #     "page": search_term,
    #     "prop": "text",              # We want the text, not the TOC
    #     "section": 0                 # The exact 'index' number
    # }

    """ For getting the non-HTML text """
    # query_params = {
    #     "action": "parse",
    #     "page": article,
    #     "prop": "wikitext",
    #     "format": "json"
    # }

    query_params = {
        "action": "query",
        "format": "json",
        "prop": "pageprops",
        "redirects": 1,
        "titles": search_term
    }

    response = requests.get(api_url, headers=custom_headers, params=query_params)

    if response.status_code == 200:
        json_data = response.json()
        print(json.dumps(json_data, indent=4), end="\n\n")
        # pages_dict = json_data["query"]["pages"]

        # for page in pages_dict.values():
        #     if "disambiguation" in page.get("pageprops", {}):
        #         print(f"Title: {page['title']}")
        #         break
        # else:
        #     print("No disambiguation page")
    else:
        print(response.status_code)

print("Program exited")