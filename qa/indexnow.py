"""Notify IndexNow only after checking the actual published static files."""
import argparse
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://mercantiworld.com"
KEY = "34562faee75348bf8b2b5885e910f3a2"
KEY_FILE = KEY + ".txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
EXTRA = {"terms.pdf", "privacy.pdf"}


def git(*args, optional=False):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if result.returncode:
        if optional:
            return None
        raise RuntimeError(result.stderr.decode(errors="replace"))
    return result.stdout


def url_path(url):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc) != ("https", "mercantiworld.com") or parts.query or parts.fragment:
        raise ValueError(f"Not a canonical production URL: {url}")
    path = parts.path.lstrip("/") or "index.html"
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*\.(html|pdf)", path) or ".." in path.split("/"):
        raise ValueError(f"Unexpected public path: {path}")
    if path == "old.html" or (path == "index.html" and parts.path != "/"):
        raise ValueError(f"Noncanonical or archived URL: {url}")
    return path


def public_urls(sitemap):
    doc = ET.fromstring(sitemap)
    urls = {}
    for node in doc.findall("sm:url/sm:loc", NS):
        url = node.text.strip()
        urls[url] = url_path(url)
    if not urls:
        raise ValueError("Empty sitemap")
    urls.update({f"{ORIGIN}/{path}": path for path in EXTRA})
    return urls


def select_changes(current, previous, old_read, new_read, full=False):
    selected = {}
    for url, path in current.items():
        new = new_read(path)
        if new is None:
            # A sitemap entry must exist; a removed legal PDF is not an active URL.
            if path not in EXTRA:
                raise ValueError(f"Sitemap URL missing: {path}")
            if url in previous and old_read(previous[url]) is not None:
                selected[url] = None
            continue
        if full or url not in previous or old_read(previous[url]) != new:
            selected[url] = new
    for url, path in previous.items():
        if url not in current and old_read(path) is not None:
            if new_read(path) is not None:
                raise ValueError(f"Removed sitemap URL still exists: {url}; handle its retirement explicitly")
            selected[url] = None
    return selected


def request(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.status, response.read(), response.geturl()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), exc.geturl()


def api(path):
    token = os.environ["GITHUB_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]
    status, body, _ = request(
        f"https://api.github.com/repos/{repo}/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"},
    )
    if status != 200:
        raise RuntimeError(f"GitHub deployment lookup failed: HTTP {status}")
    return json.loads(body)


def previous_deployment(event):
    current = event["deployment"]
    for page in range(1, 11):
        deployments = api(f"deployments?environment=github-pages&per_page=100&page={page}")
        for deployment in deployments:
            if deployment["id"] >= current["id"] or deployment["sha"] == current["sha"]:
                continue
            if deployment.get("ref") not in ("main", "refs/heads/main"):
                continue
            statuses = api(f"deployments/{deployment['id']}/statuses?per_page=100")
            if any(status["state"] == "success" for status in statuses):
                return deployment["sha"]
        if len(deployments) < 100:
            break
    return None


def verify_live(expected):
    # No indexing request is sent until the sitemap, key and all selected URLs
    # match the deployed revision (or return 404/410 for deletions).
    for url, content in expected.items():
        for attempt in range(6):
            try:
                status, body, final_url = request(url, headers={"Cache-Control": "no-cache", "User-Agent": "Mercantiworld-IndexNow/1.1"})
                if final_url == url and (
                    (content is None and status in (404, 410))
                    or (content is not None and status == 200 and body == content)
                ):
                    print(f"Verified {url}: HTTP {status}", flush=True)
                    break
                detail = f"HTTP {status}, content or canonical URL differs"
            except (OSError, urllib.error.URLError) as exc:
                detail = str(exc)
            if attempt == 5:
                raise RuntimeError(f"Live verification failed for {url}: {detail}")
            time.sleep(10)


def submit(selected):
    if not selected:
        print("No changed public URLs; no submission needed.")
        return
    payload = {
        "host": "mercantiworld.com", "key": KEY,
        "keyLocation": f"{ORIGIN}/{KEY_FILE}", "urlList": sorted(selected),
    }
    status, body, _ = request(ENDPOINT, json.dumps(payload).encode(), {"Content-Type": "application/json; charset=utf-8"})
    print(f"IndexNow HTTP {status}; {len(selected)} URLs. {body[:500].decode(errors='replace')}")
    if status not in (200, 202):
        raise RuntimeError(f"IndexNow submission failed: HTTP {status}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--submit", action="store_true", help="Explicitly enable a real submission in the production workflow")
    args = parser.parse_args()
    head = git("rev-parse", "HEAD").decode().strip()
    main_head = git("rev-parse", "origin/main").decode().strip()
    if head != main_head:
        raise RuntimeError("Refusing to notify from a revision other than current main")
    event_name = os.environ["GITHUB_EVENT_NAME"]
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    previous = None
    if event_name == "deployment_status":
        deployment = event["deployment"]
        status = event["deployment_status"]
        if (status["state"] != "success" or deployment["environment"] != "github-pages"
                or deployment["ref"] not in ("main", "refs/heads/main") or deployment["sha"] != head):
            raise RuntimeError("Not a successful main GitHub Pages deployment")
        previous = previous_deployment(event)
    elif event_name != "workflow_dispatch" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("Only production deployment or a manual main run may notify")

    def read(revision, path):
        return git("show", f"{revision}:{path}", optional=True) if revision else None

    sitemap = read(head, "sitemap.xml")
    key_body = read(head, KEY_FILE)
    if key_body is None or key_body.decode().strip() != KEY:
        raise RuntimeError("Invalid local verification key")
    old_sitemap = read(previous, "sitemap.xml")
    # First release of the key deliberately refreshes the complete public set.
    first = old_sitemap is None or read(previous, KEY_FILE) is None
    old_urls = public_urls(old_sitemap) if old_sitemap else {}
    selected = select_changes(public_urls(sitemap), old_urls,
                              lambda path: read(previous, path),
                              lambda path: read(head, path), full=first)
    print("Selected URLs:", json.dumps(sorted(selected)), flush=True)
    if not args.submit or not selected:
        return
    verify_live({f"{ORIGIN}/sitemap.xml": sitemap, f"{ORIGIN}/{KEY_FILE}": key_body, **selected})
    submit(selected)


if __name__ == "__main__":
    main()
