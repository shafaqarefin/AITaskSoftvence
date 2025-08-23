import requests
import json


def webSearch(query: str):
    serperKey = 'f0aa1bcd31abbedf5c4f5adf8c5e13344f43d02d'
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

    response = requests.request(
        "POST", url, headers=headers, data=payload).json()

    return response
