# Physical robot operation

Adapted for Codex from the upstream physical robot safety guide.

Use the controller's documented commissioning procedure and the calibrated limits for the actual robot, end effector, payload and workspace. Confirm the robot identity, joint ordering, units, reference frames, fresh feedback and available stop mechanism before motion. Unknown limits or invalid feedback require commissioning before issuing motion.

Run project-managed hardware through the project's controller. It owns enablement, speed and workspace limits, obstacle handling, watchdogs, cancellation, and any required operator checkpoints. Start with a bounded move from a verified pose in a clear workspace. Stop on unexpected contact, feedback loss, or a limit violation using the controller's documented fault behavior.

After interruption, obtain fresh state before sending another command. On a fault or emergency stop, follow the manufacturer's recovery procedure. Automatic homing, opening the gripper or disabling torque can each cause unexpected motion or drop a load.
