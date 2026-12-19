
import requests
import streamlit as st

from config.config import UNSPLASH_ACCESS_KEY


UNSPLASH_URL = (
    "https://api.unsplash.com/search/photos"
)

WIKIPEDIA_URL = (
    "https://en.wikipedia.org/w/api.php"
)

HEADERS = {
    "User-Agent": "AtlasMind-StudentTravelPlanner/1.0"
}


def get_unsplash_image(destination):

    if not UNSPLASH_ACCESS_KEY:
        return None

    try:

        response = requests.get(
            UNSPLASH_URL,
            headers={
                "Authorization": (
                    f"Client-ID {UNSPLASH_ACCESS_KEY}"
                )
            },
            params={
                "query": f"{destination} travel landscape",
                "per_page": 1,
                "orientation": "landscape",
                "content_filter": "high"
            },
            timeout=8
        )

        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            return None

        photo = results[0]

        return {
            "url": photo["urls"]["regular"],
            "photographer": photo["user"]["name"],
            "photographer_url": (
                photo["user"]["links"]["html"]
                + "?utm_source=atlasmind"
                + "&utm_medium=referral"
            ),
            "source": "Unsplash",
            "source_url": (
                "https://unsplash.com/"
                "?utm_source=atlasmind"
                "&utm_medium=referral"
            )
        }

    except (requests.RequestException, KeyError, ValueError):

        return None


def get_wikipedia_image(destination):

    try:

        response = requests.get(
            WIKIPEDIA_URL,
            headers=HEADERS,
            params={
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": destination,
                "gsrlimit": 1,
                "gsrnamespace": 0,
                "prop": "pageimages|info",
                "inprop": "url",
                "pithumbsize": 900,
                "pilicense": "free"
            },
            timeout=8
        )

        response.raise_for_status()

        pages = response.json().get(
            "query", {}
        ).get("pages", {})

        for page in pages.values():

            thumbnail = page.get("thumbnail", {})
            image_url = thumbnail.get("source")

            if image_url:

                return {
                    "url": image_url,
                    "photographer": "",
                    "photographer_url": "",
                    "source": "Wikipedia",
                    "source_url": page.get(
                        "fullurl",
                        "https://en.wikipedia.org/"
                    ),
                    "image_title": page.get("pageimage", "")
                }

        return None

    except (requests.RequestException, KeyError, ValueError):

        return None


@st.cache_data(
    ttl=3600,
    max_entries=500,
    show_spinner=False
)
def get_destination_image(destination):

    destination = destination.strip()

    if not destination:
        return None

    image = get_unsplash_image(destination)

    if image:
        return image

    # Wikipedia results are candidates only.
    # Verify the original file license and
    # attribution before displaying them.

    return None
