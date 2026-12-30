import runpy
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

tool = Path(__file__).resolve().with_name("covai-keys")
with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)):
    mod = runpy.run_path(str(tool))
    app, archive = [secrets.token_hex(20) for i in range(2)]

    def cli(*args, password=archive, fail=False):
        with patch.object(sys, "argv", ["covai-keys", *map(str, args)]), patch("getpass.getpass", return_value=password):
            try:
                mod["main"]()
            except (ValueError, subprocess.CalledProcessError, FileExistsError):
                if not fail:
                    raise
            else:
                assert not fail, args

    cli("create", "demo", password=app)
    cli("create", "demo", password=app, fail=True)
    key = mod["keys"] / "demo.p12"
    original = key.read_bytes()
    cli("backup")
    path, = mod["backups"].glob("*.7z")
    subprocess.run(["sha256sum", "--check", path.name + ".sha256"], cwd=mod["root"], check=True)
    sha = mod["digest"](path.read_bytes())
    cli("copy", path, sha, home)
    copy = Path(home) / path.name
    cli("verify", copy, sha)
    cli("verify", copy, sha, password=app, fail=True)
    cli("restore", copy, sha, fail=True)
    key.unlink()
    cli("restore", copy, sha)
    assert key.read_bytes() == original
    subprocess.run(["keytool", "-list", "-alias", "demo", "-keystore", key],
                   input=(app + "\n").encode(), check=True, stdout=subprocess.DEVNULL)
    copy.write_bytes(copy.read_bytes()[:-1])
    cli("check", copy, sha, fail=True)
    print("Recovery tests passed")
