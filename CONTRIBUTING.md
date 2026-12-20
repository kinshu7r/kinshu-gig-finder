# Contributing to Gig Finder

Start with a fictional listing. A useful report gives the command or prompt, the expected result, what actually happened and the Python version. Remove contact details, application drafts and account information.

## Make a change

1. Fork the project and create a branch for one change.
2. Run `python3 -m unittest -v` and `python3 demo.py` from the root with Python 3.10 or newer.
3. Add a test that fails before your fix. For a new profile, include a Discover prompt and a case that must be skipped.
4. Open a pull request with the test output and any change in behavior. Keep the skill source and its upload ZIP in sync using the README build command.

## Review checklist

- Discovery stays in draft mode. Never send real applications during tests.
- Preserve distinct listing IDs and check for existing reservations before any retry.
- Do not commit credentials, live trackers, exports, client files or screenshots containing personal data.

Good first contributions include a sanitized example for a new trade or a regression test for a job board's URL parameters.
