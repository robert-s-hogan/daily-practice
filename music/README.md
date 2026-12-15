# Music Library Sorter

Run every command here from inside `music/`. **This repo is public:** `browser.json` and `headers.txt` hold your YouTube login and are gitignored; never commit or share them.

Sorts new songs from my YouTube Music **Inbox** playlist into my mood-based playlists (A01–A17), using ytmusicapi.

## Files

- `export.py`: pulls every song in Inbox and writes `inbox.txt` (`ID | Title – Artist`).
- `apply.py`: reads `sort.txt`, adds each song to its playlists, skips songs already there, then removes the handled songs from Inbox. Appends every action to `log.txt`. Pass `--dry` to preview without changing anything.
- `fix.py`: reads `fix.txt` and adds, removes, or de-duplicates songs in the A playlists (see Auditing below). Logs to `log.txt`; `--dry` previews.
- `library.py`: writes `library.txt`, a snapshot of every song in the A playlists. It compares the new snapshot with the old one and logs any changes made outside `apply.py` (e.g. by hand in the app) to `log.txt` as `appeared in` / `gone from`.
- `log.txt`: the full history of every song's placement, one line per event: `time	action	playlist	ID | Title – Artist` (tab-separated). It starts with a `baseline` line for every song in the library on 2026-10-21; each `library.py` run ends with a `snapshot` line. `library.txt` headers carry each playlist's ID, so a rename is logged once as `renamed`. Only ever append to it; never rewrite or trim it. Tracked in git.
- `library.txt`: current library snapshot (tracked in git).
- `browser.json`: YouTube Music login. **Never print, copy, or commit this file.** It is gitignored; keep it that way.
- `sort.txt`, `inbox.txt`: scratch files, overwritten each run, gitignored.

## Workflow

Run scripts with the venv's Python directly (the `ytexport` / `ytapply` shell shortcuts live in my `.zshrc` and may not load here):

1. `.venv/bin/python export.py` → read `inbox.txt`.
2. Sort each song (rules below) and write the result to `sort.txt`.
3. `.venv/bin/python apply.py --dry` → show me the plan and wait for my OK.
4. `.venv/bin/python apply.py` → apply it.
5. `.venv/bin/python library.py`, then commit `log.txt` and `library.txt` with a message like `Sort YYYY-MM-DD HH:MM`, and push.

## Sort format (`sort.txt`)

One song per line:

```
VIDEO_ID | CODES | Title – Artist
```

- `CODES` is one or more playlist codes, comma-separated: `A04, A06`.
- `X` means remove from Inbox without adding anywhere (doesn't fit any playlist, or I don't want it).
- The title part is only for readability; the script uses the ID and codes.
- No headers, no blank lines, no reasons inside the file. If a choice needs explaining, say it in one or two sentences in chat.

`apply.py` finds playlists by the code at the start of their names (e.g. "A06 Hustle (Hip-Hop)"), so keep that prefix on every playlist.

## Sorting rules

- List every playlist whose feel genuinely matches. Overlap is fine and expected.
- Be strict: the feel has to be right, not just close. If nothing fits, use `X`.
- If it's a genuine question (unsure of the fit, can't identify the track, fan upload or odd version, a second copy of a song), send it to `A00` instead of guessing. I'll listen and decide.
- Versions: there's no studio-vs-live rule. I keep whichever version I first heard and attached to, so never pick one for me; send the extra version to `A00`.
- Each playlist's description on YouTube Music mirrors its line below. Update both when a definition changes.
- If you don't know a track, look it up before sorting.
- Check `library.txt` if you need to know what's already in a playlist; `apply.py` skips duplicates on its own.

## Playlists

Numbered to follow my day, morning to sleep, most-played first within each part of the day. Keep a song in one playlist unless it genuinely fits both; each playlist has a test to settle close calls.

- **A00 Needs Your Ear**: Holding pen for songs I need to listen to before they're sorted (unclear fit, fan uploads, odd versions). Not a mood.

### Morning

- **A01 Solar Power**: Start-the-day lift. Bright, major-key, buoyant. Feels like sunlight and momentum. Test: would I put it on at 7 AM with coffee? Party songs go to A09.
- **A02 Chill – Work**: Background you can ignore. Warm, even, low-stakes. Soft vocals fine. Nothing that grabs attention.
- **A03 Deep Focus**: The Engine. Instrumental, or wordless/chant-like vocals used as texture. Steady repeating pulse, hypnotic or trance-like, minimal change. No vocal hooks, no build-ups, nothing that grabs the ear. You shouldn't notice tracks changing.
- **A04 Blueprint**: Lyric-first, active listening. Conscious and foundational hip-hop (Atmosphere, classic era). Words worth leaning into.

### Afternoon: Workout

