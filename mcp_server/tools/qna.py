from server import mcp
from utils.webSearch import webSearch


@mcp.tool()
def qnaTool(query: str):
    """
    Answers a user question by performing a web search using Serper.

    Args:
        query (str): The question or topic the user wants information about.

    Returns:
        str: A concise answer or summary from the top search result.
    """
    result = webSearch(query)

    if not result:
        return "No results found for your query."

    try:
        # Serper typically returns a dictionary with a 'knowledge' or 'organic' snippet
        # Adjust the keys based on your exact Serper response
        if "knowledge" in result and "text" in result["knowledge"]:
            return result["knowledge"]["text"]
        elif "organic" in result and len(result["organic"]) > 0:
            return result["organic"][0].get("snippet") or result["organic"][0].get("title")
        else:
            # fallback: return the full JSON as string if no snippet found
            return str(result)
    except Exception:
        return str(result)
