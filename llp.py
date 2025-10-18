from google import generativeai as genai
import re

GEMINI_API_KEY = "AIzaSyAcQodMffgVzt-mFd1M1m-tTBUO7MX0wug"  
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-pro")


def clean_code(response_text: str) -> str:
    """
    Remove markdown or code fences (```python ... ```) from model response.
    """
    cleaned = re.sub(r"```(?:python)?", "", response_text)
    cleaned = re.sub(r"```", "", cleaned)
    return cleaned.strip()


def generate_code(question: str, columns: list) -> str:
    """
    Generate Python code using Gemini based on the question and DataFrame columns.
    """
    prompt = f"""
    You are a data expert.
    You are working with a pandas DataFrame with the following columns: {columns}.
    Write valid Python code using pandas only to answer the question below.
    Return only Python code (no explanations).
    The final result should be stored in a variable named 'result'.

    Question: {question}
    """

    try:
        response = model.generate_content(prompt)
        code = ""
        for candidate in response.candidates:
            for part in candidate.content.parts:
                if hasattr(part, "text"):
                    code += part.text

        code = clean_code(code)
        return code

    except Exception as e:
        return f"# Error generating code: {e}"
