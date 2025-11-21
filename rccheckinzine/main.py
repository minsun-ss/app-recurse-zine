import logging
import subprocess
import time

import click
from weasyprint import HTML

from rccheckinzine.app import runApp
from rccheckinzine.zine import flatten_pdf, generate_pdf, get_checkin

logger = logging.getLogger(__name__)


@click.group()
def cli():
    pass


@cli.command()
@click.argument("username")
@click.option(
    "--forprint",
    is_flag=True,
    default=False,
    help="If set, adjusts pdf generating suitable for print",
)
@click.option(
    "--printsize",
    default="letter",
    type=click.Choice(["letter", "trade", "A5", "A6"]),
    help="Print size",
)
def pdf(username: str, printsize: str, forprint: bool):
    """Creates a pdf"""

    if printsize == "letter":
        printsize = "US Letter"
    elif printsize == "trade":
        printsize = "US Trade"

    logger.info("Printing for print: %s and pagesize %s", forprint, printsize)

    content, id = get_checkin(username, printsize, for_print=forprint)
    pdf_filepath = generate_pdf(username, content, id)
    # think there needs to be a delay between here
    if forprint:
        time.sleep(5)
        flat_pdf_filepath = flatten_pdf(pdf_filepath)
    else:
        flat_pdf_filepath = pdf_filepath

    subprocess.Popen(
        ["firefox", flat_pdf_filepath],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    )


@cli.command()
@click.option("--port", default="8080")
def app(port: str = "8080"):
    runApp(port)
