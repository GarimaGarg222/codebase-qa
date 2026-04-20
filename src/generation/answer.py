import os
from groq import Groq
from dotenv import load_dotenv
from src.retrieval.retriever import retrieve, format_context

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert code assistant helping developers understand a codebase.

You will be given:
1. A user's question about the codebase
2. Relevant code chunks retrieved from the codebase

Your job is to:
- Answer the question clearly and accurately based on the code
- Always mention specific file names and line numbers
- Explain what the code does in plain English
- Point the developer to exactly where they should look
- If you're unsure, say so — don't hallucinate

Format your response as:
## Answer
[Clear explanation]

## Relevant Files
[List of files with line numbers]

## Code Explanation
[Explain what the key code does]

## Next Steps
[What the developer should do or look at next]
"""


def answer_question(query: str, chat_history: list = None) -> dict:
    # Step 1: Retrieve fewer chunks
    chunks = retrieve(query, top_k=3)
    
    # Step 2: Truncate chunks to save tokens
    for chunk in chunks:
        chunk["content"] = chunk["content"][:300]
    
    context = format_context(chunks)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if chat_history:
        messages.extend(chat_history[-4:])  # reduced from 6 to 4

    user_message = f"""Question: {query}

Code context:
{context}

Answer based on the code above."""

    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.2,
        max_tokens=800,
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "sources": chunks,
        "tokens_used": response.usage.total_tokens,
    }


def answer_question_stream(query: str, chat_history: list = None):
    """Streaming version — yields tokens as they arrive."""
    chunks = retrieve(query, top_k=3)
    context = format_context(chunks)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if chat_history:
        messages.extend(chat_history[-6:])

    user_message = f"""Question: {query}

Here are the most relevant code chunks from the codebase:

{context}

Please answer the question based on these code chunks."""

    messages.append({"role": "user", "content": user_message})

    stream = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.2,
        max_tokens=1500,
        stream=True,
    )

    for chunk_data in stream:
        delta = chunk_data.choices[0].delta
        if delta.content:
            yield delta.content, chunks  # yield text + sources
