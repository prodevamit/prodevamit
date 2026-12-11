# Setup

## 0. Fill in two placeholders in README.md
| Find | Replace with |
|---|---|
| `YOUR-LINKEDIN-USERNAME` | the end of your LinkedIn profile URL |
| `YOUR-EMAIL-ADDRESS` | the email you want shown publicly |

Also click the Portfolio link (`https://prodevamit.github.io/portfolio/`) and change it if your site lives elsewhere.

## 1. Repository
You already have it: **github.com/prodevamit/prodevamit**. It must stay **public**, keep the same name as your username, and use `main` as the default branch.

This replaces your current README. The old one stays in the commit history.

## 2. Final file layout
```
prodevamit/
├── README.md
├── SETUP.md                         (optional to upload)
├── assets/                          hero, dividers, footer, stack cards, buttons
├── scripts/generate_cards.py        builds the four stats cards
└── .github/workflows/profile-assets.yml   builds snake + stats
```

## 3. Upload

**With Git** (unzip first, then run from the folder that contains the unzipped `prodevamit-profile` folder):
```bash
git clone https://github.com/prodevamit/prodevamit.git
cp -r prodevamit-profile/. prodevamit/
cd prodevamit
git add -A
git commit -m "Cosmic profile redesign"
git push
```

**In the browser:** open the repository, choose *Add file → Upload files*, and drag in `README.md`, `assets` and `scripts`. Drag-and-drop often skips folders starting with a dot, so create the workflow separately: *Add file → Create new file*, name it `.github/workflows/profile-assets.yml`, paste the contents, and commit.

## 4. Run the workflow once
1. **Settings → Actions → General**: allow actions to run. Under *Workflow permissions* choose **Read and write permissions**, then Save.
2. **Actions** tab → **Generate profile assets** → **Run workflow**.
3. When it turns green, an `output` branch exists with `stats.svg`, `streak.svg`, `languages.svg`, `trophies.svg` and `github-snake.svg`.
4. Open github.com/prodevamit and hard-refresh (Ctrl+Shift+R). GitHub caches images for a few minutes.

The stats cards and snake appear broken until this first run finishes. No secrets or personal tokens are needed.

## 5. Optional
- **Private contributions:** your profile page → *Contribution settings* → enable *Private contributions* to count them in the graph.
- **Update frequency:** change the `cron` line. It runs twice a day by default.
- **Trophy levels:** edit `TROPHIES` in `scripts/generate_cards.py`.

## Troubleshooting
| Problem | Fix |
|---|---|
| Push step fails with 403 | Redo step 4.1 |
| Images still missing | Check the workflow is green and the `output` branch exists |
| Updates stopped | GitHub pauses scheduled workflows after 60 days without repository activity; re-enable it in the Actions tab |
