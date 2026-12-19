
import re
import requests

from bs4 import BeautifulSoup
from urllib.parse import urlparse


# ==========================================
# CONFIGURATION
# ==========================================

MAX_CONTENT_CHARS = 30000
REQUEST_TIMEOUT = 20
MAX_TABLE_ROWS = 100

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    return " ".join(text.split())


# ==========================================
# VALIDATE URL
# ==========================================

def is_valid_url(url):

    parsed = urlparse(url)

    return (
        parsed.scheme in ("http", "https")
        and bool(parsed.netloc)
    )


# ==========================================
# EXTRACT HTML TABLE
# ==========================================

def extract_table(table):

    rows = table.find_all(
        "tr"
    )[:MAX_TABLE_ROWS]

    if not rows:
        return []

    table_lines = []

    caption = table.find("caption")

    if caption:

        caption_text = clean_text(
            caption.get_text(
                separator=" ",
                strip=True
            )
        )

        if caption_text:
            table_lines.append(
                f"Table: {caption_text}"
            )

    column_headers = []

    for row in rows:

        cells = row.find_all(
            ["th", "td"],
            recursive=False
        )

        values = [
            clean_text(
                cell.get_text(
                    separator=" ",
                    strip=True
                )
            )
            for cell in cells
        ]

        if not values or not any(values):
            continue

        # Identify a header row

        if all(
            cell.name == "th"
            for cell in cells
        ):

            column_headers = values

            continue

        # Associate each value with its header

        if (
            column_headers
            and len(column_headers) == len(values)
        ):

            row_text = "; ".join(
                f"{header}: {value}"
                for header, value in zip(
                    column_headers,
                    values
                )
                if value
            )

        else:

            row_text = " | ".join(values)

        if row_text:

            table_lines.append(
                f"Table data: {row_text}."
            )

    return table_lines


# ==========================================
# EXTRACT WEBSITE CONTENT
# ==========================================

def extract_content(soup):

    # Remove unnecessary website elements

    unwanted_tags = [
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "noscript",
        "iframe",
        "svg",
        "form",
        "button"
    ]

    for tag in soup(unwanted_tags):

        tag.decompose()

    # Locate main article content

    article = (
        soup.find("article")
        or soup.find("main")
        or soup.body
        or soup
    )

    content_blocks = []
    seen_blocks = set()

    table_count = 0

    elements = article.find_all([
        "h1",
        "h2",
        "h3",
        "h4",
        "p",
        "li",
        "table"
    ])

    for element in elements:

        # Avoid extracting table text twice

        if element.find_parent("table"):
            continue

        # Extract structured table data

        if element.name == "table":

            table_lines = extract_table(
                element
            )

            if table_lines:

                table_count += 1

                for line in table_lines:

                    normalized = line.lower()

                    if normalized in seen_blocks:
                        continue

                    seen_blocks.add(normalized)

                    content_blocks.append(line)

            continue

        # Avoid duplicated nested list text

        if element.find_parent("li"):
            continue

        # Extract normal article text

        text = clean_text(
            element.get_text(
                separator=" ",
                strip=True
            )
        )

        if not text:
            continue

        normalized = text.lower()

        if normalized in seen_blocks:
            continue

        seen_blocks.add(normalized)

        content_blocks.append(text)

    # Fallback for websites with unusual HTML

    if not content_blocks:

        fallback_text = article.get_text(
            separator="\n\n",
            strip=True
        )

        content_blocks.append(
            fallback_text
        )

    return {
        "content_blocks": content_blocks,
        "table_count": table_count
    }


# ==========================================
# LIMIT CONTENT WITHOUT CUTTING SENTENCES
# ==========================================

