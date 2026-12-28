#!/usr/bin/env python3
"""Read-only inventory of exactly two hosting allocations. Never prints API response bodies or secrets."""
import argparse
import getpass
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE = "https://panel.plugged.host"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def api(key, path, **query):
    req = urllib.request.Request(BASE + path + "?" + urllib.parse.urlencode(query),
        headers={"Authorization": "Bearer " + key, "Accept": "application/json",
                 "Cache-Control": "no-cache"})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        # Never print raw responses; even error details could contain credentials.
        code = ""
        try:
            error = json.loads(exc.read(65536)).get("error_code")
            if error == 1010 or error == "1010":
                code = " (Cloudflare 1010)"
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f"HTTP {exc.code}{code}; stopped without modifying servers") from None
    except (ValueError, OSError):
        raise RuntimeError("API transport or response error; stopped without modifying servers") from None

def select(servers, address):
    host, port = address.rsplit(":", 1)
    matches = []
    for item in servers:
        allocation = item.get("allocation") or {}
        if int(port) == allocation.get("port") and host in (
                allocation.get("ip"), allocation.get("ip_alias"), allocation.get("resolved_ip")):
            matches.append(item)
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one matching allocation; no changes made")
    return matches[0]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proxy", required=True, help="IP:port")
    parser.add_argument("--backend", required=True, help="IP:port")
    args = parser.parse_args()
    key = os.environ.get("PLUGGED_API_KEY") or getpass.getpass("Panel API key: ")
    if not key:
        parser.error("API key missing")
    try:
        servers = []
        for page in range(1, 101):
            result = api(key, "/api/client/servers", page=page, per_page=50, other="false")["servers"]
            servers.extend(result["data"])
            if len(servers) >= result["total"]:
                break
            if not result["data"]:
                raise RuntimeError("Server listing is incomplete")
        else:
            raise RuntimeError("Server listing exceeds safety limit")
        selected = [select(servers, addr) for addr in (args.proxy, args.backend)]
        if selected[0]["uuid"] == selected[1]["uuid"]:
            raise RuntimeError("Proxy and backend must be distinct")
        for role, item in zip(("proxy", "backend"), selected):
            server = str(uuid.UUID(item["uuid"]))
            path = "/api/client/servers/" + server
            resources = api(key, path + "/resources")["resources"]
            databases = api(key, path + "/databases", page=1, per_page=50,
                            include_password="false")["databases"]
            print(f"{role}: state={resources['state']}; RAM MiB={resources['memory_limit_bytes']//1048576}; databases={databases['total']}")
    except (RuntimeError, ValueError, KeyError, TypeError) as exc:
        # RuntimeError strings are generated locally; parsing errors are sanitized.
        print(str(exc) if isinstance(exc, RuntimeError) else "Invalid API schema; no changes made")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
