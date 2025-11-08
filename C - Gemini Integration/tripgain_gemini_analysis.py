import google.generativeai as genai
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
import os

load_dotenv()

# ✅ 1. Configure API key securely (avoid hardcoding in production)
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

for m in genai.list_models():
    print(m.name)

with sync_playwright() as p:
    # ✅ 2. Launch browser (set headless=True for automation)
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://en.wikipedia.org/wiki/Artificial_intelligence")

    # ✅ 3. Extract clean text instead of full HTML
    content = page.inner_text("body")

    # ✅ 4. Initialize Gemini model
    model = genai.GenerativeModel("gemini-2.5-flash")  # ← use correct model name

    # ✅ 5. Use a well-formatted prompt
    prompt = f"""
    Summarize the following Wikipedia article content in 3 to 5 concise bullet points.

    Content:
    {content}

    Format your response exactly like this:
    - Bullet Point 1
    - Bullet Point 2
    - Bullet Point 3
    - Bullet Point 4 (if applicable)
    - Bullet Point 5 (if applicable)

    Insight:
    <single-line analytical insight here>
    """

    # ✅ 6. Generate and capture response
    response = model.generate_content(prompt)

    print("Generated Summary and Insight:")
    print(response.text)

    # ✅ 7. Save output
    with open("summary_output.txt", "w", encoding="utf-8") as f:
        f.write(response.text)

    browser.close()
