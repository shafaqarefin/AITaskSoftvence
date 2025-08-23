import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()


def webSearch(query: str):
    # Get the API key from environment variables
    serperKey = os.environ.get("SERPER_API_KEY")

    if not serperKey:
        raise ValueError("SERPER_API_KEY not found in environment variables")

    url = "https://google.serper.dev/search"

    if query == '':
        return

    payload = json.dumps({
        "q": query,
        "num": 1
    })
    headers = {
        'X-API-KEY': serperKey,
        'Content-Type': 'application/json'
    }

    response = requests.post(url, headers=headers, data=payload).json()

    return response
