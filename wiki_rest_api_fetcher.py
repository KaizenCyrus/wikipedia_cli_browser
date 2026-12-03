import json
import re
from urllib.parse import quote

import requests

# API endpoint: https://en.wikipedia.org/api/rest_v1/page/summary/
# To know a website's API endpoint, read through API documentations

custom_headers = {
    "User-Agent": 'MyLearningScript/2.0 (learning_http@example.com)'
}

article = input('What Wikipedia article would you like: ')
search_term = quote(re.sub(r"\s+", "_", article.strip()))
url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{search_term}'

try:
    disambiguation_url = f"{url}_(disambiguation)"
    target = disambiguation_url if requests.head(
        disambiguation_url, headers=custom_headers, timeout=5
    ).status_code == 200 else url

    response = requests.get(target, headers=custom_headers, timeout=5)

    if response.status_code == 200:
        print(json.dumps(response.json(), indent=4))
    else:
        print("Something went wrong")

except requests.exceptions.RequestException as e:
    print(e)

# json_data = response.json()

# print(json.dumps(json_data, indent=4))