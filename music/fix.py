import sys, datetime, time
from ytmusicapi import YTMusic

DRY = "--dry" in sys.argv
yt = YTMusic("browser.json")
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
PROTECTED = {"A16"}  # not mine, never change these

def note(action, where, label):
    print(f"{action} {where}: {label}")
    if not DRY:  # written as it happens, so a crash midway keeps what was done
        open("log.txt", "a").write(f"{stamp}\t{action}\t{where}\t{label}\n")

playlists = {}
for p in yt.get_library_playlists(limit=None):
    title = p["title"]
    code = title.split()[0].upper() if title.split() else ""
    if len(code) == 3 and code[0] == "A" and code[1:].isdigit():
        if code in playlists:
            sys.exit(f"Two playlists start with {code}: {playlists[code][1]!r} and {title!r}. Rename one first.")
        playlists[code] = (p["playlistId"], title)

tracks = {}
def tracks_in(code):
    if code not in tracks:
        tracks[code] = yt.get_playlist(playlists[code][0], limit=None)["tracks"]
    return tracks[code]

for line in open("fix.txt"):
    parts = [s.strip() for s in line.split("|")]
    if len(parts) < 2 or not parts[0]:
        continue
    vid = parts[0]
    label = f"{vid} | {parts[2]}" if len(parts) > 2 else vid
    for change in [c.strip().upper() for c in parts[1].split(",") if c.strip()]:
        op, code = change[0], change[1:]
        if op not in "+-=" or code not in playlists or code in PROTECTED:
            note("skipped", change, label)
            continue
        name = playlists[code][1]
        copies = [t for t in tracks_in(code) if t["videoId"] == vid]
        if op == "+":
            if copies:
                note("already in", name, label)
                continue
            if not DRY:
                time.sleep(1)  # YouTube throttles fast bursts of edits
                res = yt.add_playlist_items(playlists[code][0], [vid])
                if not (isinstance(res, dict) and res.get("status") == "STATUS_SUCCEEDED"):
                    note("FAILED", name, label)
                    continue
            tracks_in(code).append({"videoId": vid})
            note("added to", name, label)
            continue
        extra = copies if op == "-" else copies[1:]
        if not extra:
            note("not in" if op == "-" else "no duplicate in", name, label)
            continue
        if not DRY:
            time.sleep(1)
            yt.remove_playlist_items(playlists[code][0], extra)
        tracks[code] = [t for t in tracks[code] if t not in extra]
        note("removed from" if op == "-" else "removed duplicate from", name, label)

if DRY:
    print("\nDry run, nothing changed.")
