# Connect a robot controller

The adapter is a small JSON-over-HTTP interface. Implement it beside the project's existing controller in any language. A project can support only simulation, only hardware, or both. The [linear stage example](https://github.com/kirmani/robotics-codex-plugin/tree/main/examples/linear-stage) is a complete implementation with two tools.

In the robot project's root, create `robotics-workcell.json` with the base URL. The client accepts HTTPS or loopback HTTP. For a remote robot on a private network, a loopback port forward to the robot host works with the same profile. Keep credentials out of the profile. The bundled client sends no authentication headers. A project that requires credentials can use a local authenticated bridge.

```json
{"version": 1, "url": "http://127.0.0.1:8787/api/robotics"}
```

## Discover

`GET /api/robotics/capabilities?environment=virtual` reads the catalog without moving anything. Require exactly one environment, either `virtual` or `physical`, and reject unsupported environments. Return an object with version 1, the exact requested environment, and a list of tools. Each tool has a unique name, a description, and a JSON Schema object for its parameters. Give quantities explicit units and identify the coordinate frame in the description.

```json
{
  "version": 1,
  "environment": "virtual",
  "tools": [{
    "name": "read_position",
    "description": "Read carriage position in millimeters along the rail from its home stop.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": false}
  }]
}
```

## Call

`POST /api/robotics/tool` accepts `Content-Type: application/json` and one request per operation.

```json
{"environment": "virtual", "name": "read_position", "arguments": {}}
```

Return JSON, for example `{"ok":true,"position_mm":30}`. Use an HTTP error and an `error` field for an unsupported environment, unknown action, invalid arguments, or a busy controller. Validate requests on the server even when the caller knows the schema. Never fall back from a missing or unknown environment to hardware.

For long-running work, return a job ID and an initial status. Advertise a way to read progress and a stop operation. Let the controller serialize conflicting operations and retain its existing interlocks. A network timeout can occur after the controller accepts a request. The client sends each call once. Keep commands behind the controller's normal access controls.
