# backend/apps/rag/llm_client.py

import json

from django.conf import settings


def _call_openai(prompt: str, system_prompt: str, max_tokens: int = 500) -> str:
    import openai

    try:
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY, timeout=30)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except openai.RateLimitError:
        raise RuntimeError("OpenAI rate limit reached. Try again later.")
    except openai.APITimeoutError:
        raise RuntimeError("OpenAI request timed out.")
    except openai.APIError as e:
        raise RuntimeError(f"OpenAI API error: {str(e)}")


def _call_anthropic(prompt: str, system_prompt: str, max_tokens: int = 500) -> str:
    import anthropic

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=30)
        response = client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text.strip()
    except anthropic.RateLimitError:
        raise RuntimeError("Anthropic rate limit reached. Try again later.")
    except anthropic.APITimeoutError:
        raise RuntimeError("Anthropic request timed out.")
    except anthropic.APIStatusError as e:
        raise RuntimeError(f"Anthropic API error: {str(e)}")


def call_llm(prompt: str, system_prompt: str = "", max_tokens: int = 500) -> str:
    provider = settings.LLM_PROVIDER

    if provider == "openai":
        return _call_openai(prompt, system_prompt, max_tokens)
    elif provider == "anthropic":
        return _call_anthropic(prompt, system_prompt, max_tokens)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


def generate_summary(book) -> str:
    if not book.description and not book.genre:
        return f"{book.title} by {book.author}. No description available."

    system_prompt = (
        "You are a literary analyst. Write concise, accurate book summaries. "
        "Do not invent details not present in the provided information. "
        "Respond with only the summary text, no preamble."
    )

    prompt = (
        f"Write a 3-5 sentence summary for the following book:\n\n"
        f"Title: {book.title}\n"
        f"Author: {book.author}\n"
        f"Genre: {book.genre}\n"
        f"Description: {book.description}\n\n"
        f"Summary:"
    )

    return call_llm(prompt, system_prompt=system_prompt, max_tokens=300)


def classify_genre(book) -> dict:
    system_prompt = (
        "You are a book genre classifier. Respond with JSON only. "
        "No explanation, no markdown, no code fences — raw JSON only."
    )

    prompt = (
        f"Classify the genre for this book and provide a confidence score 0.0-1.0:\n\n"
        f"Title: {book.title}\n"
        f"Author: {book.author}\n"
        f"Scraped Genre: {book.genre}\n"
        f"Description: {book.description}\n\n"
        f'Respond with exactly this JSON format:\n'
        f'{{"genre": "Genre Name", "confidence": 0.95}}'
    )

    raw_response = call_llm(prompt, system_prompt=system_prompt, max_tokens=60)

    try:
        parsed = json.loads(raw_response.strip())
        genre = parsed.get("genre", book.genre or "Unknown")
        confidence = float(parsed.get("confidence", 0.0))
        confidence = max(0.0, min(1.0, confidence))
        return {"genre": genre, "confidence": confidence}
    except (json.JSONDecodeError, TypeError, KeyError, ValueError):
        return {"genre": book.genre or "Unknown", "confidence": 0.0}