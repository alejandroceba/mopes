"""Check the course environment, isolating native crashes in subprocesses.

Run from an extracted exercise package or the repository root with Python 3.11::

    python tools/check_environment.py --full --output environment_check.json

This tests installation and tiny computations, not exercise correctness or a
VS Code frontend. The JSON includes the interpreter, package versions, stdout,
stderr and process exit codes. Review local paths before sharing it publicly.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import site
import struct
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
# tools/check_environment.py, in a student package and in the repository.
SCRIPT = Path(__file__).resolve().parent.name + "/" + Path(__file__).name
PACKAGES = ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "cmcrameri",
            "jupyterlab", "ipykernel", "tensorflow", "tensorflow-cpu",
            "tensorflow-intel", "torch", "gymnasium", "stable-baselines3", "psutil")


def _text(value) -> str:
    """TimeoutExpired may contain bytes even when Popen uses text mode."""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""


def _stop_process_tree(process) -> list[str]:
    """Stop only this probe and its children, including a spawned Jupyter kernel."""
    notes = []
    try:
        import psutil
        root = psutil.Process(process.pid)
        # Keep Process objects, not a fresh PID lookup after termination. psutil
        # checks process identity when signalling to guard against PID reuse.
        children = root.children(recursive=True)
        targets = children + [root]
        for target in targets:
            try:
                target.terminate()
            except psutil.NoSuchProcess:
                pass
            except psutil.AccessDenied as error:
                notes.append("Could not terminate probe process: " + str(error))
        _, alive = psutil.wait_procs(targets, timeout=3)
        for target in alive:
            try:
                target.kill()
            except psutil.NoSuchProcess:
                pass
            except psutil.AccessDenied as error:
                notes.append("Could not kill probe process: " + str(error))
        _, alive = psutil.wait_procs(alive, timeout=3)
        if alive:
            notes.append("Some probe processes did not exit after termination.")
    except ImportError:
        notes.append("psutil is missing; only the direct probe could be stopped.")
    except psutil.NoSuchProcess:
        pass
    except (OSError, psutil.AccessDenied) as error:
        notes.append("Probe process-tree cleanup failed: " + str(error))
    finally:
        # Also works if psutil could not be imported or the parent disappeared.
        if process.poll() is None:
            try:
                process.kill()
            except OSError as error:
                notes.append("Could not stop the direct probe: " + str(error))
    return notes


def run_isolated(command: list[str], timeout: int, environment: dict) -> dict:
    """Capture native failures; on timeout retain output and stop child kernels."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, errors="replace", env=environment, cwd=ROOT)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return {"passed": process.returncode == 0, "returncode": process.returncode,
                "stdout": stdout, "stderr": stderr, "timed_out": False}
    except subprocess.TimeoutExpired as error:
        notes = _stop_process_tree(process)
        try:
            # communicate() returns all buffered output, not just the remainder.
            stdout, stderr = process.communicate(timeout=5)
        except subprocess.TimeoutExpired as cleanup_error:
            stdout = _text(cleanup_error.output or error.output)
            stderr = _text(cleanup_error.stderr or error.stderr)
            notes.append("Output pipes remained open after stopping the probe.")
        message = "Timed out after {} seconds".format(timeout)
        return {"passed": False, "returncode": process.returncode,
                "stdout": _text(stdout), "stderr": _text(stderr) + "\n" + message,
                "timed_out": True, "cleanup_notes": notes}


def _plot_smoke() -> None:
    # support/ holds course_runtime.py in the repository and in the student ZIP.
    sys.path.insert(0, str(ROOT / "support"))
    from course_runtime import configure_plotting, save_figure, runtime_info
    with tempfile.TemporaryDirectory(prefix="mopes-plot-") as folder:
        plt = configure_plotting(Path(folder) / "mplconfig")
        fig, ax = plt.subplots(figsize=(3, 2))
        ax.plot([0, 1, 2], [0, 1, 0], label="Smoke test")
        ax.legend()
        target = Path(folder) / "plot.png"
        save_figure(target, figure=fig, display=False)
        assert target.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        print(json.dumps(runtime_info()))


