import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("API_KEY")


url = "https://en.wikipedia.org/wiki/Artificial_intelligence"
html = requests.get(url).text

soup = BeautifulSoup(html, "html.parser")
for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
    tag.decompose()

cleaned_text = ' '.join(soup.get_text().split())


prompt = f"""
Analyze the following webpage content about artificial intelligence.
Summarize the key points in 3-5 concise bullet points focusing on current trends,
societal impact, and innovation. Then write ONE single-line analytical insight that
interprets what these trends imply about the near future of AI.

Content:
{cleaned_text}
"""

model = genai.GenerativeModel("gemini-2.5-flash")
response = model.generate_content(prompt)
summary_output = response.text


with open("summary_output.txt", "w", encoding="utf-8") as f:
    f.write(summary_output)

print(summary_output)
