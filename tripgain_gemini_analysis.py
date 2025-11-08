#!/usr/bin/env python3
"""
Gemini 2.5 Flash Webpage Analysis Script
Fetches webpage content, cleans it, and uses Gemini API for intelligent summarization
"""

import os
import sys
from google import genai
from google.genai import types
import trafilatura

def fetch_and_clean_webpage(url):
    """
    Fetch webpage content and clean HTML automatically

    Args:
        url: The webpage URL to fetch and analyze

    Returns:
        Cleaned text content from the webpage
    """
    print(f"Fetching content from: {url}")

    # Download the webpage
    downloaded = trafilatura.fetch_url(url)

    if not downloaded:
        raise ValueError(f"Failed to fetch content from {url}")

    # Extract clean text content (removes scripts, navigation, ads, etc.)
    cleaned_text = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        no_fallback=False
    )

    if not cleaned_text:
        raise ValueError("Failed to extract clean content from webpage")

    print(f"Successfully extracted {len(cleaned_text)} characters of clean content\n")
    return cleaned_text

def create_gemini_prompt(content):
    """
    Create a sophisticated prompt for Gemini analysis

    Args:
        content: The cleaned webpage content

    Returns:
        Formatted prompt string
    """
    # Truncate content if too long (Gemini has token limits)
    # ~4 chars per token, leave room for prompt + response
    max_chars = 80000  # Approx 20k tokens for content
    if len(content) > max_chars:
        content = content[:max_chars] + "\n\n[Content truncated for length]"
        print(f"⚠ Content truncated to {max_chars} characters for token limit\n")

    prompt = f"""You are an expert content analyst specializing in technology, business trends, and emerging innovations. Your task is to analyze the following webpage content with precision and insight.

ANALYSIS REQUIREMENTS:
1. Read and comprehend the full scope of the provided content
2. Identify the core themes, key developments, and critical insights
3. Focus on technology trends, societal impact, business implications, or ethical considerations where relevant
4. Synthesize information into a clear, structured format

OUTPUT FORMAT (STRICT - FOLLOW EXACTLY):
Summary:
• [First key point - focus on the most significant finding or trend]
• [Second key point - highlight a major development or statistic]
• [Third key point - identify an important implication or application]
• [Fourth key point - note any challenges, concerns, or debates mentioned]
• [Fifth key point - conclude with a forward-looking observation if applicable]

Insight:
[One concise sentence that interprets the overall narrative, identifies an underlying trend, or explains what these developments suggest about the future direction of the topic]

CONTENT TO ANALYZE:
{content}

Generate the summary and insight now. Remember: The summary should be factual and information-rich. The insight should be interpretive and forward-thinking."""

    return prompt

