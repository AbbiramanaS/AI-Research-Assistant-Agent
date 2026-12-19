
import re

from rank_bm25 import BM25Okapi


# ==========================================
# CONFIGURATION
# ==========================================

MAX_CANDIDATES = 15
MIN_SENTENCE_LENGTH = 40
MAX_SENTENCE_LENGTH = 600

STOP_WORDS = {
    "a", "an", "the", "is", "are",
    "of", "for", "in", "on", "to",
    "and", "or", "with", "by",
    "what", "which", "how",
    "best", "about", "can",
    "should", "this", "that",
    "these", "those", "from",
    "it", "as", "be"
}


# ==========================================
# TOKENIZATION
# ==========================================

def tokenize(text):

    words = re.findall(
        r"[a-z0-9]+",
        text.lower()
    )

    return [
        word
        for word in words
        if word not in STOP_WORDS
    ]


# ==========================================
# EXTRACT CANDIDATE SENTENCES
# ==========================================


def extract_sentences(content):

    # Preserve paragraph boundaries

    paragraphs = re.split(
        r"\n\s*\n",
        content
    )

    sentences = []
    seen_sentences = set()

    for paragraph in paragraphs:

        # Remove unnecessary line breaks
        # inside the same paragraph

        paragraph = " ".join(
            paragraph.split()
        )

        if not paragraph:
            continue

        # Split only at sentence boundaries

        raw_sentences = re.split(
            r"(?<=[.!?])\s+",
            paragraph
        )

        for sentence in raw_sentences:

            sentence = sentence.strip()

            if len(sentence) < MIN_SENTENCE_LENGTH:
                continue

            if len(sentence) > MAX_SENTENCE_LENGTH:
                continue

            normalized = sentence.lower()

            if normalized in seen_sentences:
                continue

            seen_sentences.add(normalized)

            sentences.append(sentence)

    return sentences


# ==========================================
# BM25 EVIDENCE RETRIEVAL
# ==========================================

def retrieve_relevant_sentences(
    topic,
    content,
    top_k=MAX_CANDIDATES
):

    sentences = extract_sentences(content)

    if not sentences or top_k <= 0:
        return []

    query_tokens = tokenize(topic)

    if not query_tokens:
        return []

    tokenized_corpus = [
        tokenize(sentence)
        for sentence in sentences
    ]

    if not any(tokenized_corpus):
        return []

    # Create BM25 index

    bm25 = BM25Okapi(
        tokenized_corpus
    )

    # Calculate relevance scores

    scores = bm25.get_scores(
        query_tokens
    )

    ranked_results = []

    query_keywords = set(query_tokens)

    for index, sentence in enumerate(sentences):

        sentence_keywords = set(
            tokenized_corpus[index]
        )

        matched_keywords = (
            query_keywords
            & sentence_keywords
        )

        # Reject sentences with no matching keywords

        if not matched_keywords:
            continue

        ranked_results.append({
            "sentence": sentence,
            "score": round(
                float(scores[index]),
                4
            ),
            "matched_keywords": sorted(
                matched_keywords
            ),
            "original_index": index
        })

    # Highest BM25 score first

    ranked_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_results[:top_k]


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    sample_content = """
Artificial intelligence is transforming
many industries around the world.

TensorFlow Lite achieved 24 ms CPU inference
latency in this hypothetical benchmark.

ONNX Runtime achieved 18 ms CPU inference
latency using INT8 quantization in this
hypothetical benchmark.

PyTorch supports automatic differentiation
for neural network training.

TensorFlow Lite and ONNX Runtime support
optimized CPU inference.

Machine learning models require training
datasets for learning patterns.

CPU inference performance depends on model
architecture, thread count, quantization
and hardware capabilities.
"""

    topic = input(
        "Enter research topic: "
    ).strip()

    if not topic:

        print("Please enter a research topic.")

    else:

        results = retrieve_relevant_sentences(
            topic,
            sample_content,
            top_k=5
        )

        print("\n" + "=" * 60)
        print("BM25 EVIDENCE RETRIEVAL")
        print("=" * 60)

        for index, result in enumerate(
            results,
            start=1
        ):

            print(f"\nRank: {index}")

            print(
                "BM25 score:",
                result["score"]
            )

            print(
                "Matched keywords:",
                result["matched_keywords"]
            )

            print(
                "Sentence:",
                result["sentence"]
            )

            print("-" * 60)

        print(
            "\nTotal retrieved sentences:",
            len(results)
        )
