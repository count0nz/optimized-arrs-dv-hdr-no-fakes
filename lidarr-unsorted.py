#!/usr/bin/env python3
"""Move Lidarr albums stuck unmatched (importFailed) to /media/Unsorted-Music.
First sighting is recorded; moves after 24h, or immediately with --now."""
import json, os, shutil, sys, time, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

DEST = Path("/media/Unsorted-Music")
STATE = Path.home() / ".lidarr-unsorted-state.json"
LOG = Path.home() / "lidarr-unsorted.log"
NOW = "--now" in sys.argv

k = ET.parse("/var/lib/lidarr/config.xml").getroot().findtext("ApiKey")
def req(path, method="GET", data=None):
    r = urllib.request.Request("http://127.0.0.1:8686" + path,
        headers={"X-Api-Key": k, "Content-Type": "application/json"}, method=method,
        data=json.dumps(data).encode() if data is not None else None)
    resp = urllib.request.urlopen(r, timeout=30)
    body = resp.read()
    return json.loads(body) if body else {}

state = json.loads(STATE.read_text()) if STATE.exists() else {}
queue = req("/api/v1/queue?pageSize=200").get("records", [])
seen = set()
for rec in queue:
    if rec.get("trackedDownloadState") != "importFailed":
        continue
    out = rec.get("outputPath")
    if not out:
        continue
    seen.add(out)
    first = state.setdefault(out, time.time())
    if not NOW and time.time() - first < 86400:
        continue
    src = Path(out)
    if not src.exists():
        continue
    # unmonitor the album so Lidarr doesn't download it again
    try:
        album = req(f"/api/v1/album/{rec['albumId']}")
        if album.get("monitored"):
            album["monitored"] = False
            req(f"/api/v1/album/{rec['albumId']}", "PUT", album)
    except Exception as e:
        print("unmonitor failed", rec.get("albumId"), e)
    # remove from Lidarr queue + qBittorrent first so files aren't in use
    try:
        req(f"/api/v1/queue/{rec['id']}?removeFromClient=true&blocklist=false", "DELETE")
    except Exception as e:
        print("queue delete failed", rec["id"], e)
    dest = DEST / src.name
    n = 2
    while dest.exists():
        dest = DEST / f"{src.name} ({n})"; n += 1
    shutil.move(str(src), str(dest))
    with LOG.open("a") as f:
        f.write(f"{time.strftime('%F %T')} moved {src.name} -> {dest}\n")
    print("moved", src.name)
    state.pop(out, None)
# forget entries no longer in queue
state = {p: t for p, t in state.items() if p in seen}
STATE.write_text(json.dumps(state))
