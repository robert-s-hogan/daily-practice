import sys, datetime
from ytmusicapi import YTMusic

DRY = "--dry" in sys.argv
yt = YTMusic("browser.json")
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
PROTECTED = {"A16"}  # not mine, never add to these

def note(action, where, label):
    print(f"{action} {where}: {label}" if where else f"{action}: {label}")
    if not DRY:  # written as it happens, so a crash midway keeps what was done
        open("log.txt", "a").write(f"{stamp}\t{action}\t{where}\t{label}\n")

playlists, inbox_id = {}, None
for p in yt.get_library_playlists(limit=None):
    title = p["title"]
    if title == "Inbox":
        inbox_id = p["playlistId"]
    code = title.split()[0].upper() if title.split() else ""
    if len(code) == 3 and code[0] == "A" and code[1:].isdigit():
        if code in playlists:
            sys.exit(f"Two playlists start with {code}: {playlists[code][1]!r} and {title!r}. Rename one first.")
        playlists[code] = (p["playlistId"], title)

plan = []
for line in open("sort.txt"):
    parts = [s.strip() for s in line.split("|")]
    if len(parts) < 2 or not parts[0]:
        continue
    codes = [c.strip().upper() for c in parts[1].split(",") if c.strip()]
    label = f"{parts[0]} | {parts[2]}" if len(parts) > 2 else parts[0]
    plan.append((parts[0], codes, label))

existing = {}
def ids_in(code):
    if code not in existing:
        tracks = yt.get_playlist(playlists[code][0], limit=None)["tracks"]
        existing[code] = {t["videoId"] for t in tracks}
    return existing[code]

done = set()
for vid, codes, label in plan:
    ok = True
    for code in codes:
        if code == "X":
            note("removed", "", label)
            continue
        if code not in playlists or code in PROTECTED:
            note("unknown code" if code not in playlists else "protected", code, label)
            ok = False
            continue
        name = playlists[code][1]
        if vid in ids_in(code):
            note("already in", name, label)
            continue
        if not DRY:
            res = yt.add_playlist_items(playlists[code][0], [vid])
            if not (isinstance(res, dict) and res.get("status") == "STATUS_SUCCEEDED"):
                note("FAILED", name, label)
                ok = False
                continue
        ids_in(code).add(vid)
        note("added to", name, label)
    if ok:
        done.add(vid)

if DRY:
    print("\nDry run, nothing changed.")
    sys.exit()
if inbox_id is None:
    print("\nNo playlist named Inbox, nothing removed.")
else:
    tracks = yt.get_playlist(inbox_id, limit=None)["tracks"]
    gone = [t for t in tracks if t["videoId"] in done]
    if gone:
        yt.remove_playlist_items(inbox_id, gone)
    print(f"\nRemoved {len(gone)} songs from Inbox")
