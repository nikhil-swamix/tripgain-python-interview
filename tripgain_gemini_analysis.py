import google.generativeai as genai
import requests
from bs4 import BeautifulSoup
import re
import os

def get_gemini_model():
    """
    Configures and returns a Gemini 2.5 Flash model.
    Reads the API key from the 'api_key.txt' file.
    """
    try:
        with open('api_key.txt', 'r') as f:
            API_KEY = f.read().strip()
            
        if not API_KEY:
            print("Error: 'api_key.txt' is empty.")
            return None

        genai.configure(api_key=API_KEY)
        
        # As requested, using Gemini 2.5 Flash
        # We know this is on your account from our 'list_models' test
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        return model

    except FileNotFoundError:
        print("Error: 'api_key.txt' not found. Please create it and paste your key inside.")
        return None
    except Exception as e:
        print(f"Error configuring Gemini: {e}")
        return None

def fetch_and_clean_webpage(url: str) -> str:
    """
    (Q1/Q2) Fetches a webpage and cleans it of all HTML, scripts, and nav.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Raises an error for bad responses (4xx, 5xx)

        soup = BeautifulSoup(response.text, 'html.parser')

        # (Q1) Remove scripts, navigation, and other irrelevant text
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'form']):
            element.extract()
        
        # Get all text
        text = soup.get_text(separator=' ', strip=True)
        
        # Clean up excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text

    except requests.exceptions.RequestException as e:
        print(f"Error fetching webpage: {e}")
        return ""

def create_prompt(content: str) -> str:
    """
    (Q3) Creates a well-structured prompt for the Gemini API.
    """
    # This prompt is designed to be specific and avoid generic summarization.
    # It sets a persona ("senior technology analyst") and a strict output format.
    
    prompt = f"""
    You are a senior technology analyst. Your task is to analyze the following webpage content, which has been automatically extracted and cleaned.
    
    Focus on the core concepts, their relationships, and the broader implications.
    
    Your response MUST strictly follow this format:
    1. A 'Summary:' section with 3-5 concise bullet points.
    2. An 'Insight:' section with one single, sharp analytical insight about the overarching theme or trend.
    
    Do not add any other text, preambles, or conversational filler.
    
    Here is the format to follow:
    Summary:
    • [Bullet point 1]
    • [Bullet point 2]
    • [Bullet point 3]
    
    Insight:
    [Your single, concise analytical insight.]
    
    Here is the content:
    ---
    {content[:10000]} 
    ---
    """
    # Note: We slice the content[:10000] to avoid exceeding token limits
    return prompt

def get_analysis(model, prompt: str) -> str:
    """
    Sends the prompt to the Gemini model and returns the text response.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generating content from Gemini: {e}")
        return "Error: Could not retrieve analysis."

# --- Main Execution ---
if __name__ == "__main__":
    # Select the URL to analyze
    # Wikipedia is the most stable and least likely to have anti-scraping measures.
    url_to_analyze = "https://en.wikipedia.org/wiki/Artificial_intelligence"
    # url_to_analyze = "https://www.bbc.com/news/technology" 
    # url_to_analyze = "https://edition.cnn.com/business"
    
    model = get_gemini_model()
    
    if model:
        print(f"Fetching and cleaning content from: {url_to_analyze}")
        cleaned_content = fetch_and_clean_webpage(url_to_analyze)
        
        if cleaned_content:
            print("Content fetched. Sending to Gemini for analysis...")
            
            # (Q3) Create the custom prompt
            final_prompt = create_prompt(cleaned_content)
            
            # (Q1/Q2) Get the result
            analysis_result = get_analysis(model, final_prompt)
            
            # (Q2) Display output in the exact required format
            print(analysis_result)
            
            # (Q2) Save the output to a file
            try:
                with open("summary_output.txt", "w", encoding="utf-8") as f:
                    f.write(analysis_result)
                print("\nSuccessfully saved to summary_output.txt")
            except Exception as e:
                print(f"\nError saving to file: {e}")
        else:
            print("Could not fetch content. Exiting.")