import os

def generate_answer(question, context):
    """Use OpenAI only when an API key is configured; otherwise provide a safe extractive fallback."""
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
            response = client.chat.completions.create(
                model=model,
                temperature=0.2,
                messages=[
                    {"role": "system", "content": (
                        "You are a patient study assistant. Explain in simple language. "
                        "Use the supplied study context. If it does not contain the answer, say so. "
                        "Do not invent citations or facts."
                    )},
                    {"role": "user", "content": f"Study context:\n{context}\n\nQuestion: {question}"}
                ]
            )
            return response.choices[0].message.content or "The model returned an empty answer."
        except Exception as exc:
            return ("The LLM request failed, so here are the retrieved notes instead. "
                    f"Check your API key, model access and internet connection. Error: {exc}\n\n{context}")
    return ("No LLM API key is configured, so this is a retrieval-only response. "
            "Read the relevant passage below and use it to answer the question:\n\n" + context)