def limit_content(content, max_chars):

    if len(content) <= max_chars:

        return content

    truncated = content[:max_chars]

    # Prefer a complete paragraph boundary

    paragraph_end = truncated.rfind("\n\n")

    if paragraph_end >= max_chars * 0.8:

        return truncated[:paragraph_end]

    # Otherwise use a sentence boundary

    sentence_matches = list(
        re.finditer(
            r"[.!?](?=\s|$)",
            truncated
        )
    )

    if sentence_matches:

        last_sentence = sentence_matches[-1].end()

        if last_sentence >= max_chars * 0.8:

            return truncated[:last_sentence]

    # Fallback to a word boundary

    word_end = truncated.rfind(" ")

    if word_end > 0:

        return truncated[:word_end]

    return truncated


# ==========================================
# READ WEBSITE
# ==========================================

def read_website(
    url,
    max_chars=MAX_CONTENT_CHARS
):

    result = {
        "url": url,
        "title": "",
        "content": "",
        "status": "failed",
        "error": "",
        "characters_extracted": 0,
        "original_characters": 0,
        "blocks_extracted": 0,
        "tables_extracted": 0,
        "truncated": False
    }

    try:

        # Validate input

        if not is_valid_url(url):

            raise ValueError(
                "Invalid website URL"
            )

        if max_chars <= 0:

            raise ValueError(
                "max_chars must be positive"
            )

        # Download website

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type",
            ""
        ).lower()

        if (
            "text/html" not in content_type
            and "application/xhtml+xml"
            not in content_type
        ):

            raise ValueError(
                f"Unsupported content type: "
                f"{content_type}"
            )

        # Parse HTML

        soup = BeautifulSoup(
            response.content,
            "html.parser"
        )

        if soup.title:

            result["title"] = clean_text(
                soup.title.get_text(
                    separator=" ",
                    strip=True
                )
            )

        # Extract article content

        extracted = extract_content(soup)

        content_blocks = extracted[
            "content_blocks"
        ]

        full_content = "\n\n".join(
            content_blocks
        )

        if not full_content.strip():

            raise ValueError(
                "No readable content found"
            )

        # Apply content limit

        content = limit_content(
            full_content,
            max_chars
        )

        # Store extraction results

        result["url"] = response.url

        result["content"] = content

        result["original_characters"] = len(
            full_content
        )

        result["characters_extracted"] = len(
            content
        )

        result["blocks_extracted"] = len(
            content_blocks
        )

        result["tables_extracted"] = extracted[
            "table_count"
        ]

        result["truncated"] = (
            len(content) < len(full_content)
        )

        result["status"] = "success"

    except requests.exceptions.Timeout:

        result["error"] = (
            "Website request timed out"
        )

    except requests.exceptions.HTTPError as error:

        result["error"] = (
            f"HTTP error: {error}"
        )

    except requests.exceptions.ConnectionError as error:

        result["error"] = (
            f"Connection error: {error}"
        )

    except Exception as error:

        result["error"] = str(error)

    return result


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    url = input(
        "Enter website URL: "
    ).strip()

    print("\nReading website...\n")

    result = read_website(url)

    print("=" * 60)
    print("WEBSITE EXTRACTION REPORT")
    print("=" * 60)

    print("Status:", result["status"])
    print("Title:", result["title"])
    print("URL:", result["url"])

    if result["status"] == "success":

        print(
            "Original characters:",
            result["original_characters"]
        )

        print(
            "Characters extracted:",
            result["characters_extracted"]
        )

        print(
            "Content blocks:",
            result["blocks_extracted"]
        )

        print(
            "Tables extracted:",
            result["tables_extracted"]
        )

        print(
            "Content truncated:",
            result["truncated"]
        )

        print("\nCONTENT PREVIEW")
        print("=" * 60)

        print(result["content"][:2000])

        print("\nEXTRACTED TABLE PREVIEW")
        print("=" * 60)

        table_lines = [
            line
            for line in result["content"].splitlines()
            if line.startswith("Table data:")
        ]

        if table_lines:

            for line in table_lines[:10]:

                print(line)

        else:

            print(
                "No table rows found "
                "in retained content."
            )

    else:

        print(
            "Error:",
            result["error"]
        )