def run_probe(name: str) -> None:
    if name == "scientific":
        import numpy as np
        import pandas as pd
        from scipy.optimize import Bounds, linprog, milp
        from sklearn.cluster import KMeans, AgglomerativeClustering
        from sklearn.ensemble import GradientBoostingRegressor
        from sklearn.tree import DecisionTreeRegressor
        assert linprog([1.0], bounds=[(2, 3)], method="highs").success
        result = milp([1.0], integrality=[1], bounds=Bounds([1.5], [3]))
        assert result.success and np.isclose(result.x[0], 2)
        x = np.array([[0., 0.], [0., 1.], [8., 8.], [8., 9.]])
        assert pd.DataFrame(x).shape == (4, 2)
        KMeans(n_clusters=2, n_init=2, random_state=0).fit(x)
        AgglomerativeClustering(n_clusters=2).fit(x)
        for estimator in (DecisionTreeRegressor(random_state=0),
                          GradientBoostingRegressor(n_estimators=2, random_state=0)):
            estimator.fit(x, np.arange(4)).predict(x)
        print("NumPy/pandas, LP/MILP (HiGHS), trees, boosting and clustering passed")
    elif name == "plot":
        _plot_smoke()
    elif name == "jupyter":
        import ipykernel
        import jupyterlab
        import nbformat
        from jupyter_client import KernelManager
        km = KernelManager(kernel_name="python3")
        km.kernel_spec.argv = [sys.executable, "-s", "-m", "ipykernel_launcher", "-f", "{connection_file}"]
        with tempfile.TemporaryDirectory(prefix="mopes-kernel-") as folder:
            km.connection_file = str(Path(folder) / "kernel.json")
            try:
                # Explicit argv avoids accidentally testing a stale user kernelspec.
                kernel_environment = os.environ.copy()
                kernel_environment["PYTHONNOUSERSITE"] = "1"
                km.start_kernel(env=kernel_environment,
                                extra_arguments=["--IPKernelApp.exec_lines=[]"])
                client = km.client()
                client.start_channels()
                try:
                    client.wait_for_ready(timeout=40)
                    code = ("import sys, site\nassert not site.ENABLE_USER_SITE\nassert sys.executable == " + repr(sys.executable)
                            + "\nprint(sys.executable)\n"
                            + "sys.path[:0] = " + repr([str(ROOT / "support")])
                            + "\nfrom course_runtime import configure_plotting, show_figure\n"
                            + "plt = configure_plotting()\nfig, ax = plt.subplots()\n"
                            + "ax.plot([0, 1], [0, 1])\nshow_figure(fig)\n")
                    messages = []
                    reply = client.execute_interactive(code, timeout=45, output_hook=messages.append)
                    assert reply["content"]["status"] == "ok"
                    assert any("image/png" in message.get("content", {}).get("data", {})
                               for message in messages), "Kernel did not display a PNG image"
                finally:
                    client.stop_channels()
            finally:
                if km.has_kernel:
                    km.shutdown_kernel(now=True)
        print("Jupyter kernel started and executed a cell")
    elif name == "tensorflow":
        import numpy as np
        import tensorflow as tf
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.config.threading.set_inter_op_parallelism_threads(1)
        tf.keras.utils.set_random_seed(7)
        for layer in (tf.keras.layers.SimpleRNN(2), tf.keras.layers.LSTM(2)):
            model = tf.keras.Sequential([tf.keras.layers.Input((4, 2)), layer,
                                         tf.keras.layers.Dense(1)])
            model.compile(optimizer="adam", loss="mse")
            loss = model.train_on_batch(np.ones((4, 4, 2)), np.zeros((4, 1)))
            assert np.isfinite(loss)
        cnn = tf.keras.Sequential([tf.keras.layers.Input((8, 8, 1)),
                                   tf.keras.layers.Conv2D(2, 3),
                                   tf.keras.layers.GlobalAveragePooling2D(),
                                   tf.keras.layers.Dense(1)])
        cnn.compile(optimizer="adam", loss="mse")
        assert np.isfinite(cnn.train_on_batch(np.ones((4, 8, 8, 1)), np.zeros((4, 1))))
        _plot_smoke()
        print("TensorFlow RNN, LSTM, CNN training and subsequent plotting passed")
    elif name == "torch_rl":
        import gymnasium as gym
        import torch
        from stable_baselines3 import PPO
        from stable_baselines3.common.env_checker import check_env
        torch.set_num_threads(1)
        env = gym.make("CartPole-v1")
        try:
            check_env(env.unwrapped)
            model = PPO("MlpPolicy", env, n_steps=16, batch_size=16,
                        n_epochs=1, seed=7, device="cpu", verbose=0)
            model.learn(total_timesteps=32)
            assert torch.isfinite(torch.tensor([1.0])).all()
            _plot_smoke()
        finally:
            env.close()
        print("PyTorch, Gymnasium, PPO training and subsequent plotting passed")
    else:
        raise ValueError(name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Also test RNN/LSTM/CNN and PPO")
    parser.add_argument("--output", type=Path, default=Path("environment_check.json"))
    parser.add_argument("--timeout", type=int, default=180, help="Seconds per isolated check")
    parser.add_argument("--probe", choices=["scientific", "plot", "jupyter", "tensorflow", "torch_rl"],
                        help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be a positive number of seconds")
    if args.probe:
        run_probe(args.probe)
        return 0
    supported = sys.version_info[:2] == (3, 11) and struct.calcsize("P") * 8 == 64
    architecture = platform.machine().lower()
    supported = supported and ((sys.platform in ("win32", "linux") and architecture in ("amd64", "x86_64"))
                               or (sys.platform == "darwin" and architecture in ("x86_64", "arm64")))
    user_site_isolated = not bool(site.ENABLE_USER_SITE)
    report = {"utc": datetime.now(timezone.utc).isoformat(), "executable": sys.executable,
              "python": sys.version, "platform": platform.platform(),
              "architecture": platform.machine(), "supported_runtime": supported,
              "user_site_enabled": site.ENABLE_USER_SITE,
              "user_site_path": site.getusersitepackages(),
              "user_site_isolated": user_site_isolated,
              "package_metadata_scope": ("main interpreter, user site disabled" if user_site_isolated else
                                         "main interpreter, user site enabled; versions may differ from isolated checks"),
              "checks_use_python_no_user_site": True,
              "full": args.full, "packages": {}, "checks": []}
    for package in PACKAGES:
        try:
            report["packages"][package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            report["packages"][package] = None
    print("Interpreter:", sys.executable, flush=True)
    if not user_site_isolated:
        print("FAIL: Python user-site packages are enabled; unrelated pip --user packages can leak into this environment.")
        print("Activate the course environment created from environment.yml and register its kernel as documented.")
        print("Or set PYTHONNOUSERSITE=1 before starting Python, then rerun with python -s " + SCRIPT + " --full.")
        print("Checks below intentionally use isolated child interpreters; their success does not validate this unisolated interpreter.")
    if not supported:
        print("FAIL: Use a 64-bit Python 3.11 course environment. System Python 3.14 can remain installed.")
        print("See the setup instructions in README.md (student package) or docs/lecturer_guide.md (repository); "
              "native Windows/Linux ARM is unsupported.")
    else:
        environment = os.environ.copy()
        environment.update(MPLBACKEND="Agg", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                           MKL_NUM_THREADS="1", TF_NUM_INTRAOP_THREADS="1",
                           TF_NUM_INTEROP_THREADS="1", TF_CPP_MIN_LOG_LEVEL="2",
                           PYTHONNOUSERSITE="1")
        checks = ["pip_check", "scientific", "plot", "jupyter"]
        if args.full:
            checks += ["tensorflow", "torch_rl"]
        for name in checks:
            command = ([sys.executable, "-s", "-m", "pip", "check"] if name == "pip_check" else
                       [sys.executable, "-s", str(Path(__file__).resolve()), "--probe", name])
            started = time.perf_counter()
            print("Checking " + name + " ...", flush=True)
            item = {"name": name, **run_isolated(command, args.timeout, environment)}
            item["seconds"] = round(time.perf_counter() - started, 3)
            report["checks"].append(item)
            print(("PASS " if item["passed"] else "FAIL ") + name, flush=True)
            if not item["passed"]:
                print(item["stderr"][-3000:], flush=True)
    report["passed"] = supported and user_site_isolated and all(item["passed"] for item in report["checks"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Report:", args.output.resolve())
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
