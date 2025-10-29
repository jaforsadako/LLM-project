import wikipedia  # For fetching Wikipedia summaries and page URLs
from ddgs import DDGS  # DuckDuckGo search library
from datetime import datetime  # For timestamping saved research

# --------------- DuckDuckGo Search Tool ----------------
def search_tool(query, max_results=3):
    """
    Searches DuckDuckGo for the given query.
    Returns a combined text snippet and a list of URLs.
    """
    with DDGS() as ddgs:  # Initialize DuckDuckGo search session
        results = ddgs.text(query, max_results=max_results)  # Get search results
        urls = []      # List to store URLs
        snippets = []  # List to store snippets of text
        for r in results:  # Loop through each result
            urls.append(r.get('href', ''))      # Extract URL, default empty string if missing
            snippets.append(r.get('body', ''))  # Extract text snippet
        combined = "\n".join(snippets)  # Combine all snippets into one string
        return combined, urls  # Return combined text and list of URLs

# --------------- Wikipedia Tool ----------------
def wiki_tool(topic):
    """
    Fetches a brief summary and URL from Wikipedia for a given topic.
    Handles disambiguation and general errors.
    """
    try:
        summary = wikipedia.summary(topic, sentences=3)  # Get first 3 sentences of summary
        url = wikipedia.page(topic).url  # Get the Wikipedia page URL
        return summary, [url]  # Return summary and URL in a list
    except wikipedia.exceptions.DisambiguationError as e:  # Topic has multiple possible pages
        return f"Disambiguation error: {e}", []  # Return error message and empty list
    except Exception as e:  # Catch all other errors
        return f"Error fetching Wikipedia: {e}", []  # Return error message and empty list

# --------------- Save Tool ----------------
def save_tool(topic, summary, sources, tools_used, filename="research_output.txt"):
    """
    Appends the research summary to a text file with timestamp.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Current date and time
    with open(filename, "a", encoding="utf-8") as f:  # Open file in append mode
        f.write(f"Timestamp: {timestamp}\n")  # Write timestamp
        f.write(f"Topic: {topic}\n")  # Write topic
        f.write(f"Summary: {summary}\n")  # Write summary
        f.write(f"Sources: {sources}\n")  # Write list of sources
        f.write(f"Tools Used: {tools_used}\n")  # Write list of tools used
        f.write("-" * 50 + "\n")  # Separator for readability
    return filename  # Return the filename where data was saved
