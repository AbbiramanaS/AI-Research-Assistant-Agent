
import re


# ==========================================
# CONFIGURATION
# ==========================================

MIN_RELEVANCE = 0.50

STOP_WORDS = {
    "a", "an", "the", "is", "are",
    "of", "for", "in", "on", "to",
    "and", "or", "with", "by",
    "what", "which", "how", "best",
    "top", "about", "can", "should",
    "comparison", "compare", "between",
    "versus", "vs"
}


# Technical concept groups
# Each group contains related terminology.

CONCEPT_GROUPS = {
    "object_detection": [
        "object detection",
        "object detector",
        "object detectors",
        "yolo",
        "ssd",
        "efficientdet",
        "retinanet",
        "faster r-cnn",
        "detr"
    ],

    "semantic_segmentation": [
        "semantic segmentation",
        "u-net",
        "unet",
        "deeplab",
        "segformer"
    ],

    "language_models": [
        "large language model",
        "language models",
        "llm",
        "llms",
        "llama",
        "llama.cpp",
        "qwen",
        "gpt",
        "ollama"
    ],

    "image_classification": [
        "image classification",
        "image classifier"
    ],

    "instance_segmentation": [
        "instance segmentation",
        "mask r-cnn"
    ],

    "cpu": [
        "cpu",
        "processor",
        "x86",
        "intel",
        "amd",
        "raspberry pi"
    ]
}


# ==========================================
# KEYWORD EXTRACTION
# ==========================================

def extract_keywords(text):

    words = re.findall(
        r"[a-z0-9]+",
        text.lower()
    )

    return {
        word
        for word in words
        if word not in STOP_WORDS
        and len(word) > 2
    }


# ==========================================
# CONCEPT DETECTION
# ==========================================

def contains_term(text, term):

    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(term)
        + r"(?![a-z0-9])"
    )

    return bool(
        re.search(
            pattern,
            text,
            re.IGNORECASE
        )
    )


def detect_concepts(text):

    concepts = set()

    for concept, terms in CONCEPT_GROUPS.items():

        for term in terms:

            if contains_term(text, term):

                concepts.add(concept)

                break

    return concepts


# ==========================================
# SOURCE RELEVANCE
# ==========================================

def calculate_relevance(
    topic,
    title,
    description=""
):

    source_text = f"{title} {description}"

    topic_keywords = extract_keywords(topic)

    source_keywords = extract_keywords(
        source_text
    )

    matched = (
        topic_keywords
        & source_keywords
    )

    missing = (
        topic_keywords
        - source_keywords
    )

    if topic_keywords:

        score = (
            len(matched)
            / len(topic_keywords)
        )

    else:

        score = 0.0

    # Detect technical concepts

    topic_concepts = detect_concepts(topic)

    source_concepts = detect_concepts(
        source_text
    )

    # Hardware is not mandatory in search metadata.
    # It will be checked during evidence analysis.

    required_concepts = (
        topic_concepts - {"cpu"}
    )

    missing_concepts = (
        required_concepts
        - source_concepts
    )

    rejection_reasons = []

    if score < MIN_RELEVANCE:

        rejection_reasons.append(
            "Low keyword relevance"
        )

    if missing_concepts:

        rejection_reasons.append(
            "Missing technical concepts: "
            + ", ".join(
                sorted(missing_concepts)
            )
        )

    relevant = not rejection_reasons

    return {
        "score": round(score, 2),

        "matched_keywords": sorted(matched),

        "missing_keywords": sorted(missing),

        "topic_concepts": sorted(
            topic_concepts
        ),

        "source_concepts": sorted(
            source_concepts
        ),

        "missing_concepts": sorted(
            missing_concepts
        ),

        "rejection_reasons": rejection_reasons,

        "relevant": relevant
    }


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    topic = input(
        "Enter research topic: "
    ).strip()

    title = input(
        "Enter source title: "
    ).strip()

    description = input(
        "Enter source description: "
    ).strip()

    result = calculate_relevance(
        topic,
        title,
        description
    )

    print("\n" + "=" * 60)
    print("SOURCE RELEVANCE REPORT")
    print("=" * 60)

    for key, value in result.items():

        print(f"{key}: {value}")
