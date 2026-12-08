# Profile notes

## Public vs private

GitHub will **only** show a profile README if `prabhuatbhanzu/prabhuatbhanzu` is **public**.
A private repo cannot appear on your public profile for visitors. Keep this repo public.

Location, bio, company, and website are set on the GitHub profile settings (and via API).

# Profile graphics

Contribution SVGs are generated from GitHub's real contribution calendar (same source as your profile graph).

## Refresh locally

```bash
cd ~/prabhuatbhanzu
gh auth login   # user token required (private contrib counts)
python3 scripts/generate_profile_graphics.py
git add assets && git commit -m "chore: refresh contribution graphics" && git push
```

## Automated daily refresh

`.github/workflows/update-work.yml` runs daily (plus a backup run, since GitHub often starts
scheduled jobs late). It redraws the Work card and the contribution heatmap/stats
(`assets/contributions-*.svg`, `assets/stats-*.svg`) from real GitHub data and commits only
if something changed, authored as @prabhuatbhanzu.

Because "Include private contributions on my profile" is on, the workflow's own token can
read the full contribution total. A `PROFILE_GRAPHICS_TOKEN` secret (classic PAT with
`read:user`) is used instead if you add one.
