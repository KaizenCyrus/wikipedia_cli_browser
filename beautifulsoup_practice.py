from bs4 import BeautifulSoup
import re

html = """
<html>
    <body>

        <nav>
            Home | Products | Contact
        </nav>

        <h1>Introduction to Data Science</h1>

        <div class="article">

            <p>
                Data science combines statistics,
                programming, and domain knowledge.
            </p>

            <p>
                Python is one of the most popular
                programming languages for data science.
            </p>

            <p>
                BeautifulSoup can help collect
                and clean web content.
            </p>

        </div>

        <div class="advertisement">
            Buy our premium course today!
        </div>

        <script>
            console.log("This should not appear");
        </script>

        <style>
            body { color: black; }
        </style>

        <footer>
            Copyright 2026
        </footer>

    </body>
</html>
"""

soup = BeautifulSoup(html, "html.parser")

article_div = soup.find("div", class_="article")
text = article_div.get_text(separator=" ", strip=True)
clean_text = re.sub(r"\s+", " ", text).strip()

print(text)