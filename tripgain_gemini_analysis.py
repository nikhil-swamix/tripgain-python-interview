import os
import requests
from google import genai
from bs4 import BeautifulSoup

# Set up your Gemini API key
os.environ["GEMINI_API_KEY"] = "AIzaSyBjWIPCcF0BPu8rrc1DoaaymQZplIlUs1M"

# Initialize the Gemini client
client = genai.Client()

# Fetch and clean webpage content
def fetch_and_clean(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    for script in soup(["script", "style", "nav", "footer"]):
        script.decompose()
    return soup.get_text(separator="\n", strip=True)

# Define the custom prompt
def create_prompt(text):
    return f"""
    Analyze the following webpage content and summarize it into 4 concise bullet points focusing on emerging AI trends, followed by one line that explains what these trends suggest about the future of technology.

    Content:
    {text}
    """

# Main function
def main():
    url = "https://en.wikipedia.org/wiki/Artificial_intelligence"  # Replace with your desired URL
    content = fetch_and_clean(url)
    prompt = create_prompt(content)

    # Send the prompt to Gemini 2.5 Flash
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    # Extract and print the summary and insight
    summary = "\n".join([f"• {point.strip()}" for point in response.text.split("\n")[:5]])
    insight = response.text.split("\n")[5].strip()

    # Print the result
    print("Summary:")
    print(summary)
    print("\nInsight:")
    print(insight)

    # Save the result to a file
    with open("summary_output.txt", "w") as f:
        f.write("Summary:\n")
        f.write(summary)
        f.write("\n\nInsight:\n")
        f.write(insight)

if __name__ == "__main__":
    main()
