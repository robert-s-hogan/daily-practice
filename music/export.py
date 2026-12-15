import sys
from ytmusicapi import YTMusic

name = sys.argv[1] if len(sys.argv) > 1 else "Inbox"
yt = YTMusic("browser.json")
match = [p for p in yt.get_library_playlists(limit=None) if p["title"] == name]
if not match:
    sys.exit(f"No playlist named {name!r}")
tracks = yt.get_playlist(match[0]["playlistId"], limit=None)["tracks"]
lines = []
for t in tracks:
    artists = ", ".join(a["name"] for a in t.get("artists") or [])
    lines.append(f'{t["videoId"]} | {t["title"]} – {artists}')
open("inbox.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"\n{len(lines)} songs saved to inbox.txt")
