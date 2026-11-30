# Contributing

Issues and pull requests are welcome. For a new robot, describe the exact model, controller or SDK version, supported actions, units, frames, and which checks you ran in simulation or on hardware. A small reproducible example is a good first contribution.

Keep drivers and workcell-specific calibration in the robot project. Put reusable workflows in `plugins/robotics/skills/<skill-name>/` with a `SKILL.md`. Document optional dependencies beside the workflow. Retain upstream licenses and record the revision and changes when adapting an existing skill.

Run the dependency-free checks from the repository root:

```sh
python3 -m unittest discover -s tests -v
```

To try a development copy with Codex:

```sh
codex plugin marketplace add .
codex plugin add robotics@robotics-codex
```

Use the [multi-arm planning example](examples/plan-arm/README.md) for changes to the planner. Report the model and scene alongside the result so another contributor can reproduce it.
