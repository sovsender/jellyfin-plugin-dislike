#!/usr/bin/env python3
"""Writes a Jellyfin plugin repository manifest for one build, keeping older versions of an existing one.

    python3 testserver/make_manifest.py <zip> <version> <target ABI> <source URL> <manifest.json>
"""
import datetime
import hashlib
import json
import pathlib
import sys

package, version, abi, source, target = sys.argv[1:6]
path = pathlib.Path(target)
old = json.loads(path.read_text())[0]["versions"] if path.exists() else []
entry = {
    "version": version,
    "changelog": f"https://github.com/sovsender/jellyfin-plugin-dislike/releases/tag/v{version}",
    "targetAbi": abi,
    "sourceUrl": source,
    "checksum": hashlib.md5(pathlib.Path(package).read_bytes()).hexdigest(),  # the format Jellyfin requires
    "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
}
path.write_text(json.dumps([{
    "guid": "968212e9-28f7-4d40-bbfa-6333d8e1cfac",
    "name": "Dislike",
    "description": "Per-user dislike for songs, albums and artists: a thumbs-down button in the web client; disliked music is left out of shuffle, play all and Instant Mix. By BriskWatchdogz1; reviewed and built by sovsender.",
    "overview": "Dislike songs, albums and artists per user; they stay out of shuffle, play all and Instant Mix",
    "owner": "sovsender",
    "category": "General",
    "versions": [entry] + [v for v in old if v["version"] != version],
}], indent=2) + "\n")
