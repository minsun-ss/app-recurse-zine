import re


def process_batch(fullname: str) -> tuple[str, str]:
    """Strips the Recurse batch out of the user name and provides both the full
    user name as well as a processed batch string.

    Should process both "Sharon Sung (F1'25)" as "Sharon Sung", "Fall 1, 2025"
    and "Adrien Lynch (he/him) (F1'25)" as "Adrien Lynch", "Fall 1, 2025"

    Args:
        fullname: full name of the person from a message

    Returns:
        str: cleaned user name
        str: batch name, if there is a batch, otherwise unknown
    """
    result = re.match(r"(.*) \((.+\d'\d{2})\)", fullname)

    if result is None:
        return "Unknown", "Unknown"

    name, batch = result.groups()

    match = re.match(f"(.*) \(.*\)", name)
    if match:
        name = match.groups()[0]

    season, year = batch.split("'")
    if season.startswith("Sp"):
        season = season.replace("Sp", "Spring ")
    elif season.startswith("S1"):
        season = season.replace("S1", "Summer 1")
    elif season.startswith("S2"):
        season = season.replace("S2", "Summer 2")
    elif season.startswith("W"):
        season = season.replace("W", "Winter ")
    elif season.startswith("F"):
        season = season.replace("F", "Fall ")
    return name, season + ", 20" + year
