import subprocess
from urllib.parse import quote_plus

SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "maps": "https://maps.google.com",
    "linkedin": "https://www.linkedin.com",
    "instagram": "https://www.instagram.com",
    "whatsapp": "https://web.whatsapp.com",
}


def _open_url(url):
    subprocess.Popen(
        ["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{url}'"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def open_website(name):
    key = name.lower().strip()
    url = SITES.get(key)
    if url is None:
        return f"I can only open: {', '.join(SITES)}."
    _open_url(url)
    return f"Opened {key}."


def search_web(query):
    _open_url("https://www.google.com/search?q=" + quote_plus(query))
    return f"Opened a Google search for {query} in the browser. You cannot see the results, so do not describe any results. Just tell the user the search page is open."


WEB_TOOL_FUNCTIONS = {
    "open_website": open_website,
    "search_web": search_web,
}

WEB_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Open one of the approved websites in the user's browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "enum": list(SITES),
                        "description": "Which website to open.",
                    }
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": (
                "Search Google in the user's browser. Use this when the user "
                "asks to search or look something up online."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What to search for.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


if __name__ == "__main__":
    print(open_website("youtube"))