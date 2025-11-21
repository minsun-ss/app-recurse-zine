import datetime
import logging
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Optional
from urllib.parse import unquote, urljoin, urlparse

import click
import emoji
from bs4 import BeautifulSoup
from weasyprint import HTML

from rccheckinzine.constants import HTML_FOLDER_PATH, IMAGES_FOLDER_PATH, ZULIP_CLIENT
from rccheckinzine.util.html import generate_body, generate_pdf_cover
from rccheckinzine.util.recurse import process_batch
from rccheckinzine.util.zulip import (
    get_raw_messages,
    purge_stray_empty_paragraph_tags,
    rewrite_emojis_to_links,
    rewrite_links_to_footnotes,
    rewrite_span_emojis,
    rewrite_user_uploads,
    rewrite_zulip_uploads,
    strip_image_text,
    strip_internal_uri_links,
)

logger = logging.getLogger(__name__)


def process_checkins(messages: list, id: str, for_print: bool = False) -> list[dict]:
    """These should process the checkins by:
    - saving fa local copy of content
    - rewriting html as needed

    Returns:
        cleaned and stripped content
    """
    new_content = []
    for message in messages:
        processed_message = {}
        content = message.get("content", "")
        if not content:
            continue

        if for_print:
            content = rewrite_user_uploads(content, id)
            content = rewrite_zulip_uploads(content, id)
            content = rewrite_emojis_to_links(content, id)
            content = rewrite_span_emojis(content)
            content = strip_internal_uri_links(content)
            content = rewrite_links_to_footnotes(content)
            content = strip_image_text(content)
            content = purge_stray_empty_paragraph_tags(content)
        else:
            content = rewrite_user_uploads(content, id)
            content = rewrite_zulip_uploads(content, id)
            content = rewrite_emojis_to_links(content, id)
            content = rewrite_span_emojis(content)
            content = strip_internal_uri_links(content)
            content = strip_image_text(content)
            content = purge_stray_empty_paragraph_tags(content)

        processed_message["content"] = content
        processed_message["timestamp"] = datetime.datetime.fromtimestamp(
            message.get("timestamp")
        )
        processed_message["sender"] = message["sender_full_name"]
        new_content.append(processed_message)
    return new_content


def get_checkin(username: str, print_size: str, for_print: bool) -> tuple[HTML, str]:
    messages, id = get_raw_messages(username)
    username = username.replace(" ", "_").lower()

    if messages:
        processed_messages = process_checkins(messages, id, for_print=for_print)
    else:
        processed_messages = []

    pdf_filepath = HTML_FOLDER_PATH + "/" + f"{username}.pdf"
    content = generate_body(processed_messages, print_size, for_print)

    if not for_print:
        uname = processed_messages[0]["sender"]
        uname, batch = process_batch(uname)
        cover, back = generate_pdf_cover(print_size, uname, batch)
        documents = [html.render() for html in [cover, content, back]]
        all_pages = [page for doc in documents for page in doc.pages]
        content = documents[0].copy(all_pages)

    return content, id


def generate_pdf(username, content, id) -> str:
    pdf_filepath = f"{HTML_FOLDER_PATH}/{username.lower().replace(' ', '')}.pdf"
    content.write_pdf(pdf_filepath, pdf_variant="pdf/a-2u")
    cleanup_data(id)
    return pdf_filepath


def flatten_pdf(filepath: str) -> str:
    """Flattens the pdf specific to the Lulu requirements (no transparency in pdf, embedded fonts).

    Args:
        filepath: location of the pdf

    Returns:
        filepath of the flattened pdf
    """
    new_file = filepath.replace(".pdf", "-flat.pdf")

    subprocess.run(
        [
            "gs",
            "-dNOPAUSE",
            "-dBATCH",
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.3",
            "-dPDFSETTINGS=/prepress",
            f"-sOutputFile={new_file}",
            f"{filepath}",
        ]
    )

    return new_file


def cleanup_data(requestID: str):
    """Given a request ID, purge everything inside the container."""
    logger.info("Cleaning up the folder at %s", requestID)

    path_to_delete = Path(HTML_FOLDER_PATH) / IMAGES_FOLDER_PATH / requestID
    logger.info("Purging %s", path_to_delete)
    try:
        shutil.rmtree(path_to_delete)
    except Exception as e:
        logger.warning("%s: There appears to be no img file to purge here", e)


def cleanup_pdf(filepath: str):
    """Given a filepath, purge the file inside the container."""
    logger.info("Cleaning up the file at %s", filepath)
    Path(filepath).unlink()
