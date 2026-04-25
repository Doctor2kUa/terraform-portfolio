from re import sub as re_sub

from bs4 import BeautifulSoup


def text_to_html(text: str) -> str:
    text_with_spaces = text.replace(" ", "&nbsp;")
    text_with_spaces = re_sub(r"(?<!&nbsp;)&nbsp;(?!&nbsp;)", " ", text_with_spaces)

    html_content = text_with_spaces.replace("\r\n", "<br>").replace("\n", "<br>")

    return f"""
        <html>
        <head>
            <meta charset="UTF-8">
        </head>
        <body>
            <div>{html_content}</div>
        </body>
        </html>
        """


def get_text_from_html(html_text: str | None) -> str:
    if html_text is not None:
        soup = BeautifulSoup(html_text, "html.parser")
        return soup.get_text(separator=" ", strip=True)
    return ""
