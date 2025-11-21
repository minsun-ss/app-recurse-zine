import logging
import subprocess
from pathlib import Path

from weasyprint import HTML

from rccheckinzine.constants import (
    BOOK_DIMENSIONS_MM,
    LULU_TOTAL_INSIDE_GUTTER_INSIDE_MM,
)

logger = logging.getLogger(__name__)


def get_dimensions(page_size: str, for_print: bool) -> dict:
    """Does a check for valid print size existence. If so, returns the
    print dimensions.

    Args:
        page_size: print size to be used
        for_print: True if publication is meant for print, False otherwise
    """
    print_type = "print" if for_print else "pdf"

    if page_size not in BOOK_DIMENSIONS_MM[print_type]:
        raise ValueError(
            f"Invalid page size to generate a Lulu {print_type} book. Valid sizes are: {list(BOOK_DIMENSIONS_MM[print_type].keys())}"
        )
    else:
        return BOOK_DIMENSIONS_MM[print_type][page_size]


def generate_print_cover(
    page_size: str, user_name: str, batch: str, num_pages: int
) -> HTML:
    """Generates an appropriately sized front and back cover, suitable for Lulu printing. Throws an error if you do not have enough pages to generate a test paperback book.

    Args:
        page_size: valid page size for print
        user_name: plain text name of the checkins
        batch: recurse batch user_name belongs to (currently, that is)
        num_pages: number of pages expected of the pdf
    """
    if num_pages < 32:
        raise ValueError(
            "Insufficient number of pages (minimum: 32) to generate a paperback Lulu print."
        )

    dimensions = get_dimensions(page_size, for_print=True)
    cover_width_mm = dimensions["width"]
    back_width_mm = dimensions["width"]
    spine_width_mm = calculate_spine_width_mm(num_pages)

    book_height_mm = dimensions["height"]
    book_width_mm = cover_width_mm + spine_width_mm + back_width_mm

    html_str = f"""<!DOCTYPE html>
    <html>
    <head>
        <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono&display=swap" rel="stylesheet">

        <style>
        @page {{
            size: {book_width_mm}mm {book_height_mm}mm;
            margin: 0;
        }}


        body {{
            margin: 0;
            width: {book_width_mm}mm;
            height: {book_height_mm}mm;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: flex-end;
            background: linear-gradient(
            to bottom,
            #3dc06c 0%,
            #3dc06c 75%,
            #ffffff 75%,
            #ffffff 100%
            );

        }}

        h1{{
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: 30pt;
            color: #2a2d2d;
            border: none;
            text-align: right;
            line-height: 1.5;
        }}

        h2.cover {{
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: 16pt;
            color: #2a2d2d;
            border: none;
            text-align: right;
            line-height: 1.2;
        }}

        h2.back {{
            padding-top: 10pt;
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: 16pt;
            color: #2a2d2d;
            border: none;
            text-align: left;
            line-height: 1.2;
        }}

        img {{
            display: block;
            border: none;
            background: transparent;
        }}


        .front-cover {{
            margin-top: auto;
            padding-right: 40px;
            padding-top: 40px;
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: flex-end;
        }}

        .back-cover {{
            margin-top: auto;
            padding-left: 40px;
            padding-bottom: 40px;
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            align-self: flex-start;
        }}

        </style>
    </head>
    <body>
        <div class="front-cover">
            <h1>{user_name}</h1>
            <h2 class="cover">{batch}</h2>
            <h2 class="cover">397 Bridge St, Brooklyn, NY</h2>
        </div>
        <div class="back-cover">
            <img src="template/base/recurse.png" />
            <h2 class="back">Never Graduate</h2>
        </div>

    </body>
    </html>
    """
    basepath = Path.cwd().as_uri() + "/"
    return HTML(string=html_str, base_url=basepath)


