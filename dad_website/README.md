# Carlos's Daily

A headline page that rebuilds itself about every 30 minutes using GitHub Actions and GitHub Pages.

## Put it on GitHub
1. Create a new repository (public, unless your plan includes Pages for private ones).
2. Upload everything here, keeping the `.github/workflows/update.yml` path. It is a hidden folder, so check that it arrived.
3. In the repository: Settings > Pages > Source > **GitHub Actions**.
4. Actions tab > Update headlines > **Run workflow**.
5. The site address appears under Settings > Pages.

## Good to know
- Scheduled runs can be delayed by GitHub.
- GitHub turns off schedules in public repos after 60 days without repository activity. Re-enable it from the Actions tab.
- The page is visible to anyone with the address.
- To change topics, edit `SECTIONS` in `fetch.py`.
- Photos come from the publishers' own feeds (Steelers, F1, gear, flights). Search-only topics show headlines under an illustration.
- Music topics are based on Carlos's public Spotify playlists.
- Light from 5 AM to 4 PM, dark otherwise, by the phone's clock. Swipe sideways to change topics.
