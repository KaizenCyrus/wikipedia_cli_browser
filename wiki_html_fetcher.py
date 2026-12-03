import sys
import re
from urllib.parse import quote

import requests

# https://en.wikipedia.org/wiki/
# They use 'mw-disambig' class for disambiguous articles

# Force the Windows terminal to accept UTF-8 characters
sys.stdout.reconfigure(encoding='utf-8')

custom_headers = {
    "User-Agent": 'MyLearningScript/1.0 (learning_http@example.com)'
}
url = 'https://en.wikipedia.org'

def check_connection(url):
    print(f"Checking connection to {url}...")

    try:
        """ `allow_redirects` is true for redirect status codes which aren't 200 """
        response = requests.head(url, headers=custom_headers, allow_redirects=True, timeout=5)

        if response.status_code == 200:
            return True
        else:
            return False
        
    except requests.exceptions.RequestException:
        return False


def execute_article_search():
    article = input('What Wikipedia article would you like: ')
    search_term = quote(re.sub(r"\s+", "_", article.strip()))
    search_url = f'https://en.wikipedia.org/wiki/{search_term}'

    response = requests.get(search_url, headers=custom_headers)

    if response.status_code == 200:
        print('Successfully created HTML file!')

        with open('downloaded_article/wikipedia_article.html', 'w', encoding='utf-8') as file:
            file.write(response.text)
    elif response.status_code == 404:
        print('Can\'t find')
    else:
        print(f'Error: {response.status_code}')


def main():
    if check_connection(url):
        print(f'Connection established!')
        execute_article_search()
    else:
        print('Connection was not established.')


if __name__ == "__main__":
    main()