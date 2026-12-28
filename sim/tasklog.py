"""Task log: one line when a simulation starts, one line when it ends.

Lines are appended to a plain text file (default simulation.log):

    2026-12-30 14:03:12 start config=sim_config.toml folder=Trajectories_dataset
    2026-12-30 18:10:00 end config=sim_config.toml
"""

from datetime import datetime

LOG_FILE = "simulation.log"


def _write(text, log_file):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{stamp} {text}\n")


def log_start(config, folder, log_file=LOG_FILE):
    """Log the start time, the configuration file name and the save folder."""
    _write(f"start config={config} folder={folder}", log_file)


def log_end(config, log_file=LOG_FILE):
    """Log the end time and the configuration file name."""
    _write(f"end config={config}", log_file)
