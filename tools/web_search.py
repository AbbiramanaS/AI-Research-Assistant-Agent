
from ddgs import DDGS
from urllib.parse import urlparse


def is_valid_url(url):

    parsed = urlparse(url)

    return (
        parsed.scheme in ("http", "https")
        and bool(parsed.netloc)
    )


def search_web(query, max_results=5):

    results = []
    seen_urls = set()

    backends = ["duckduckgo", "bing", "auto"]

    for backend in backends:

        print(f"Trying search backend: {backend}")

        try:
            with DDGS() as search_engine:

                search_results = search_engine.text(
                    query,
                    max_results=max_results,
                    backend=backend
                )

                for item in search_results:

                    url = item.get("href", "")

                    if not is_valid_url(url):
                        continue

                    if url in seen_urls:
                        continue

                    seen_urls.add(url)

                    results.append({
                        "title": item.get("title", ""),
                        "url": url,
                        "description": item.get("body", ""),
                        "backend": backend
                    })

                    if len(results) >= max_results:
                        return results

        except Exception as error:

            print(f"{backend} search error: {error}")

    return results


if __name__ == "__main__":

    query = input("Enter your research topic: ")

    print("\nSearching the internet...\n")

    results = search_web(query)

    if not results:
        print("No valid search results found.")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print(f"Title: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Description: {result['description']}")
        print(f"Backend: {result['backend']}")
        print("-" * 60)

    print(f"\nTotal valid results: {len(results)}")
