from utils.ai_engine import ask_ai

def summarize_text(text, level="short"):
    length_map = {
        "short": "3–4 bullet points",
        "medium": "6–8 bullet points",
        "long": "detailed explanation with headings"
    }

    prompt = f"""
    Summarize the following content into {length_map[level]}.
    Use simple language suitable for students.

    Content:
    {text}
    """

    return ask_ai(prompt, temperature=0.5)