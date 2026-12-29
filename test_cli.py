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
    import runpy

    summary = runpy.run_path(str(exe))["summary"]
    assert "median=2.000000s" in summary([3000000000, 1000000000, 2000000000], 3)
    assert "median=" not in run("--bench", "2", "false", code=1)
    run("--bench", "0", "touch forbidden", code=2)
    assert not Path("forbidden").exists()
    run("--bench", "2", "--first-success", "true", code=2)
    assert run("--bench", "2", "echo a >> log", "echo b >> log").count("failed=0") == 2
    assert Path("log").read_text() == "a\nb\na\nb\n"
print("CLI checks passed")

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    s = run("--first-success", "--job", "a", "echo foo", "--job", "b", "sleep 1")
    assert "[a] foo" in s and "Winner a" in s and "winner-canceled 1 b" in s
    run("--job", "a", "touch fail", "--job", "a", "true", code=2)
    assert "parallel" in run("--dry-run", "touch fail")
    assert not Path("fail").exists()
    assert "failed 1" in run("--progress", "false", code=1)
    assert "fastest" in run("--bench", "1", "true")
    assert "timeout 1" in run("--timeout", "1s", "sleep 2", code=124)
