# Daily Practice

- **`shortcuts/`**: the messages and YouTube Shorts behind my three iPhone shortcuts (Morning Stoic, Afternoon Pace, Evening Tao).
- **`music/`**: scripts that sort my YouTube Music library and keep the three Shorts playlists in step. See `music/README.md`.

This repo is public. Logins (`music/browser.json`, `music/headers.txt`) are gitignored; never commit them.

## Updating the shortcuts

`shortcuts/morning.txt`, `afternoon.txt` and `evening.txt` each hold messages (one per line), a blank line, then one `https://youtube.com/shorts/VIDEO_ID` link per line (no `?si=` tracking, Shorts only).

Each shortcut downloads its file from this repo on GitHub every time it runs, shows a random message and opens a random Short. To change them, edit the file, commit and push. GitHub can take about 5 minutes to serve the new version.

To refresh the offline YouTube playlists afterwards: `cd music && .venv/bin/python shorts_sync.py --dry`, then without `--dry`.

The shortcut sources are in `shortcuts/src/` (Cherri). After changing a `.cherri` file, run `cherri <file>` in that folder and re-add the `.shortcut` on the phone, choosing Replace.

`shortcuts/sources.txt` lists each Short's title, channel and length; `shortcuts/to-review.txt` holds candidates not yet checked.