def generate_pdf_cover(page_size: str, user_name: str, batch: str) -> tuple[HTML, HTML]:
    """Generates an appropriately sized front and back cover, suitable for pdf storage. Returns front and back pages as separate HTML files.

    Args:
        page_size: print sizing
        user_name: user name to display
        batch: recurse batch that user name is in

    """
    dimensions = get_dimensions(page_size, for_print=False)

    pdf_width_mm = dimensions["width"]
    pdf_height_mm = dimensions["height"]

    if page_size in ("A6"):
        h1_font_size = "24pt"
        h2_font_size = "14pt"
        padding = "20px"
    else:
        h1_font_size = "30pt"
        h2_font_size = "16pt"
        padding = "40px"

    html_str = f"""<!DOCTYPE html>
    <html>
    <head>
        <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono&display=swap" rel="stylesheet">

        <style>
        @page {{
            size: {pdf_width_mm}mm {pdf_height_mm}mm;
            margin: 0;
        }}

        body {{
            margin: 0;
            width: {pdf_width_mm}mm;
            height: {pdf_height_mm}mm;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: flex-end;
            background: linear-gradient(
            to bottom,
            #3dc06c 0%,
            #3dc06c 75%,
            #ffffff 75%,
            #ffffff 100%
            );
        }}

        h1{{
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: {h1_font_size};
            color: #2a2d2d;
            border: none;
            text-align: right;
            line-height: 1.5;
        }}

        h2.cover {{
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: {h2_font_size};
            color: #2a2d2d;
            border: none;
            text-align: right;
            line-height: 1.2;
        }}

        h2.back {{
            padding-top: 10pt;
            margin: 0;
            font-family: "Jetbrains Mono", monospace;
            font-size: {h2_font_size};
            color: #2a2d2d;
            border: none;
            text-align: left;
            line-height: 1.2;
        }}

        img {{
            display: block;
            border: none;
            background: transparent;
        }}

        .front-cover {{
            margin-top: auto;
            padding-right: {padding};
            padding-top: {padding};
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: flex-end;
            page-break-after: always;
        }}

        .back-cover {{
            margin-top: auto;
            padding-left: {padding};
            padding-bottom: {padding};
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            align-self: flex-start;
        }}

        </style>
    </head>
    """

    cover_html = f"""
    <body>
        <div class="front-cover">
            <h1>{user_name}</h1>
            <h2 class="cover">{batch}</h2>
            <h2 class="cover">397 Bridge St, Brooklyn, NY</h2>
        </div>
    </body>
    </html>
    """

    back_html = f"""
    <body style="align-items: flex-start; justify-content: flex-end;">
        <div class="back-cover">
            <img src="template/base/recurse.png" />
            <h2 class="back">Never Graduate</h2>
        </div>

    </body>
    </html>
    """

    basepath = Path.cwd().as_uri() + "/"
    return HTML(string=(html_str + cover_html), base_url=basepath), HTML(
        string=(html_str + back_html), base_url=basepath
    )


def calculate_spine_width_mm(num_pages: int) -> float:
    """Calculates width of paperback spine based on number of pages. See page 13 of https://assets.lulu.com/media/guides/en/lulu-book-creation-guide.pdf"""
    return (num_pages / 17.48) + 1.524


def generate_body(messages: list[dict], page_size: str, for_print: bool) -> HTML:
    """Generates the body from an already processed set of messages."""
    dimensions = get_dimensions(page_size, for_print=for_print)
    pdf_width_mm = dimensions["width"]
    pdf_height_mm = dimensions["height"]

    page_number_left = "bottom-left" if for_print else "bottom-center"
    page_number_right = "bottom-right" if for_print else "bottom-center"

    html_str = f"""<!DOCTYPE html>
    <html>
    <head>
        <link rel="stylesheet" href="../template/base/print.css">
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.25/dist/katex.min.css" integrity="sha384-WcoG4HRXMzYzfCgiyfrySxx90XSl2rxY5mnVY5TwtWE6KLrArNKn0T/mOgNL0Mmi" crossorigin="anonymous">

        <!-- The loading of KaTeX is deferred to speed up page rendering -->
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.25/dist/katex.min.js" integrity="sha384-J+9dG2KMoiR9hqcFao0IBLwxt6zpcyN68IgwzsCSkbreXUjmNVRhPFTssqdSGjwQ" crossorigin="anonymous"></script>

        <!-- To automatically render math in text elements, include the auto-render extension: -->
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.25/dist/contrib/auto-render.min.js" integrity="sha384-hCXGrW6PitJEwbkoStFjeJxv+fSOOQKOPbJxSfM6G5sWZjAyWhXiTIIAmQqnlLlh" crossorigin="anonymous"
            onload="renderMathInElement(document.body);"></script>

        <style>
        @page {{
            size: {pdf_width_mm}mm {pdf_height_mm}mm;
        }}

        body {{
            font-family: {dimensions["font-family"]};
        }}

        @page :left {{
            @{page_number_left} {{
                content: counter(page);
                font-family: {dimensions["font-family"]};
                font-size: 10pt;
                vertical-align: top;
                padding-top: 12pt;
            }}

            margin-top: {dimensions["margin-top"]}mm;
            margin-bottom: {dimensions["margin-bottom"]}mm;
            margin-left: {dimensions["lp-margin-left"]}mm;
            margin-right: {dimensions["lp-margin-right"]}mm;
        }}

        @page :right {{
            @{page_number_right} {{
                content: counter(page);
                font-family: {dimensions["font-family"]};
                font-size: 10pt;
                vertical-align: top;
                padding-top: 12pt;

            }}

            margin-top: {dimensions["margin-top"]}mm;
            margin-bottom: {dimensions["margin-bottom"]}mm;
            margin-left: {dimensions["rp-margin-left"]}mm;
            margin-right: {dimensions["rp-margin-right"]}mm;
        }}
        </style>
    </head>
    <body>
    """

    for message in messages:
        content = message.get("content")
        ts = message.get("timestamp")
        sender = message.get("sender")

        html_str += f"""
            <div>
            <div class="post-header">
            <span>{sender} </span>
            <span>{ts}</span>
            </div>
            <div>
            {content}
            </div>
            </div>
            """

    html_str += """</body></html>"""
    basepath = Path.cwd().as_uri() + "/html/"

    return HTML(string=html_str, base_url=basepath)


def _testPrint(page_size: str, messages: list[dict], for_print: bool):
    logger.info("Generating items... %s %s", page_size, for_print)

    content = generate_body(messages, page_size, for_print)
    return content
