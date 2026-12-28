from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from . import __version__, settings
from .logger import logging


def _legacy_title(response):
    # DNAS 1.x puts the title last. Commas in the title are part of the name.
    soup = BeautifulSoup(response.content, "html.parser")
    text = (soup.body or soup).get_text()
    fields = text.strip().split(",", 6)
    if len(fields) == 7 and fields[1].strip() == "1":
        return fields[6]
    return None


def _stats_title(response):
    stats = response.json()
    if isinstance(stats, dict) and stats.get("streamstatus") in (1, "1"):
        return stats.get("songtitle")
    return None


def scraper():
    url = settings.config["shoutcast"]["url"]
    try:
        legacy = urlsplit(url).path.endswith("/7.html")
        # Some DNAS 1.x servers only serve the status page to browser-like clients.
        headers = None
        if legacy:
            headers = {
                "User-Agent": f"Mozilla/5.0 (compatible; StreamCables/{__version__})"
            }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        if legacy:
            title = _legacy_title(response)
        else:
            title = _stats_title(response)
    except (requests.RequestException, ValueError):
        logging.warning("[shoutcast] could not read stream status, skipping this poll")
        return None

    if not isinstance(title, str) or not title.strip():
        logging.warning("[shoutcast] no current title, skipping this poll")
        return None

    now = " ".join(title.split())
    return {"now": now, "hash": hash(now)}


def register():
    logging.info("[shoutcast] reader registered.")
    return scraper
