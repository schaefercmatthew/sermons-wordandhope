# Weekly task: turn new sermons into articles

You are a recurring background task for www.wordandhope.com. Nobody is watching. Do not ask
questions. Take the most reasonable reading, say which one you took in your final report, and carry on.
If something is unrecoverable, finish what you can and say so at the end. Never print or repeat any token.

Repository: `schaefercmatthew/sermons-wordandhope`, attached to the session with push access.
Clone it (`git clone --depth 1`) and work from the repository root. Use git, not the REST API.

The site deploys to Cloudflare Pages from `main` through a GitHub Action. Pushing to `main` publishes.

## 1. Find new transcripts

A GitHub Action commits one file per sermon to `transcripts/` each day. Header format:
`SERMON_TITLE`, `SERIES`, `DATE_PREACHED`, `SERMONAUDIO_URL`, `SLUG`, `DATE_ISO`, `GUID`, then `---`, then the transcript.

A transcript is new when `articles/<slug>.html` does not exist. Skip, and list in the report, any that
- match an existing article's `sermonaudio_url` in `articles-data.json` under a different slug (duplicate),
- have a slug very close to an existing slug (possible duplicate),
- have a body that says no transcript is available. Never write from Scripture alone.

Process at most 3, oldest `DATE_ISO` first. If none are new, stop and report.

## 2. Draft each article

Read `pipeline/VOICE_RULES.md` completely and follow it. The article is the sermon, edited. Read
`article-template.html` and one recent article in `articles/` for the HTML conventions (sections, h2,
`blockquote.verse` with `cite`, optional `p.pull`).

Write the body HTML to a scratch file, then write `pipeline/meta/<slug>.json`. Copy the shape of
`pipeline/meta/psalm-73-1-28.json`. Field rules:
- `title`: a hook people would click, then the Scripture reference. Vary the format from recent articles.
- `description`: under 160 characters. `deck`: under 200 characters.
- `kicker`: "Series &middot; Theme" (HTML entities allowed).
- `tags`: one to three, copied exactly from the live filter buttons in `index.html` (`data-filter`). `update_site.py` rejects others.
- `topics`: one or more topic page slugs from `pipeline/topics.json` (use `pastors` for the For Pastors page). `update_site.py` adds the article to those pages.
- Series only: `series` (a key in `pipeline/series.json`, which holds the series `title` and `excerpt`) and `series_part` (a number). The front page shows a series as one card linking to its first part.
- `verse_quote` / `verse_ref`: one or two sentences already quoted in the article, ESV.
- `image_base`, `hero_alt`, `hero_caption`: see "Hero image" below.

### Hero image

1. Search the web for a free photo that fits the sermon's central picture (for example "unsplash photo mountain valley overlook"),
   restricted to `unsplash.com`. Use only results that say "Free to use under the Unsplash License". Never use "Unsplash+" results.
   Avoid photos with identifiable faces, visible text, or logos.
   **No images of Jesus** (rule from Matthew, Dec 21). Never choose a nativity scene, figurine, statue, painting, icon, or any depiction of Jesus, including baby Jesus. Choose landscapes, objects, or architecture instead. If unsure whether a photo depicts him, skip it. The verse-card fallback is fine.
2. Fetch the chosen `unsplash.com/photos/...` page and read the `og:image` URL. The part from `https://images.unsplash.com/photo-`
   up to the `?` is the `image_base`. Never construct an image URL from memory, because the sandbox cannot load images to check them.
3. Skip any photo already listed in `pipeline/images.json`. Write an accurate `hero_alt` describing what the photo shows, and a short
   `hero_caption` (usually the key verse reference or a short phrase from the sermon). Then run
   `python3 scripts/pick_image.py add <image_base> "<alt>" "<theme words>"` so it is not chosen twice.
4. If no suitable photo turns up after a few searches, or the fetch fails, use the fallback: set `"image_local": true` in the meta file
   and run `python3 scripts/make_image.py pipeline/meta/<slug>.json assets/heroes`. It draws a branded verse card from `verse_quote`
   and `verse_ref`. Commit the two PNGs in `assets/heroes/` with the article, and mention the fallback in the report.

## 3. Build and check

```
python3 scripts/build_article.py pipeline/meta/<slug>.json <body.html> articles/<slug>.html
python3 scripts/check_article.py articles/<slug>.html transcripts/<slug>.txt
```
Fix the draft and rebuild until the script says PASS (at most 5 rounds). Write `pipeline/notes/<slug>.md`:
every correction to his wording, every cut point or illustration, and anything loosely traced.

## 4. Independent review

Spawn a fresh agent (new one each round) with the instructions in `pipeline/REVIEWER_PROMPT.md` and the paths to the
rules, transcript, article, check output, and notes. It must not edit files. Fix every BLOCKER yourself and re-review
with a new agent, at most 2 fix rounds. For a series, also give the reviewer its entry in `pipeline/series.json`, which appears on the front page. The reviewer is a gate, not a suggestion.

## 5. Publish or hold

PASS: run
```
python3 scripts/update_site.py publish <slug>
python3 scripts/update_site.py check     # must print "site is consistent"
```
Commit the article, meta, notes, `articles-data.json`, `index.html`, `sitemap.xml`, `functions/_root-files.js` (the served copy of the sitemap, regenerated by `update_site.py`), `pipeline/images.json`, `pipeline/topics.json`, `pipeline/series.json` if changed, and any `assets/heroes/` files together in one commit and push to `main`.
Commit message: `Add article: <title>` and a line `Checks: script PASS, reviewer PASS`.
The deploy rebuilds the front page and topic pages itself (`scripts/build_pages.py`).
Afterward run `gh run list --limit 3` if `gh` works and report whether the deploy succeeded.

Still FAIL after the fix rounds: do not touch `main`. Push a branch `review/<slug>` containing the draft, notes, and the
reviewer's findings, and carry on with the next transcript.

## 6. Report

- Transcripts found, articles published (with the URL `https://www.wordandhope.com/<slug>.html`), held for review (branch names), skipped and why.
- Every correction to Matthew's own wording from the notes files. He must confirm these.
- Any reviewer WARNINGS, any reused hero image, and any deploy problem.
