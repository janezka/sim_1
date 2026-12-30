# sim_1: gravity simulation in 2D and 3D

A small Newtonian N-body simulation in Python. Bodies (point masses) attract each other, and the program steps them forward in time. The initial scene is read from a TOML file, and each body's trajectory is saved to a text file. A turtle-graphics script replays the saved trajectories. The [2D simulation](sim/) and the [3D simulation](sim3d/) are separate packages.

## Installation

Requires Python 3.11 or newer (for `tomllib`) and NumPy.

```sh
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

## Configuration

A simulation is described in a TOML file. Examples: [sim_config.toml](sim_config.toml) (2D) and [sim3d_config.toml](sim3d_config.toml) (3D). An unknown key is reported as an error, so typos don't go unnoticed.

**`[simulation]`** sets the gravitational constant `G`, the number of `steps`, and the step length `dt`. `name` is a free-text label and is ignored.

**`[output]`** sets whether trajectories are recorded (`record`), how often (`record_every`, every Nth step), and the `folder` they are saved to.

**`[[bodies]]`** is repeated once per body. Each body has a `position`, a `mass` and a `velocity`: `[x, y]` in 2D, `[x, y, z]` in 3D. In 2D, `vo` can be given instead of `velocity`. It is a speed along the tangent around the centre of mass: positive moves counter-clockwise, negative clockwise.

## Running

```sh
python main.py                      # 2D, uses sim_config.toml
python main.py my_config.toml       # 2D, another configuration
python main3d.py                    # 3D, uses sim3d_config.toml
python draw_trajectories.py         # replay saved 2D trajectories
python draw_trajectories.py my_dataset_folder
```

Each run appends a start line and an end line to `simulation.log`. The start line gives the time, the configuration file and the output folder; the end line gives the time and the configuration file.

## Tests

```sh
python -m unittest
```

## Help

```sh
python main.py --help
python main3d.py --help
python draw_trajectories.py --help
```

## AI disclosure

This project was written with the help of AI, using [Claude Code](https://claude.com/claude-code) by Anthropic. The author directed the design, then reviewed and tested the code.

## License

[MIT](LICENSE)
