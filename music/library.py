import datetime, os, re
from ytmusicapi import YTMusic

# Playlists are keyed by their YouTube ID, so a rename isn't logged as every song moving
def read_snapshot():
    snap, key = {}, None
    if os.path.exists("library.txt"):
        for line in open("library.txt"):
            line = line.rstrip("\n")
            if line.startswith("## "):
                m = re.match(r"## (.*) \(\d+ songs\)(?: \[(.+)\])?$", line)
                key = m.group(2) or m.group(1)
                snap[key] = (m.group(1), {})
            elif " | " in line and key:
                vid, label = line.split(" | ", 1)
                snap[key][1][vid] = label
    return snap

# Changes apply.py / fix.py logged since the last snapshot, so they aren't logged twice
logged = set()
if os.path.exists("log.txt"):
    for line in open("log.txt"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) == 4 and parts[1] == "snapshot":
            logged = set()
        elif len(parts) == 4 and parts[1] in ("added to", "removed from"):
            logged.add((parts[1], parts[2], parts[3].split(" | ")[0]))

yt = YTMusic("browser.json")
old, new, out = read_snapshot(), {}, []
for p in sorted(yt.get_library_playlists(limit=None), key=lambda p: p["title"]):
    words = p["title"].split()
    code = words[0].upper() if words else ""
    if not (len(code) == 3 and code[0] == "A" and code[1:].isdigit()):
        continue
    tracks = yt.get_playlist(p["playlistId"], limit=None)["tracks"]
    new[p["playlistId"]] = (p["title"], {})
    out.append(f"## {p['title']} ({len(tracks)} songs) [{p['playlistId']}]")
    for t in tracks:
        artists = ", ".join(a["name"] for a in t.get("artists") or [])
        label = f"{t['title']} – {artists}"
        new[p["playlistId"]][1][t["videoId"]] = label
        out.append(f"{t['videoId']} | {label}")
    out.append("")
open("library.txt", "w").write("\n".join(out))

stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
log = []
for pid, (title, after) in new.items():
    # Older snapshots have no IDs, so fall back to matching by title
    old_title, before = old.pop(pid if pid in old else title, (title, {}))
    if old_title != title:
        log.append(f"{stamp}\trenamed\t{title}\tfrom {old_title}")
    for vid in after.keys() - before.keys():
        if ("added to", title, vid) not in logged:
            log.append(f"{stamp}\tappeared in\t{title}\t{vid} | {after[vid]}")
    for vid in before.keys() - after.keys():
        if ("removed from", title, vid) not in logged:
            log.append(f"{stamp}\tgone from\t{title}\t{vid} | {before[vid]}")
for old_title, before in old.values():  # playlists that no longer exist
    for vid in before:
        log.append(f"{stamp}\tgone from\t{old_title}\t{vid} | {before[vid]}")
changes = len(log)
log.append(f"{stamp}\tsnapshot\t\t{sum(len(v) for _, v in new.values())} songs")
open("log.txt", "a").write("\n".join(log) + "\n")
print(f"library.txt updated, {changes} outside changes logged")
