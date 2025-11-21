# RCCheckinZine

RC Checkin Zine  will turn a user's Check-In feed into a HTML document or pdf, either for local reading or print ready! A lot of things go into making the pdf/document, including:

- resizing images for print;
- allowing rendering of latex;
- including footnotes for links (for print format);
- stripping zulip's odd formatting for images;
- being able to render custom zulip emoji;
- preventing the generating of widows/orphans in text;
- sufficient margins/bleed for print ready formats;
- alignment pages suitable for web view and print view;
- and more!


# Using RC Checkin Zine

# Dev setup

To set up the environment:
```
uv venv
source .venv/bin/activate
uv sync
```

To deactivate the existing venv:
```
deactivate
```

If you want to test locally, there are a few ways to test:

The cli should do pretty much everything the website does, but without needing a browser.

uv sync also installs the cli entrypoint (which uses click), which can be run with:

```
rczine --help
```

If there is a desire to test the application inside the docker container, there are pretty lightweight Makefiles that will call the commands for you and run the web application directly inside the browser:

```
make dockertest
```

Files will be output to the /html folder.

# Formatting/precommits

To run formatting/linting rules (presuming you have pre-commit installed):

```
make format
```
