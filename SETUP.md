# Animated GitHub profile header — setup

## What you have

| File | Goes where in your repo | Purpose |
|---|---|---|
| `header.svg` | repo root (or `assets/header.svg`) | the animated 1200×630 header |
| `update_stats.py` | `scripts/update_stats.py` | pulls live stats, rewrites the four numbers in the SVG |
| `profile-stats.yml` | `.github/workflows/profile-stats.yml` | runs that script every day at 03:17 UTC (08:47 IST) |
| `build_header.py` | optional, keep anywhere | rebuilds the SVG from a new photo / new text |
| `SETUP.md` | optional | this file |

The SVG is fully self-contained: no JavaScript, no external fonts, no external images. All motion is SMIL/CSS, so it renders inside GitHub's `<img>` tag.

---

## Step 1 — make the profile repository

1. On GitHub, create a **public** repository named exactly your username: `bhavy-rgb`.
2. Tick **Add a README file**.
3. GitHub then shows that README at the top of your profile page.

## Step 2 — add the files

Upload through the web UI (Add file → Upload files) or push:

```
bhavy-rgb/
├── README.md
├── header.svg
├── scripts/
│   └── update_stats.py
└── .github/
    └── workflows/
        └── profile-stats.yml
```

`.github/workflows/` must be exactly that path — a typo there means the schedule never fires.

## Step 3 — point your README at the SVG

Put this at the top of `README.md`:

```html
<div align="center">
  <img src="./header.svg" alt="ARISE — developer dashboard" width="1200" />
</div>
```

Use the `<img>` tag, not `![](header.svg)` — both work, but `<img>` lets you cap the width so it stays 1200px on wide screens. GitHub serves the file through its image proxy, which keeps the animation intact.

## Step 4 — let the Action commit

1. Repo → **Settings** → **Actions** → **General**.
2. Under *Workflow permissions*, choose **Read and write permissions** → **Save**.

Without this the workflow runs but the push is rejected with a 403.

## Step 5 — run it once by hand

1. Repo → **Actions** tab → **Update profile header stats** (left sidebar).
2. **Run workflow** → **Run workflow**.
3. Open the run: `Refresh stats inside header.svg` should print something like
   `repos=6 stars=1 contributions=NNN followers=5`, and the commit step should push
   `chore: refresh header stats [skip ci]`.

After that it runs on its own every day. Nothing else to maintain.

---

## Editing the text

Two ways:

**Quick edits** — open `header.svg` and change the text between the tags:
`[Full Stack Web] / [DSA] / [basic machine learning]`, `[Anand, Gujarat]`,
`[Full Stack Developer] · [Anand, India]`, the `[ARISE] · LIVE` label, and
`github.com/bhavy-rgb` in the bottom right.

**Rebuild from source** — edit the constants near the top of `build_header.py`
(`WORD`, `SKILLS`, `LOCATION`, `FOOTER`, `LABEL`, `STATS`) and run:

```bash
pip install pillow
python build_header.py --photo me.jpg --out header.svg
```

A rebuild reads the existing numbers out of `header.svg` first, so it never
resets what the Action has collected.

## Swapping in your photo

The portrait is currently a generic placeholder — the photo did not arrive with
the message. Once you have it:

```bash
python build_header.py --photo me.jpg --out header.svg
```

Tips for a good ASCII portrait: square-ish crop, face centred, plain background,
even lighting. The script maps brightness to 10 ASCII characters across a
52×32 grid and fades the edges with a radial mask so the art dissolves into the
dotted circle.

## Things worth knowing

- **Animation support** — Chrome, Edge, Firefox and Safari all play SMIL inside an SVG used as an image. The GitHub mobile apps and some feed readers show a single static frame, usually the finished state, which still looks correct.
- **Image cache** — GitHub proxies images and caches them for a while, so a new day's numbers can take a few hours to appear. Hard-refresh or check the raw file to confirm the commit landed.
- **Contributions** counts the last 12 months from your contribution calendar. It needs `GITHUB_TOKEN`, which Actions provides; for your own account it includes private-repo contributions.
- **Fonts** — the design uses a monospace stack (`Courier New` → `DejaVu Sans Mono` → generic `monospace`). Because every character in a monospace face is the same width, the ASCII art stays aligned on any system. Do not switch it to a proportional font.
- **Size** — the SVG is about 19 KB, well under GitHub's limits.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Numbers never change | Workflow permissions are read-only (Step 4), or the run failed at the `git push` step |
| `contributions=0` every day | Token missing in the step's `env:` block, or the GraphQL query was rate-limited |
| Header shows but frozen | You opened the SVG file directly rather than through the README `<img>`; or you are on the mobile app |
| ASCII art looks slanted | A proportional font got applied — restore the monospace stack |
| Action runs twice a day | Both `schedule` and `push` triggers fired; the `concurrency` block stops them overlapping |
