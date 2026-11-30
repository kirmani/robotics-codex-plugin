# Robotics for Codex

Use Codex to plan a motion, inspect a camera observation, or call a skill on your robot. Start with the included virtual stage, try a MuJoCo arm model, or point Codex at a controller you already use.

Adapted from **Google DeepMind’s Robotics Antigravity Plugin**. Their team created the original robotics workflows and reference implementations for bring-up, perception, motion planning, and sim-to-real evaluation. This community port brings that work to Codex and adds a controller adapter for connecting your own robot. [google-deepmind/robotics-antigravity-plugin](https://github.com/google-deepmind/robotics-antigravity-plugin)

The plugin includes bring-up workflows for **SO-101, I2RT YAM, and Franka FR3 Duo**. Other robots can use the same planning tools with a suitable model, or advertise their own actions through a small HTTP adapter. The robot project owns its drivers, calibration, cameras, and choice of vision model.

| SO-101 | I2RT YAM | Franka FR3 Duo |
| :---: | :---: | :---: |
| ![Yellow SO-101 arm extended with its gripper open in MuJoCo](docs/images/so101.png) | ![I2RT YAM with a wrist camera above its parallel gripper in MuJoCo](docs/images/yam.png) | ![Both arms of the Franka FR3 Duo on a shared base in MuJoCo](docs/images/fr3-duo.png) |

Each screenshot shows the final pose of the same 0.05 rad joint-planning example. On the FR3 Duo, the right arm performs the move. [Run the example](examples/plan-arm/README.md) · [Robot models from MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2)

## Install

Use a Codex CLI with the `codex plugin` command. Register this repository as a marketplace and install the plugin:

```sh
codex plugin marketplace add kirmani/robotics-codex-plugin
codex plugin add robotics@robotics-codex
```

Open a new Codex session in your robot project. Try **“Use robot-workcell to list the tools my virtual robot supports.”**

## Try it without hardware

You need Git and Python 3.9 or newer for this example. Clone the repository and start the simulated linear stage:

```sh
git clone https://github.com/kirmani/robotics-codex-plugin.git
cd robotics-codex-plugin/examples/linear-stage
python3 controller.py
```

In a second terminal, open Codex in that same `examples/linear-stage` directory and ask:

> Move the virtual carriage to 35 mm, then read back its position.

The example has a 100 mm rail and two tools, `move_to` and `read_position`. You should see a reported position of **35 mm**. To reproduce the exchange directly from the second terminal:

```sh
client=../../plugins/robotics/skills/robot-workcell/scripts/workcell.py
python3 "$client" describe --environment virtual
python3 "$client" call move_to --environment virtual --args '{"position_mm":35}'
python3 "$client" call read_position --environment virtual
```

![Terminal running move_to on the virtual stage, followed by read_position returning 35 mm](docs/images/workcell.png)

## Choose a starting point

| What you want to do | Start here |
| --- | --- |
| Connect a ROS node, vendor SDK, or custom controller | [Workcell adapter contract](plugins/robotics/skills/robot-workcell/references/adapter.md) and [working server](examples/linear-stage/controller.py) |
| Commission a supported arm | [SO-101](plugins/robotics/skills/so101-bringup/SKILL.md), [I2RT YAM](plugins/robotics/skills/i2rt-yam-bringup/SKILL.md), [YAM IK](plugins/robotics/skills/i2rt-yam-ik/SKILL.md), [Franka FR3 Duo](plugins/robotics/skills/fr3-duo-control/SKILL.md) |
| Plan motion for an arm model | [Runnable multi-arm planning example](examples/plan-arm/README.md) and [motion planning](plugins/robotics/skills/motion-planning/SKILL.md) |
| Pick up an object seen by a camera | [Workspace calibration](plugins/robotics/skills/workspace-calibration/SKILL.md), [RGB localization](plugins/robotics/skills/rgb-object-localization/SKILL.md), [visual servoing](plugins/robotics/skills/visual-servoing/SKILL.md), [pick and place](plugins/robotics/skills/pick-and-place/SKILL.md) |
| Build and inspect a simulation | [Blender asset creation](plugins/robotics/skills/blender-creation/SKILL.md), [physics audit](plugins/robotics/skills/mujoco-audit/SKILL.md), [Studio web viewer](plugins/robotics/skills/mujoco-studio-sidecar/SKILL.md), [showcase rendering](plugins/robotics/skills/mujoco-showcase-shot/SKILL.md) |
| Train or evaluate a controller | [MuJoCo Playground](plugins/robotics/skills/mujoco-playground/SKILL.md), [RL training](plugins/robotics/skills/mujoco-playground-rl/SKILL.md), [sim-to-real gauntlet](plugins/robotics/skills/sim2real-gauntlet/SKILL.md), [iteration](plugins/robotics/skills/sim2real-iteration/SKILL.md) |

The [skill directory](plugins/robotics/skills) also includes eight MuJoCo API guides covering Python, model editing, deformables, rendering, accelerated simulation, engine parity, GUI, and Studio. Install dependencies for the workflow you select. Blender, MuJoCo, GPU libraries, and vendor SDKs are optional for the basic workcell client.

## Bring your own robot

1. Expose a read-only catalog of your controller's supported actions. Each entry names the tool, describes what it does, and defines its arguments. Include units and frame names where they matter.
2. Connect those names to existing controller functions. Keep hardware limits, cancellation, camera permissions, and state checks there. A simulator can expose the same tools. Each request selects its environment explicitly.
3. Add a `robotics-workcell.json` file to your project. Start with a status query, then verify a bounded operation in simulation. For hardware, follow the controller's commissioning procedure and verify the result from feedback.

The adapter takes two endpoints. A two-finger gripper might advertise `open` and `read_width`. A mobile base might advertise `navigate_to` and `cancel_goal`. Both work with the same client. [Request and response examples](plugins/robotics/skills/robot-workcell/references/adapter.md)

## Compatibility and provenance

This community port includes the **19 robotics workflows** from Google's Robotics Antigravity Plugin, **eight MuJoCo API skills**, and the **robot-workcell** skill for project-defined controllers. Studio opens in a web browser. Sharing an example uses files you choose. Robot-specific bring-up guides describe the corresponding hardware and SDK requirements.

The planning example checks joint-space trajectories on public SO-101, YAM, Franka FR3 and FR3 Duo models. These checks exercise simulation. Hardware commissioning and task performance depend on your robot, tooling, feedback and workspace.

Licensed under [Apache 2.0](LICENSE). Upstream revisions, attribution, and adaptation notes are in [NOTICE](NOTICE). External robot models and SDKs retain their own licenses. [Upstream robotics workflows](https://github.com/google-deepmind/robotics-antigravity-plugin) · [MuJoCo](https://github.com/google-deepmind/mujoco) · [Contributing](CONTRIBUTING.md)
