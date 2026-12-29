import os
import subprocess as sp
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("race")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    run("", code=2)
    s = run("exit 7", "echo done; echo err >&2", code=1)
    assert "exit=7" in s and "[2] done" in s and "[2] err" in s
    assert "x" * 65536 in run("python3 -c 'print(\"x\"*150000)'")
    assert "Winner 2" in run("--first-success", "exit 7", "sleep .1", "sleep 10")
    run("--first-success", "false", "false", code=1)
    run("--timeout", "1s", "sleep 20", code=124)
    run(
        "touch a; until test -e b; do sleep .01; done",
        "touch b; until test -e a; do sleep .01; done",
    )
    import signal
    import time

    p = sp.Popen([exe, "touch started; exec sleep 20"], stdout=sp.PIPE)
    try:
        for _ in range(100):
            if Path("started").exists():
                break
            time.sleep(0.02)
        assert Path("started").exists()
        p.send_signal(signal.SIGINT)
        assert p.wait(timeout=5) == 130
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
    assert run("--first-success", "true", "true").count("Winner") == 1
print("CLI checks passed")
