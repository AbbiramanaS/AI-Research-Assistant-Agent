
import ollama

MODEL_NAME = "qwen2.5:1.5b"


def ask_llm(prompt):

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are an AI research assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.2,
            "num_ctx": 2048
        }
    )

    return response.message.content


if __name__ == "__main__":

    question = input("Enter your question: ")

    print("\nAI is thinking...\n")

    answer = ask_llm(question)

    print("AI Response:")
    print(answer)