- **A05 Run – House**: Steady-state cardio. High-BPM, four-on-the-floor, relentless consistent groove to lock a pace to.
- **A06 Hustle**: Swagger and confidence. Bass-heavy hip-hop, self-assured, walk-in-like-you-own-it. Test: is it showing off? Cool, head-nod flexing with no enemy.
- **A07 DGAF**: Outward aggression and defiance. Fierce, chest-out, don't-care energy. Test: is it mad at someone? Confrontational, something you'd yell. Both A06 and A07 only when it truly does both.
- **A08 All the Cores**: Hardcore, metalcore, metal. Heavy lifting.

### Evening

- **A09 Get Up**: Evening party energy with people over. Reggaeton, afrobeats, club rap, big pop hits; social and danceable. Test: 9 PM with friends, not 7 AM with coffee.
- **A10 Sunday Reset**: Recovery and warmth. Organic, languid, cinematic or narrative arcs that resolve. Film scores, modern-classical piano, acoustic storytelling, reflective rap (Juicy, It Was A Good Day). Test: does it look back with warmth? Love songs go to A11, sad ballads to A14.

### Night

- **A11 Velvet Night**: Warm, sincere, romantic. Old-school-leaning R&B and slow jams that mean it (sexy is fine if it's warm: Freak Me, Pony). Test: do they mean it?
- **A12 After Hours**: Cold, dark, reverb-heavy. Toxic or sexy, 2 AM, The Weeknd lane. Test: is it cold, or would they leave before sunrise? Modern toxic R&B lands here, not A11.
- **A13 Void**: Hazy, washed-out, detached. Floating and blurred, for zoning out. Test: numb, not hurting. Hazy rap (Kid Cudi, Isaiah Rashad), sad lo-fi and ambient fit; lyric-first rap goes to A04.
- **A14 Open Wounds**: Inward pain. Heartbreak, bitterness, grief. For active venting. Test: does it hurt? Pining love songs that aren't in pain go to A11.
- **A15 The Big Sleep**: Sleep only. Minimal piano or soft ambient, very slow, soft attacks. No drums, no vocals, no sharp sounds.

### Genre vault

- **A17 Beatbox**: Vocal percussion. The beat is a human voice; performers may switch between beatboxing and singing. Light polish or enhancement fine.

### Not mine

- **A16 Run (Punk - Jess)**: My wife's playlist. Never sort into it, audit it, rename it, or change it. `library.py` still snapshots and logs it.

## Auditing an existing playlist

When I ask for an audit, use `library.txt` and list only the songs that need a change (move, add to another playlist, remove, or remove a duplicate copy), with a YouTube Music link for each. Once I agree, write the changes to `fix.txt`, run `.venv/bin/python fix.py --dry`, then `.venv/bin/python fix.py`, then `library.py` and commit as usual.

`fix.txt` (scratch, gitignored) has one song per line, `VIDEO_ID | CHANGES | Title – Artist`, where each change is `+A11` (add), `-A02` (remove every copy) or `=A02` (keep one copy, remove duplicates): `XVveECQmiAk | -A02, -A04, +A11 | luther – Kendrick Lamar, SZA`. `fix.py` logs every change to `log.txt` and refuses to touch A16. If it dies midway (YouTube timeouts happen on big runs), just run it again: finished lines come back as "already in" / "not in". Don't run `library.py` or commit until it finishes cleanly.

## Shorts playlists (not music)

`shorts_sync.py` makes three private YouTube playlists match the Shorts links in `../shortcuts/` (see the top-level README), so I can download them in the YouTube app:

- **Morning Shorts** ← `morning.txt`
- **Midday Tao** ← `afternoon.txt`
- **Evening Reflection** ← `evening.txt`

It syncs from the files: new links get added, and links deleted from a file get removed from its playlist. It creates a playlist if it doesn't exist yet. It never touches any other playlist and doesn't write to `log.txt`. Run `.venv/bin/python shorts_sync.py --dry` first, then without `--dry`.

YouTube Music counts Shorts in a playlist but never lists them, so the script can't read what's in these playlists. It remembers what it last synced in `shorts_synced.json` (tracked in git) and works from that. Shorts added or removed by hand in the app aren't seen; after each run it prints the playlist's count next to the file's count so a mismatch shows up. If a playlist is deleted in the app, the next run recreates it with everything.

## Login expired

If scripts start failing with auth errors, the browser.json login has expired (usually after signing out of YouTube Music in Chrome). To refresh it:

1. In Chrome on music.youtube.com, open DevTools → Network, filter `browse`, click Library, select a `browse` request, and copy everything under Request Headers from `accept` through the last line.
2. Run `pbpaste > headers.txt`.
3. Run `.venv/bin/python -c "from ytmusicapi import setup; setup(filepath='browser.json', headers_raw=open('headers.txt').read())"`.
4. Delete it: `rm headers.txt`.
