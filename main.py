import os
from dotenv import load_dotenv  # For loading environment variables from a .env file
from pydantic import BaseModel  # For creating structured data models
from tools import search_tool, wiki_tool, save_tool  # Custom utility tools for search, wiki, and saving
from anthropic import Anthropic  # LLM client (Claude model) from Anthropic

# ----------------- Load Environment Variables -----------------
load_dotenv()  # Load environment variables from .env file
ANTHROPY_API_KEY = os.getenv("ANTHROPY_API_KEY")  # Get API key for Anthropic LLM

# ----------------- Pydantic Model -----------------
# Define a structured response model for research output
class ResearchResponse(BaseModel):
    topic: str           # Research topic
    summary: str         # Concise summary of the topic
    sources: list[str]   # List of sources used
    tools_used: list[str]  # List of tools used to gather information

# ----------------- LLM Setup -----------------
client = Anthropic(api_key=ANTHROPY_API_KEY)  # Initialize Anthropic client with API key

# Function to generate a concise summary using the LLM
def summarize_with_llm(topic, content):
    prompt = f"""
You are an expert research assistant.
Please provide a concise summary of the following content about "{topic}":
{content}
Respond only with the summary.
"""
    # Call Claude model to generate summary
    response = client.completions.create(
        model="claude-2",           # Using Claude-2 model
        prompt=prompt,
        max_tokens_to_sample=300     # Limit response length
    )
    return response.completion.strip()  # Return the summary text

# ----------------- Main Program -----------------
def main():
    topic = input("What can I help you research? ").strip()  # Ask user for research topic
    tools_used = []     # Track which tools were used
    sources = []        # Track all sources
    collected_content = ""  # Store all gathered text content

    # ----- Step 1: Wikipedia -----
    wiki_summary, wiki_sources = wiki_tool(topic)  # Use wiki_tool to get summary and sources
    if wiki_summary:
        collected_content += wiki_summary + "\n"  # Add wiki content to collected text
        tools_used.append("wiki")                # Record that wiki tool was used
        sources.extend(wiki_sources)            # Add wiki sources to list

    # ----- Step 2: DuckDuckGo Search -----
    search_summary, search_sources = search_tool(topic)  # Use search_tool to get more info
    if search_summary:
        collected_content += search_summary + "\n"  # Add search content to collected text
        tools_used.append("search")                 # Record that search tool was used
        sources.extend(search_sources)             # Add search sources to list

    # ----- Step 3: Generate LLM Summary -----
    final_summary = summarize_with_llm(topic, collected_content)  # Get concise summary from LLM

    # ----- Step 4: Structure Response -----
    response = ResearchResponse(
        topic=topic,
        summary=final_summary,
        sources=sources,
        tools_used=tools_used
    )

    # ----- Step 5: Output and Save -----
    print("\n--- Research Summary ---")
    print(response.json(indent=2))  # Print structured JSON summary
    save_tool(topic, final_summary, sources, tools_used)  # Save summary to file
    print(f"\n✅ Saved to research_output.txt")  # Confirm save

# Run main function if script is executed directly
if __name__ == "__main__":
    main()
