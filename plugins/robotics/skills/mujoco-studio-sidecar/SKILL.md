---
name: mujoco-studio-sidecar
description: Launch a live MuJoCo Studio web viewer, inspect its status and iterate on a scene with hot reload in a browser.
---

# Open a MuJoCo Studio scene

<!-- Adapted from the upstream sidecar workflow for a standalone web browser. -->
Use a Studio-capable Python environment (Python 3.11+ and a MuJoCo distribution providing `mujoco.studio`). Check `python -c "from mujoco import studio"` first. See the [Studio API guide](../mujoco-studio/SKILL.md) for plugin lifecycle and messaging.

With a trusted scene directory and an empty private runtime directory outside the project, launch the bundled viewer in a terminal. Substitute absolute directories. Resolve the script relative to this skill.

```sh
python path/to/scripts/studiod.py --workspace_dir /path/to/scene \
  --runtime_dir /path/to/runtime --session_file /path/to/runtime/session.json
```

Open the WebViewer URL printed on the `Ready` line. Open it on the machine running the viewer or forward that port to your browser. The daemon can scaffold a new directory. Use `--no-scaffold` to inspect an existing scene without adding starter files. Scene directories may contain executable Python plugins.

Edit your scene and inspect the status file named in the session JSON to verify hot reload. Use the control port for local inspection. Stop the process with Ctrl-C when finished. Each concurrent viewer needs its own runtime directory and session file.
