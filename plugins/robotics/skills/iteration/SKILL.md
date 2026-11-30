---
name: iteration
description: >-
  Staged execution and video-based debugging workflow for physical or MuJoCo
  simulated robots: splitting a robot manipulation task into stages, testing
  each stage with one script, reviewing rollout videos, and verifying physical
  completion after release and settle. Use only when writing code that makes a
  physical or simulated robot act and move. Don't use for non-robotics software
  engineering, UI/WebGL testing, or general scripting.
metadata:
  upstream-publisher: google
---

<!-- Adapted for Robotics Codex Plugin. See ../../NOTICE for source and revision. -->

# Iterating on robot code

For a project with a configured robot controller, use [robot-workcell](../robot-workcell/SKILL.md) for execution. Let the controller enforce calibration, limits, stop behavior and operator checkpoints. For direct hardware bring-up, read the [physical operation guide](../../rules/physical_robot_safety.md) first.

## Work in stages
- Split a long task into stages, one per sub-goal. For example, putting five
  objects in a box is five stages. An action that already works reliably,
  such as a closed-loop pick-and-place, counts as one stage.
- Write each stage as one script that observes, plans, acts, measures the
  result, and prints it. Run it with a timeout, for example
  `timeout 300 python3 stage_1.py`.
- After each stage, use the measured result to decide whether to move on. If
  the stage failed, look at the trajectory to find where it went wrong and fix
  the code. Then measure the scene again and go back to the first stage whose
  goal no longer holds.
- Do not put multi-line code in `python3 -c`. Write it to a file instead.

## Diagnose a failed stage
Review the recorded motion against the expected stage, including when contact was first lost. Inspect the measured trajectory and change one parameter before repeating the stage.

## Done means measured
- Decide success from measurements taken after the robot has let go and the
  scene has settled, not from commanded poses or a printed "SUCCESS". Check
  every goal condition before you finish.
