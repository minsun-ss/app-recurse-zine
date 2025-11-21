import logging
import os
import tempfile
from functools import lru_cache, wraps

import requests
from authlib.integrations.starlette_client import OAuth
from nicegui import app, run, ui
from starlette.requests import Request
from weasyprint import HTML

from rccheckinzine.constants import BOOK_DIMENSIONS_MM
from rccheckinzine.zine import cleanup_data, cleanup_pdf, flatten_pdf, get_checkin

logger = logging.getLogger(__name__)

oauth = OAuth()
rc = oauth.register(
    name="recurse",
    client_id=os.getenv("RECURSE_ID", ""),
    client_secret=os.getenv("RECURSE_SECRET", ""),
    access_token_url="https://www.recurse.com/oauth/token",
    authorize_url="https://www.recurse.com/oauth/authorize",
    api_base_url="https://www.recurse.com/api/v1/",
)


@lru_cache
def create_valid_options():
    options = []
    for print_type, print_options in BOOK_DIMENSIONS_MM.items():
        for print_size in print_options:
            options.append(f"{print_type}: {print_size}")
    return options


def parse_options(option: str) -> tuple[bool, str]:
    print_type, print_size = [i.strip() for i in option.split(":")]
    for_print = True if print_type == "print" else False
    return for_print, print_size


selected_print_option = create_valid_options()[0]


def require_password(allow_oauth=True):
    """
    Authentication decorator supporting both password and OAuth login.

    Args:
        password: The password for basic authentication
        allow_oauth: Whether to show OAuth login options (default: True)
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not os.getenv("RECURSE_ID"):
                app.storage.user["authenticated"] = True
                app.storage.user["user_name"] = "Local User"
                return func(*args, **kwargs)

            if not app.storage.user.get("authenticated"):
                with ui.card().classes("absolute-center"):
                    ui.label("Login to RC Checkin Zine").classes("text-h6 mb-4")
                    if os.getenv("RECURSE_ID"):
                        ui.button(
                            "Login with Recurse",
                            on_click=lambda: ui.navigate.to("/login"),
                            icon="code",
                        ).props("color=dark").classes("w-full mb-2")
                return
            return func(*args, **kwargs)

        return wrapper

    return decorator


@ui.page("/login")
async def login(request: Request):
    """Initiate OAuth login flow"""

    redirect_uri = "https://rczine.recurse.com/auth/callback"
    return await rc.authorize_redirect(request, redirect_uri)


@ui.page("/auth/callback")
async def auth_callback(request: Request):
    """Handle OAuth callback"""
    try:
        token = await rc.authorize_access_token(request)
        # Use the client to make the API call with the token
        resp = await rc.get("profiles/me", token=token)
        user_info = resp.json()
        user_email = user_info.get("email", "unknown")
        user_name = user_info.get("name", "unknown")

        # Store authentication info in session
        app.storage.user["authenticated"] = True
        app.storage.user["user_email"] = user_email
        app.storage.user["user_name"] = user_name

        ui.notify(f"Welcome, {user_name}!", type="positive")
        ui.navigate.to("/")
    except Exception as e:
        logger.error(f"OAuth callback error: {e}", exc_info=True)
        ui.notify("Authentication failed", type="negative")
        ui.navigate.to("/")


@ui.page("/logout")
def logout():
    """Logout user"""
    app.storage.user.clear()
    ui.notify("Logged out successfully", type="positive")
    ui.navigate.to("/")


@ui.page("/")
@require_password()
def protected_app_page():
    ui.page_title("RC Checkin Zine!")

    # Display user info and logout button if authenticated
    user_name = app.storage.user.get("user_name")
    if user_name:
        with ui.header().classes("items-center justify-between"):
            ui.label(f"Logged in as: {user_name}")
            ui.button("Logout", on_click=lambda: ui.navigate.to("/logout")).props(
                "flat"
            )

    async def serve_pdf(username: str, print_option: str):
        for_print, print_size = parse_options(print_option)
        n = ui.notification(
            timeout=None, spinner=True, message="Pulling down images..."
        )
        data, id = await run.io_bound(get_checkin, username, print_size, for_print)
        n.message = "Generating pdf..."
        with tempfile.NamedTemporaryFile(
            mode="w+b", suffix=".pdf", delete=False
        ) as tmp_file:
            await run.io_bound(data.write_pdf, tmp_file.name, pdf_variant="pdf/a-2u")
            cleanup_data(id)

            if for_print:
                n.message = "Flattening pdf for print (this can take a bit)..."
                final_pdf = await run.io_bound(flatten_pdf, tmp_file.name)
                with open(final_pdf, "rb") as f:
                    pdf_bytes = f.read()
                ui.download(pdf_bytes, filename="recurse.pdf")
                cleanup_pdf(final_pdf)
                n.dismiss()
            else:
                n.message = "Serving pdf..."
                ui.download(tmp_file.name, filename="recurse.pdf")
                n.dismiss()

    with ui.card().classes("fixed-center w-[400px]"):
        name_input = ui.input(
            label="Name (e.g., Aidan Strong)", placeholder="Your checkin name"
        ).classes("w-full")

        print_choices = ui.select(
            create_valid_options(),
            value=create_valid_options()[0],
            label="Print Options",
        ).bind_value_to(globals(), "selected_print_option")

        name_input.on(
            "keydown.enter", lambda: serve_pdf(name_input.value, selected_print_option)
        )
        ui.button(
            "Generate my zine!",
            on_click=lambda: serve_pdf(name_input.value, selected_print_option),
        ).classes("w-full")

        ui.html("""<p><a href="https://www.recurse.com/">Recurse Center</a></p>
        <p> <a href="https://github.com/Str0nkyK0ng/RCCheckinZine">Contribute here!</a>
        <p> Aidan Strong & Sharon Sung""")


def runApp(port: str = "8080"):
    ui.run(
        port=int(port), reload=False, storage_secret="fakeseed", reconnect_timeout=60
    )
