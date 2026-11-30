"""A simulated 100 mm linear stage. Run with python3 controller.py."""

import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit


def tool(name, description, properties):
    return {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties,
                           "required": list(properties), "additionalProperties": False}}


TOOLS = [
    tool("read_position", "Read the virtual carriage position in millimeters from home.", {}),
    tool("move_to", "Move the virtual carriage along its rail to an absolute position in millimeters.",
         {"position_mm": {"type": "number", "minimum": 0, "maximum": 100}}),
]


class Stage(BaseHTTPRequestHandler):
    def respond(self, status, obj):
        body = json.dumps(obj, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local_request(self):
        hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        if self.headers.get("Host") in hosts and self.headers.get("Origin") is None:
            return True
        self.respond(403, {"error": "Use the local workcell client."})
        return False

    def do_GET(self):
        if not self.local_request():
            return
        route = urlsplit(self.path)
        if route.path != "/api/robotics/capabilities":
            self.respond(404, {"error": "Unknown endpoint."})
        elif parse_qs(route.query, keep_blank_values=True) != {"environment": ["virtual"]}:
            self.respond(400, {"error": "This example supports only the virtual environment."})
        else:
            self.respond(200, {"version": 1, "environment": "virtual", "tools": TOOLS})

    def do_POST(self):
        if not self.local_request():
            return
        if self.path != "/api/robotics/tool":
            self.respond(404, {"error": "Unknown endpoint."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 8192:
                raise ValueError("Expected a JSON request of at most 8192 bytes.")
            call = json.loads(self.rfile.read(size))
            if not isinstance(call, dict) or set(call) != {"environment", "name", "arguments"}:
                raise ValueError("Expected environment, name and arguments.")
            if call["environment"] != "virtual":
                raise ValueError("This example supports only the virtual environment.")
            name, args = call["name"], call["arguments"]
            if name == "move_to" and isinstance(args, dict) and set(args) == {"position_mm"}:
                position = args["position_mm"]
                if type(position) not in (float, int) or not 0 <= position <= 100 or not math.isfinite(position):
                    raise ValueError("position_mm must be a finite number between 0 and 100.")
                self.server.position_mm = position
            elif name != "read_position" or args != {}:
                raise ValueError("Unknown tool or invalid arguments.")
            self.respond(200, {"ok": True, "position_mm": self.server.position_mm})
        except (ValueError, RecursionError) as exc:
            self.respond(400, {"error": str(exc)})


def serve(port):
    with HTTPServer(("127.0.0.1", port), Stage) as server:
        server.position_mm = 0
        print(f"Listening at http://127.0.0.1:{server.server_port}/api/robotics", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8787)
    try:
        serve(parser.parse_args().port)
    except KeyboardInterrupt:
        pass
