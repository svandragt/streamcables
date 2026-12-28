import os
import subprocess
import sys


def test_first_run_creates_settings_file(tmp_path):
    # appdirs uses HOME on macOS and XDG_DATA_HOME on Linux.
    env = {**os.environ, "HOME": str(tmp_path), "XDG_DATA_HOME": str(tmp_path)}
    data_dir = tmp_path
    if sys.platform == "darwin":
        data_dir = tmp_path / "Library" / "Application Support"

    result = subprocess.run(
        [sys.executable, "-m", "streamcables.streamcables"],
        check=False,
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )

    assert (data_dir / "StreamCables" / "settings.toml").exists()
    assert "Traceback" not in result.stderr
