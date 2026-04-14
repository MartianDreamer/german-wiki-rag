import os
from urllib.request import urlopen
from dotenv import load_dotenv
import frontmatter


def read_cheatsheet_file() -> dict[str, str]:
    load_dotenv()
    DEUTSCH_GRAMMAR_CHEAT_SHEET = os.getenv("DEUTSCH_GRAMMAR_CHEAT_SHEET")
    if (DEUTSCH_GRAMMAR_CHEAT_SHEET is None):
        raise ValueError("Missing DEUTSCH_GRAMMAR_CHEAT_SHEET env variable")
    with urlopen(DEUTSCH_GRAMMAR_CHEAT_SHEET) as response:
        content = response.read().decode("utf-8")
        post = frontmatter.parse(content)
        return {
            "title": str(post[0]["title"]),
            "content": post[1]
        }