def analyze_with_gemini(content, api_key=None):
    """
    Send content to Gemini 2.5 Flash for analysis

    Args:
        content: Cleaned webpage content
        api_key: Optional API key (uses GEMINI_API_KEY env var if not provided)

    Returns:
        Gemini's response text
    """
    try:
        # Initialize Gemini client
        if api_key:
            client = genai.Client(api_key=api_key)
        else:
            # Uses GEMINI_API_KEY environment variable
            api_key = os.environ.get('GEMINI_API_KEY')
            if not api_key:
                raise ValueError("GEMINI_API_KEY environment variable not set")
            client = genai.Client(api_key=api_key)

        # Create the analysis prompt
        prompt = create_gemini_prompt(content)

        print("Sending content to Gemini 2.5 Flash for analysis...")

        # Generate content with Gemini 2.5 Flash
        # Increased max_output_tokens to ensure complete response
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,  # Balanced creativity and consistency
                top_p=0.95,
                max_output_tokens=2048,  # Increased from 1024 to allow complete output
                # Add safety settings to reduce blocking
                safety_settings=[
                    types.SafetySetting(
                        category="HARM_CATEGORY_HARASSMENT",
                        threshold="BLOCK_ONLY_HIGH"
                    ),
                    types.SafetySetting(
                        category="HARM_CATEGORY_HATE_SPEECH",
                        threshold="BLOCK_ONLY_HIGH"
                    ),
                    types.SafetySetting(
                        category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                        threshold="BLOCK_ONLY_HIGH"
                    ),
                    types.SafetySetting(
                        category="HARM_CATEGORY_DANGEROUS_CONTENT",
                        threshold="BLOCK_ONLY_HIGH"
                    ),
                ]
            )
        )

        # Check response structure and extract text
        result_text = None

        # Method 1: Try direct text attribute (convenience method)
        if hasattr(response, 'text') and response.text:
            result_text = response.text
            print("✓ Successfully retrieved response\n")
            return result_text

        # Method 2: Extract from candidates
        if hasattr(response, 'candidates') and response.candidates:
            candidate = response.candidates[0]

            # Check finish reason
            if hasattr(candidate, 'finish_reason'):
                finish_reason = str(candidate.finish_reason)
                if 'MAX_TOKENS' in finish_reason:
                    print(f"⚠ Warning: Response hit max tokens limit. Increasing output limit...")
                elif finish_reason not in ['STOP', 'FinishReason.STOP']:
                    print(f"⚠ Warning: Response finished with reason: {finish_reason}")

            # Extract text from content parts
            if hasattr(candidate, 'content') and candidate.content:
                if hasattr(candidate.content, 'parts') and candidate.content.parts:
                    text_parts = []
                    for part in candidate.content.parts:
                        if hasattr(part, 'text') and part.text:
                            text_parts.append(part.text)

                    if text_parts:
                        result_text = '\n'.join(text_parts)
                        print("✓ Successfully extracted response from parts\n")
                        return result_text

        # Method 3: Try response._get_text() method
        if hasattr(response, '_get_text'):
            try:
                result_text = response._get_text()
                if result_text:
                    print("✓ Successfully retrieved response using _get_text()\n")
                    return result_text
            except:
                pass

        # If we get here, we couldn't extract text - show debug info
        print(f"\n⚠ Debug Info:")
        print(f"Response type: {type(response)}")
        if hasattr(response, 'candidates') and response.candidates:
            print(f"Number of candidates: {len(response.candidates)}")
            candidate = response.candidates[0]
            print(f"Candidate finish_reason: {candidate.finish_reason if hasattr(candidate, 'finish_reason') else 'N/A'}")
            print(f"Candidate content: {candidate.content if hasattr(candidate, 'content') else 'N/A'}")
            if hasattr(candidate, 'content') and candidate.content:
                print(f"Content parts: {candidate.content.parts if hasattr(candidate.content, 'parts') else 'N/A'}")

        raise ValueError("Could not extract text from Gemini response. Response may be empty or blocked.")

    except Exception as e:
        print(f"\n✗ Error during Gemini API call: {str(e)}")
        raise

def format_and_save_output(analysis_text, output_file="summary_output.txt"):
    """
    Format the output and save to file

    Args:
        analysis_text: Raw text from Gemini
        output_file: Filename to save output
    """
    if not analysis_text or analysis_text.strip() == "":
        raise ValueError("Analysis text is empty")

    # Display to console
    print("=" * 80)
    print("ANALYSIS RESULT:")
    print("=" * 80)
    print(analysis_text)
    print("=" * 80)

    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(analysis_text)

    print(f"\nOutput saved to: {output_file}")

def main():
    """
    Main execution function
    """
    # Available URLs for analysis
    urls = {
        '1': 'https://en.wikipedia.org/wiki/Artificial_intelligence',
        '2': 'https://www.bbc.com/news/technology',
        '3': 'https://edition.cnn.com/business'
    }

    print("=" * 80)
    print("GEMINI 2.5 FLASH WEBPAGE ANALYSIS")
    print("=" * 80)
    print("\nAvailable URLs:")
    print("1. Wikipedia - Artificial Intelligence")
    print("2. BBC News - Technology")
    print("3. CNN - Business")
    print()

    # URL selection (or use first one by default)
    choice = input("Select URL (1-3) or press Enter for default [1]: ").strip() or '1'

    if choice not in urls:
        print(f"Invalid choice. Using default URL.")
        choice = '1'

    selected_url = urls[choice]

    try:
        # Step 1: Fetch and clean webpage content
        cleaned_content = fetch_and_clean_webpage(selected_url)

        # Step 2: Analyze with Gemini
        analysis = analyze_with_gemini(cleaned_content)

        # Step 3: Format and save output
        format_and_save_output(analysis)

        print("\n✓ Analysis completed successfully!")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
