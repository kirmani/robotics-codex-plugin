"""Plan and check a small simulated joint motion for a supplied MJCF arm."""

import argparse
import json
from pathlib import Path
import sys

import mujoco
import numpy as np

SKILLS = Path(__file__).resolve().parents[2] / "plugins/robotics/skills"
sys.path.insert(0, str(SKILLS / "motion-planning/scripts"))
from motion_planner import RobotArmPlanner, Scene3D


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="Robot MJCF with its referenced assets")
    parser.add_argument("--arm", default="left", help="Arm name for a multi-arm model")
    args = parser.parse_args()
    planner = RobotArmPlanner(mjcf_path=str(args.model.resolve()), arm=args.arm)
    model = planner.mj_model
    home = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, "home")
    pose = model.key_qpos[home] if home >= 0 else model.qpos0
    start = pose[planner.qpos_indices].copy()
    goal = start.copy()
    joint = next(i for i, j in enumerate(planner.joint_ids)
                 if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE)
    goal[joint] += 0.05 if goal[joint] + 0.05 <= planner.q_max[joint] else -0.05
    scene = Scene3D()
    plan = planner.plan_arm(scene, start, goal, seed=1)
    if not plan["solved"]:
        raise SystemExit(f"Planner rejected motion: {plan.get('reason')} "
                         f"(start={plan.get('start_check')}, goal={plan.get('goal_check')})")
    path = np.asarray(plan["q_trajectory"])
    if (len(path) < 2 or not np.allclose(path[0], start) or not np.allclose(path[-1], goal)
            or not all(planner.check_arm_config(scene, q)["valid"] for q in path)):
        raise SystemExit("Trajectory failed endpoint or waypoint validation.")
    print(json.dumps({"model": args.model.name, "arm": planner.arm, "joints": planner.joint_names,
                      "checked_waypoints": len(path), "change_rad": float(goal[joint] - start[joint])}))


if __name__ == "__main__":
    main()
