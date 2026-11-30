# Try the planner on a robot arm

The same script reads the joints of an MJCF arm, plans a 0.05 rad change in its first hinge, and checks the initial pose, final pose, and every waypoint with the planner. It starts at the model's `home` keyframe if present. It uses an empty obstacle scene. This example runs entirely in simulation.

From the repository root, use a Python 3.11+ environment with `mujoco`, `numpy`, and `pillow`. The following commands fetch the robot descriptions and meshes into a separate directory. Keep the models under their respective upstream licenses.

```sh
python -m pip install mujoco numpy pillow
git clone --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie.git ../mujoco_menagerie
git -C ../mujoco_menagerie sparse-checkout set robotstudio_so101 i2rt_yam franka_fr3 franka_fr3_duo
python examples/plan-arm/plan.py ../mujoco_menagerie/robotstudio_so101/so101.xml
python examples/plan-arm/plan.py ../mujoco_menagerie/i2rt_yam/yam_linear_4310.xml
python examples/plan-arm/plan.py ../mujoco_menagerie/franka_fr3/fr3.xml
python examples/plan-arm/plan.py ../mujoco_menagerie/franka_fr3_duo/fr3_duo.xml --arm right
```

Each command prints the discovered joints, number of checked waypoints, and displacement. For comparison, the [tested Menagerie revision](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) yielded seven waypoints on each model. For another model, supply its XML and assets. For a model with custom joint order, gripper, or tool center point, see the [planner interface](../../plugins/robotics/skills/motion-planning/SKILL.md).
