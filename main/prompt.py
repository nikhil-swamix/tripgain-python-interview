from google import generativeai as genai
import re

GEMINI_API_KEY = 'AIzaSyB411MjZHCOxuwKsclLA_8_NsL3qSEJJfo'
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.5-pro')

def clean_code(response_text: str) -> str:
    if not response_text:
        return ""
    cleaned = re.sub(r"```(?:python)?", "", response_text, flags=re.IGNORECASE)
    cleaned = re.sub(r"```", "", cleaned)
    cleaned = re.sub(r"^[\"']{3}|[\"']{3}$", "", cleaned.strip())
    return cleaned.strip()

def generate_code(question: str, columns: list) -> str:
    prompt = f"""You are a data expert.
    You are working with a pandas DataFrame with the following columns: {columns}.
    Answer the user's question by writing valid Python code using pandas only.
    Return only the code, and store the final result in a variable called 'result'.
    Question: {question}
    """
    response = model.generate_content(prompt)
    code = clean_code(response.text)
    return code
