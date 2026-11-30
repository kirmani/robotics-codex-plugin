"""Discover and call the robot controller configured by a project (Python 3.9+)."""

import argparse
import ipaddress
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def controller_url(profile_path):
    profile = json.loads(Path(profile_path).read_text(encoding="utf-8"))
    if not isinstance(profile, dict) or type(profile.get("version")) is not int or profile["version"] != 1:
        raise ValueError("Expected a version 1 workcell profile.")
    url = profile.get("url")
    if not isinstance(url, str):
        raise ValueError("The profile needs a controller URL.")
    parsed = urlsplit(url)
    host = parsed.hostname
    if not host or parsed.username is not None or parsed.query or parsed.fragment:
        raise ValueError("Use a controller base URL without credentials, a query, or a fragment.")
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host == "localhost"
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise ValueError("Use HTTPS or forward the controller to loopback HTTP.")
    return url.rstrip("/")


def request(url, payload=None):
    body = json.dumps(payload, allow_nan=False).encode() if payload is not None else None
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, headers=headers)
    try:
        with build_opener(NoRedirect).open(req, timeout=120) as response:
            if response.headers.get_content_type() != "application/json":
                raise ValueError("Expected a JSON response from the controller.")
            result = json.load(response)
    except HTTPError as exc:
        detail = exc.read(2048).decode(errors="replace")
        raise ValueError(f"Controller returned HTTP {exc.code}: {detail}") from exc
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object from the controller.")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="robotics-workcell.json", help="Project controller profile")
    commands = parser.add_subparsers(dest="command", required=True)
    describe = commands.add_parser("describe", help="Read this environment's tool catalog")
    call = commands.add_parser("call", help="Submit one request to the specified environment")
    for cmd in (describe, call):
        cmd.add_argument("--environment", choices=("virtual", "physical"), required=True)
    call.add_argument("name", help="Tool name from describe")
    call.add_argument("--args", default="{}", help="Arguments as a JSON object")
    args = parser.parse_args(argv)
    try:
        url = controller_url(args.profile)
        if args.command == "describe":
            result = request(url + "/capabilities?" + urlencode({"environment": args.environment}))
            if (type(result.get("version")) is not int or result["version"] != 1
                    or result.get("environment") != args.environment
                    or not isinstance(result.get("tools"), list)):
                raise ValueError("Catalog has the wrong version, environment or tool list.")
        else:
            arguments = json.loads(args.args)
            if not isinstance(arguments, dict):
                raise ValueError("--args must be a JSON object.")
            result = request(url + "/tool", {"environment": args.environment, "name": args.name,
                                            "arguments": arguments})
        print(json.dumps(result, indent=2, allow_nan=False))
        return 1 if result.get("ok") is False else 0
    except (OSError, URLError, ValueError) as exc:
        print(f"Workcell request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
