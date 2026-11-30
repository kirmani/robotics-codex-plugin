---
name: robot-workcell
description: Discover a project's configured virtual or physical robot and operate it through the capabilities its controller advertises. Use for robot status, supported actions, connecting a new controller, and verifying a requested operation.
---

# Operate a project workcell

Find `robotics-workcell.json` in the user's robot project. Run the [client](scripts/workcell.py) with Python 3 from that project, resolving the script relative to this skill. Review the profile URL before connecting. For a project with no profile, follow the [adapter contract](references/adapter.md) or use its existing controller tools.

1. Identify the environment from the request and project context. Use virtual for an unspecified first trial. Physical execution needs a request for the actual robot.
2. Run `python3 <skill-dir>/scripts/workcell.py describe --environment virtual` (or `physical`). Inspect the available names, argument schemas, descriptions, units, and coordinate frames. If the requested action is missing, explain what the controller offers.
3. Use `call TOOL --environment ENV --args '{"key":"value"}'` on the same client. Send the arguments the controller advertises. Preserve project calibration, stop behavior, operator checkpoints and capabilities. A low-level example in another skill is for a separately configured driver.
4. Check the returned result. For an asynchronous operation, read its status using the advertised tool and the returned job ID when applicable. After a timeout or disconnect, read status before deciding whether another command is appropriate. Report measured outcomes separately from commands accepted.
