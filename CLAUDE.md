# CLAUDE.md

This is a gravity simulation written in Python 3.13 with NumPy, in 2D and in 3D. The project is built step by step with the user.

## Layout
- `sim/`: the 2D simulation.
  - `box2d.py` holds the whole state in NumPy arrays: `pos` and `vel` of shape (n, 2) and `mass` of shape (n,).
  - `config.py` loads the scene from TOML.
  - Also here: `vector.py`, `trajectory.py` (saving files), `tasklog.py` (start/end log) and `constants.py`.
- `sim3d/`: the 3D simulation, built like the 2D one: `box3d.py`, `config.py`, `vector3.py`, `trajectory.py`. It reuses the helpers in `sim.config` and `sim.constants`.
- `main.py` and `main3d.py`: run with `python main.py [config]` or `python main3d.py [config]`. The default configs are `sim_config.toml` and `sim3d_config.toml`.
  - Each run appends a start line and an end line to `simulation.log`.
- `draw_trajectories.py`: replays the saved trajectories with turtle graphics.
- `tests/`: unittest, one file per module.

## Conventions
- **Trajectory files:** one file per body, one line per point: `x y z _ time id 0`.
  - In 2D, z is written as a bare `0`.
  - Only programs read these files, never people.
- **TOML configs:** the sections are `[simulation]`, `[output]` and `[[bodies]]`.
  - An unknown key is an error.
  - `name` in `[simulation]` is a placeholder; the code ignores it.
  - The 2D config has `vo`, the orbital speed along the tangent around the centre of mass. `velocity` takes precedence over it. `vo` doesn't exist in 3D.
- **Line endings:** LF in every `.py` file. Python on Windows writes CRLF in text mode, so open files with `newline=""` or use the Edit and Write tools.

## Commands
- Tests: `python -m unittest`, run from the project root. It uses `.venv`, where NumPy is installed.
- After a change, run the whole suite.

## Version control: Jujutsu (jj), not git
- To commit: `jj commit -m "0.NN short one-line description"`. Continue the numbering from `jj log`.
  - One line only, with no Co-Authored-By trailer.
  - Commit only when the user asks.
- Never push.
- Leave the user's own edits (configs, notes) out of a commit unless they ask for them, using `jj commit <paths>`.

## Data: do not read, do not commit
- The data folders (`Trajectories_dataset*`, `3d_dataset_*` and other `*dataset*` folders) hold files of up to 50 MB or more, and `.gitignore` ignores them.
- The configs in the repo can run for hours; for example, one runs 169,999,000 steps.
  - Don't run them as they are.
  - To test, use a copy with fewer steps and write its output to a temporary folder.

## Working with the user
- When a requirement is unclear, ask the user first instead of guessing.
- Keep new parts minimal and add unit tests with them.
