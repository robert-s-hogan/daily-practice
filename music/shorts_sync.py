import json, os, re, sys
from ytmusicapi import YTMusic

DRY = "--dry" in sys.argv
yt = YTMusic("browser.json")
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shortcuts")
# The text files are the source of truth: each playlist is made to match its file exactly
SYNC = {"Morning Shorts": "morning.txt", "Midday Tao": "afternoon.txt", "Evening Reflection": "evening.txt"}
# YouTube Music counts Shorts in a playlist but never lists them, so what was last synced is kept here
STATE = "shorts_synced.json"

library = yt.get_library_playlists(limit=None)
# An expired login returns an empty library instead of an error, which would look like every playlist is missing
if not library:
    sys.exit("No playlists found: the browser.json login has probably expired. See 'Login expired' in README.md.")

found = {}
for p in library:
    if p["title"] in SYNC:
        if p["title"] in found:
            sys.exit(f"Two playlists are named {p['title']!r}. Delete or rename one first.")
        found[p["title"]] = p["playlistId"]

state = json.load(open(STATE)) if os.path.exists(STATE) else {}

for title, filename in SYNC.items():
    wanted = re.findall(r"youtube\.com/shorts/([A-Za-z0-9_-]{11})", open(os.path.join(FOLDER, filename)).read())
    if not wanted:
        sys.exit(f"No Shorts links found in {filename}; refusing to empty {title!r}.")
    wanted = list(dict.fromkeys(wanted))

    playlist_id = found.get(title)
    synced = state.get(title, {})
    # A playlist deleted in the app, or never made, starts again from nothing
    have = synced.get("ids", []) if synced.get("playlistId") == playlist_id else []
    to_add = [v for v in wanted if v not in have]
    to_remove = [v for v in have if v not in wanted]

    print(f"\n{title} ({filename}): {len(wanted)} in file, {len(have)} last synced")
    if not playlist_id:
        print("  create playlist (private)")
    for v in to_add:
        print(f"  + {v}")
    for v in to_remove:
        print(f"  - {v}")
    if not (to_add or to_remove or not playlist_id):
        print("  already in sync")
    if DRY:
        continue

    if not playlist_id:
        result = yt.create_playlist(title, "Synced from the daily-practice shortcuts files by shorts_sync.py.", "PRIVATE")
        if not isinstance(result, str):
            sys.exit(f"Couldn't create {title!r}: {result}")
        playlist_id = result
    if to_add:
        result = yt.add_playlist_items(playlist_id, to_add)
        if not (isinstance(result, dict) and result.get("status") == "STATUS_SUCCEEDED"):
            # One Short already in the playlist (e.g. added by hand in the app) fails the whole batch, so retry singly
            for v in to_add:
                single = yt.add_playlist_items(playlist_id, [v])
                if not (isinstance(single, dict) and single.get("status") == "STATUS_SUCCEEDED"):
                    print(f"  ! couldn't add {v} (already in the playlist, or unavailable)")
    for v in to_remove:
        # ytmusicapi's remove needs each item's setVideoId, which isn't readable for Shorts; removing by video ID isn't
        result = yt._send_request("browse/edit_playlist", {"playlistId": playlist_id, "actions": [{"action": "ACTION_REMOVE_VIDEO_BY_VIDEO_ID", "removedVideoId": v}]})
        if result.get("status") != "STATUS_SUCCEEDED":
            print(f"  ! couldn't remove {v}: {result.get('status')}")

    # Saved after each playlist, so a crash midway keeps what was already done
    state[title] = {"playlistId": playlist_id, "ids": wanted}
    json.dump(state, open(STATE, "w"), indent=1)
    count = yt.get_playlist(playlist_id, limit=None).get("trackCount")
    print(f"  playlist now has {count} (file has {len(wanted)})" + ("" if count == len(wanted) else "  ← check this one in the app"))

print("\nDry run: nothing changed." if DRY else "\nDone.")
