import json
import logging
from pathlib import Path
from typing import Optional

import zulip

logger = logging.getLogger(__name__)

# Pass the path to your zuliprc file here or use env variables instead;
# missing env variables should make this raise an error
if Path("zuliprc").exists():
    ZULIP_CLIENT: zulip.Client = zulip.Client(config_file="./zuliprc")
else:
    ZULIP_CLIENT: zulip.Client = zulip.Client()

ZULIP_STREAM = "checkins"  # channel
ZULIP_TOPIC = "Aidan Strong"  # thread
ZULIP_SITE = "https://recurse.zulipchat.com"
ZULIP_EMOJI_SITE = "https://avatars.zulip.com"
ZULIP_EMOJI_JSON = (
    "https://recurse.zulipchat.com/static/generated/emoji/emoji_codes.json"
)
ZULIP_CONTENT_SITE = "https://uploads.zulipusercontent.net/"
ZULIP_MAX_MESSAGES_RETRIEVED = 5000

DEFAULT_BYTE_CHUNK = 8192

HTML_FOLDER_PATH = "html"
IMAGES_FOLDER_PATH = "imgs"

# prints are done with for bleed added
# https://assets.lulu.com/media/guides/en/lulu-book-creation-guide.pdf
# page 11
BOOK_DIMENSIONS_MM = {
    "print": {
        "US Trade": {
            "width": 159,
            "height": 235,
            "margin-top": 17,
            "margin-bottom": 25,
            "rp-margin-left": 25,
            "rp-margin-right": 19,
            "lp-margin-left": 19,
            "lp-margin-right": 25,
            "font-family": '"Noto Serif", serif',
        },
        "A5": {
            "width": 154,
            "height": 216,
            "margin-top": 17,
            "margin-bottom": 25,
            "rp-margin-left": 25,
            "rp-margin-right": 17,
            "lp-margin-left": 17,
            "lp-margin-right": 25,
            "font-family": '"Noto Serif", serif',
        },
        "US Letter": {
            "width": 222,
            "height": 286,
            "margin-top": 17,
            "margin-bottom": 25,
            "rp-margin-left": 25,
            "rp-margin-right": 19,
            "lp-margin-left": 19,
            "lp-margin-right": 25,
            "font-family": '"Noto Serif", serif',
        },
    },
    "pdf": {
        "US Trade": {
            "width": 152.4,
            "height": 228.6,
            "margin-top": 13,
            "margin-bottom": 15,
            "rp-margin-left": 15,
            "rp-margin-right": 15,
            "lp-margin-left": 15,
            "lp-margin-right": 15,
            "font-family": '"Noto Sans", sans-serif',
        },
        "A5": {
            "width": 148,
            "height": 210,
            "margin-top": 13,
            "margin-bottom": 15,
            "rp-margin-left": 15,
            "rp-margin-right": 15,
            "lp-margin-left": 15,
            "lp-margin-right": 15,
            "font-family": '"Noto Sans", sans-serif',
        },
        "US Letter": {
            "width": 215.9,
            "height": 279.4,
            "margin-top": 17,
            "margin-bottom": 19,
            "rp-margin-left": 19,
            "rp-margin-right": 19,
            "lp-margin-left": 19,
            "lp-margin-right": 19,
            "font-family": '"Noto Sans", sans-serif',
        },
        "A6": {
            "width": 105,
            "height": 148,
            "margin-top": 10,
            "margin-bottom": 13,
            "rp-margin-left": 13,
            "rp-margin-right": 13,
            "lp-margin-left": 13,
            "lp-margin-right": 13,
            "font-family": '"Noto Sans", sans-serif',
        },
    },
}

# inside print margins to account for additional pages
# https://assets.lulu.com/media/guides/en/lulu-book-creation-guide.pdf
# page 9
LULU_TOTAL_INSIDE_GUTTER_INSIDE_MM = {60: 13, 150: 16, 400: 25, 600: 29, "Other": 32}

# this gets the realm emoji
REALM_EMOJI = ZULIP_CLIENT.get_realm_emoji()

if REALM_EMOJI.get("result", "failure") == "success":
    REALM_EMOJI = {
        v["name"]: v["source_url"]
        for k, v in REALM_EMOJI["emoji"].items()
        if v["deactivated"] == False
    }


try:
    with open("template/base/emoji_codes.json", "r") as f:
        UNICODE_EMOJI = json.loads(f.read()).get("name_to_codepoint", {})
except:
    logger.warn("UNICODE_EMOJI data is missing.")
    UNICODE_EMOJI = {}
