import requests
from bs4 import BeautifulSoup

def fetch_and_clean(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    # Remove unwanted elements
    for script in soup(['script', 'style', 'nav', 'footer']):
        script.decompose()

    # Extract and clean text
    text = ' '.join(soup.stripped_strings)
    return text

url = 'https://en.wikipedia.org/wiki/Artificial_intelligence'
cleaned_text = fetch_and_clean(url)
 

import os
from google import genai

# Set your API key
os.environ["GEMINI_API_KEY"] = "AIzaSyAcQodMffgVzt-mFd1M1m-tTBUO7MX0wug"

client = genai.Client()

# Define your custom prompt
prompt = f"""
Summarize the following content in 3–5 bullet points and provide one short analytical insight:

{cleaned_text}
"""

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
)

# Extract summary and insight
summary = response.text.split("Insight:")[0].strip()
insight = response.text.split("Insight:")[1].strip()

# Format the output
formatted_output = f"Summary:\n{summary}\n\nInsight:\n{insight}"

# Print the result
print(formatted_output)

# Save to file
with open("summary_output.txt", "w") as file:
    file.write(formatted_output)
