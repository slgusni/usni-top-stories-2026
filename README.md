# USNI News Top Stories 2026 timeline

A scrolling timeline of 2026's most-read news.usni.org stories, for embedding as an iframe.
Each card shows the story's published headline, featured image and first paragraph,
fetched from news.usni.org by `build.py` and saved in `data.json`.

Page address once GitHub Pages is on: https://slgusni.github.io/usni-top-stories-2026/

## Set up

1. Create a new **public** repository named `usni-top-stories-2026` and upload every file in this folder,
   including the hidden `.github` folder.
2. **Settings → Pages**: Source "Deploy from a branch", branch `main`, folder `/ (root)`. Save.
3. **Actions → Fetch story data → Run workflow.** This fills `data.json` from news.usni.org.
4. Open the page address above to check it, then paste `embed-code.html` into a WordPress Custom HTML block.

## If the Action can't reach news.usni.org

Some sites' firewalls or CDNs block GitHub's servers. If the Action log shows errors and `data.json` stays empty,
run the script from your own computer and upload the result:

    pip install beautifulsoup4
    python build.py

Then commit the new `data.json` to the repository.

## Changing the stories

Edit `stories.json` (publish date and the post's slug from its URL) and run the Action again.

## Files

- `index.html`: the timeline page (reads `data.json`)
- `timeline.css`, `timeline.js`: styles, scroll effects and iframe resizing
- `stories.json`: which stories to show
- `build.py`: fetches headline, featured image and first paragraph for each story
- `data.json`: the fetched content
- `embed-code.html`: the iframe code to paste into WordPress
