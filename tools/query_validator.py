
import re


STOP_WORDS = {
    "a", "an", "the", "is", "are",
    "of", "for", "in", "on", "to",
    "and", "or", "with", "by",
    "what", "which", "how", "best",
    "top", "about", "can", "should",
    "comparison", "compare", "between",
    "explain", "find", "research",
    "advantages", "disadvantages",
    "versus", "vs"
}


# ==========================================
# EXTRACT IMPORTANT KEYWORDS
# ==========================================

def extract_keywords(text):

    words = re.findall(
        r"[a-z0-9]+",
        text.lower()
    )

    keywords = []

    for word in words:

        if word in STOP_WORDS:
            continue

        if len(word) < 2:
            continue

        if word not in keywords:
            keywords.append(word)

    return keywords


# ==========================================
# VALIDATE AND REPAIR SEARCH QUERY
# ==========================================

def validate_query(topic, query):

    topic_keywords = extract_keywords(topic)

    query_keywords = set(
        extract_keywords(query)
    )

    missing_keywords = [
        keyword
        for keyword in topic_keywords
        if keyword not in query_keywords
    ]

    matched_keywords = [
        keyword
        for keyword in topic_keywords
        if keyword in query_keywords
    ]

    if topic_keywords:

        coverage = (
            len(matched_keywords)
            / len(topic_keywords)
        )

    else:

        coverage = 1.0

    repaired_query = query.strip()

    if missing_keywords:

        repaired_query = (
            repaired_query
            + " "
            + " ".join(missing_keywords)
        ).strip()

    return {
        "original_query": query,
        "validated_query": repaired_query,
        "topic_keywords": topic_keywords,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "original_coverage": round(coverage, 4),
        "repaired": bool(missing_keywords)
    }


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    topic = input(
        "Enter original research topic: "
    ).strip()

    query = input(
        "Enter generated search query: "
    ).strip()

    if not topic or not query:

        print("Topic and query are required.")

    else:

        result = validate_query(
            topic,
            query
        )

        print("\n" + "=" * 60)
        print("QUERY VALIDATION REPORT")
        print("=" * 60)

        print(
            "Original query:",
            result["original_query"]
        )

        print(
            "Topic keywords:",
            result["topic_keywords"]
        )

        print(
            "Matched keywords:",
            result["matched_keywords"]
        )

        print(
            "Missing keywords:",
            result["missing_keywords"]
        )

        print(
            "Original coverage:",
            f"{result['original_coverage']:.2%}"
        )

        print(
            "Query repaired:",
            result["repaired"]
        )

        print(
            "Validated query:",
            result["validated_query"]
        )
