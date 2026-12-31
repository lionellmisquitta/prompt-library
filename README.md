# Prompt Library

A public, searchable catalogue of reusable AI prompts by Lionell Misquitta. Each Markdown file added under `prompts/` automatically gets its own shareable GitHub Pages page, copy button, and Markdown download.

## Publish a prompt

1. In this repository, select **Add file → Create new file**.
2. Enter a path such as `prompts/business-analysis/impact-assessment.md`. Nested folders become categories; a file directly in `prompts/` is General.
3. Paste your prompt. Use a first-level Markdown heading (`# Title`) if you want a custom display title; otherwise the filename supplies one. No front matter or registry is required.
4. Commit the file to `main` (or merge your pull request). The Pages workflow rebuilds the catalogue and publishes the page automatically.

The example path becomes:
`https://lionellmisquitta.github.io/prompt-library/prompts/business-analysis/impact-assessment/`

The filename and folder path determine the URL. Keep these unchanged when revising a published prompt. Names are normalized to lowercase hyphenated slugs; collisions fail the build rather than silently overwriting pages. Remove `prompts/examples/decision-review.md` if you no longer want the starter example.

**Public repository:** Only commit prompts and information you intend to share publicly. Do not include confidential business data, credentials, or private instructions. The repository's existing license is preserved.

## Website setup (once)

Under **Settings → Pages**, set **Source** to **GitHub Actions**. The included workflow builds and deploys after each push to `main`, or on manual dispatch in the Actions tab.

## Local verification

Requires Python 3.9+; no third-party packages.

```sh
python -m unittest discover -s tests
python build.py
python -m http.server 8000 --directory _site
```

Open `http://localhost:8000`. Generated files live in `_site/` and should not be committed. The website's source of truth is the Markdown under `prompts/`.
