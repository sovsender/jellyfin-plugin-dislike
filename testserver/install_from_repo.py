#!/usr/bin/env python3
"""Installs the plugin the way a user does: add a plugin repository, then install from its catalogue.

    python3 testserver/install_from_repo.py <manifest URL> <version> <expected zip>

Run after setup.py. The server is restarted (docker) and the installed DLL is compared with the zip.
"""
import hashlib
import os
import subprocess
import sys
import time
import zipfile

import jf

GUID = "968212e9-28f7-4d40-bbfa-6333d8e1cfac"
DLL = "Jellyfin.Plugin.Dislike.dll"
CONTAINER = os.environ.get("TEST_CONTAINER", "jellyfin-dislike-test")
PLUGIN_ROOT = jf.HERE / "config" / "plugins"


def wait(what, probe, seconds=120):
    for _ in range(seconds):
        try:
            value = probe()
            if value:
                return value
        except (OSError, ValueError):
            pass
        time.sleep(1)
    raise SystemExit(f"timed out: {what}")


def main():
    url, version, package = sys.argv[1:4]
    admin = jf.login("testadmin")
    resp = admin.post("/Repositories", [{"Name": "sovsender", "Url": url, "Enabled": True}])
    assert resp.status == 204, f"add repository: {resp.status} {resp.text()[:200]}"
    entry = wait("plugin in the catalogue", lambda: next((p for p in admin.get("/Packages").json() if p["name"] == "Dislike"), None))
    assert version in [v["version"] for v in entry["versions"]], entry
    resp = admin.post("/Packages/Installed/Dislike", params={"assemblyGuid": GUID, "version": version, "repositoryUrl": url})
    assert resp.status == 204, f"install: {resp.status} {resp.text()[:200]}"
    folder = PLUGIN_ROOT / f"Dislike_{version}"
    wait("plugin folder", lambda: (folder / DLL).exists() and (folder / "meta.json").exists())
    with zipfile.ZipFile(package) as z:
        expected = hashlib.sha256(z.read(DLL)).hexdigest()
    actual = hashlib.sha256((folder / DLL).read_bytes()).hexdigest()
    assert actual == expected, "the installed DLL is not the one that was built"
    time.sleep(3)
    subprocess.run(["docker", "restart", CONTAINER], check=True)

    def active():
        resp = admin.get("/Plugins")
        return resp.status == 200 and next((p for p in resp.json() if p["Name"] == "Dislike" and p["Status"] == "Active"), None)

    plugin = wait("plugin active after the restart", active)
    assert plugin["Version"] == version, plugin
    print(f"installed Dislike {version} from {url}; DLL sha256 {actual}")


if __name__ == "__main__":
    sys.exit(main())
