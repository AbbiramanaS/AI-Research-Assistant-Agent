
import json
import re

from llm import ask_llm


RESEARCH_STAGES = [
    "discovery",
    "evidence",
    "evaluation"
]


def fallback_plan(topic):

    return {
        "objective": topic,
        "queries": [
            {
                "stage": "discovery",
                "query": f"{topic} methods and alternatives"
            },
            {
                "stage": "evidence",
                "query": f"{topic} benchmarks measurements studies"
            },
            {
                "stage": "evaluation",
                "query": f"{topic} limitations trade-offs practical usage"
            }
        ],
        "status": "fallback"
    }


def create_research_plan(topic):

    prompt = f"""
You are an intelligent research planning agent.

Research objective:
{topic}

Break the objective into three different
research tasks.

Task 1 - Discovery:
Identify relevant methods, technologies,
models or possible solutions.

Task 2 - Evidence:
Find measurable results, benchmarks,
experiments or supporting evidence.

Task 3 - Evaluation:
Find limitations, trade-offs, comparisons
and practical implementation details.

Rules:
- Generate exactly one query for each task.
- Each query must have a different purpose.
- Do not simply rephrase the original topic.
- Use topic-specific technical keywords.
- Keep each query under 20 words.
- Do not answer the research question.
- Return only valid JSON.

Example for the topic "CPU object detection":

{{
    "objective": "Compare CPU object detectors",
    "queries": [
        {{
            "stage": "discovery",
            "query": "YOLO nano MobileNet SSD lightweight object detectors"
        }},
        {{
            "stage": "evidence",
            "query": "Object detection CPU latency FPS mAP benchmarks"
        }},
        {{
            "stage": "evaluation",
            "query": "ONNX INT8 object detection CPU deployment trade-offs"
        }}
    ]
}}

Generate a new plan for the actual
research objective.
"""

    try:

        response = ask_llm(prompt)

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL
        )

        if not match:
            raise ValueError("JSON not found")

        plan = json.loads(match.group())

        queries = plan.get("queries", [])

        if not isinstance(queries, list):
            raise ValueError("Invalid query format")

        if len(queries) != 3:
            raise ValueError("Expected exactly 3 queries")

        validated_queries = []
        seen_stages = set()
        seen_queries = set()

        for item in queries:

            if not isinstance(item, dict):
                raise ValueError("Invalid research task")

            stage = item.get("stage", "")
            query = item.get("query", "")

            if not isinstance(query, str):
                raise ValueError("Invalid query text")

            query = query.strip()

            if stage not in RESEARCH_STAGES:
                raise ValueError("Invalid research stage")

            if stage in seen_stages:
                raise ValueError("Duplicate research stage")

            if not query:
                raise ValueError("Empty search query")

            if len(query.split()) > 20:
                raise ValueError("Search query too long")

            if query.lower() in seen_queries:
                raise ValueError("Duplicate search query")

            seen_stages.add(stage)
            seen_queries.add(query.lower())

            validated_queries.append({
                "stage": stage,
                "query": query
            })

        validated_queries.sort(
            key=lambda item:
            RESEARCH_STAGES.index(item["stage"])
        )

        return {
            "objective": topic,
            "queries": validated_queries,
            "status": "success"
        }

    except Exception as error:

        print(f"Planning error: {error}")
        print("Using fallback research plan.")

        return fallback_plan(topic)


if __name__ == "__main__":

    topic = input(
        "Enter research topic: "
    ).strip()

    if not topic:

        print("Please enter a valid topic.")

    else:

        print("\nCreating research plan...\n")

        plan = create_research_plan(topic)

        print(
            json.dumps(
                plan,
                indent=4,
                ensure_ascii=False
            )
        )
