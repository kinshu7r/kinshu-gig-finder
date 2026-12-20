# Kinshu Gig Finder

**Find paid editing work, check the original listing and keep a record of every application.**

[Download the Claude skill](kinshu-gig-finder.zip) · [Read the workflow](kinshu-gig-finder/workflow.md) · [Contribute](CONTRIBUTING.md)

A property studio posts the same freelance role in two places. One link carries a tracking tag. Gig Finder recognizes the same source URL and keeps a single draft in SQLite. Listings on different URLs still need human review.

![Offline demo showing two tagged links producing one record, a reservation and a blocked application](demo.gif)

## Try it offline

From the source folder, run these commands with Python 3.10 or later. No external packages or accounts are needed for this demo.

```sh
python3 demo.py
python3 -m unittest -v
```

The demo creates a temporary database, simulates a blocked application, exports one row and removes its temporary files. The tracker never sends messages.

| Mode | What happens |
| --- | --- |
| Discover | Verify the listing and draft a response. This is the default. |
| Apply | Use only the channels, limits and recipients the user authorized. |
| Track | Record evidence and check unresolved attempts before retrying. |

**Before applying**, replace the [starter profile](kinshu-gig-finder/profile.md) with your own identity, market, portfolio and rates. Keep personal changes outside the public repository.

## Install

1. Upload `kinshu-gig-finder.zip` under **Plugins → Add → Upload plugin** in Claude. In the older sidebar, use **Customize → Skills → + → Create skill → Upload a skill**. Enable the skill.
2. Open a Claude Cowork session with browser access. For submissions, set up the browser or account connector you intend to use. Select a writable project folder for the tracker. The tracker uses Python 3 with no external dependencies.
3. Tell Claude your portfolio URL, service, market, and any minimum rate or exclusions. Share account access through the provider's login or connector.

[Claude upload guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [Cowork browser guide](https://support.claude.com/en/articles/16607400-use-the-built-in-browser-in-claude-cowork)

## Start a run

**Discover**

> Use Kinshu Gig Finder. Find up to 10 recent, paid remote real estate video editing gigs from the US or Canada. Prioritize Miami. Verify each original posting, add matches to the tracker, and draft applications for the best three.

**Apply**

> Use Kinshu Gig Finder. For this run, I authorize up to three applications to open US or Canadian paid remote real estate editing gigs dated within the past seven days. Use only the application's stated form, email, or WhatsApp route. Use my portfolio link [insert link]. Skip unclear pay, paid application routes, and duplicate applications. Show the confirmation for each send.

**Use another niche**

> Find freelance short-form editing gigs for US skincare brands. Search for paid contract work and queue personalized drafts. Use my existing portfolio and append matches to the tracker.

The ZIP supplies search and application instructions. Browser access, signed-in accounts, permissions, and a persistent workspace come from the Claude environment. Some sites require manual interaction. Cowork scheduling is configured inside Cowork if you want recurring discovery. Sending still depends on the campaign authorization and tool access.

## Build the Claude upload

From this repository's root:

```bash
git archive --format=zip --output=kinshu-gig-finder.zip HEAD kinshu-gig-finder/
```

Only the skill folder belongs inside the upload. Keep contact data, drafts, and the live tracker in your private working folder, outside the Git repository.
