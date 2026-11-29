from __future__ import annotations

import os
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from tests.support import REPO


@unittest.skipIf(os.name == "nt", "POSIX/Linux repository launchers")
class LinuxLauncherTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)

    def _free_port(self) -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])

    def test_jeb_sh_runs_from_another_working_directory_and_via_symlink(self):
        isolated = self.base / "repo with spaces"
        (isolated / ".venv/bin").mkdir(parents=True)
        launcher = isolated / "jeb.sh"
        shutil.copyfile(REPO / "jeb.sh", launcher)
        launcher.chmod(0o755)
        fake_python = isolated / ".venv/bin/python"
        fake_python.write_text('#!/usr/bin/env sh\nprintf "ARGS=%s\\n" "$*"\n', encoding="utf-8")
        fake_python.chmod(0o755)

        isolated_res = subprocess.run(
            [str(launcher), "status"],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(isolated_res.returncode, 0, isolated_res.stderr)
        self.assertIn(f"ARGS=-m jeb --root {isolated.resolve()} work status", isolated_res.stdout)

        link_dir = self.base / "link dir & tools"
        link_dir.mkdir()
        iso_link = link_dir / "jeb-iso-link"
        iso_link.symlink_to(launcher)
        iso_linked = subprocess.run(
            [str(iso_link), "status"],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(iso_linked.returncode, 0, iso_linked.stderr)
        self.assertIn(f"ARGS=-m jeb --root {isolated.resolve()} work status", iso_linked.stdout)

        if not (REPO / ".venv/bin/python").is_file():
            return

        result = subprocess.run(
            [str(REPO / "jeb.sh"), "status"],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Real project workspace", result.stdout)
        self.assertIn(str(REPO), result.stdout)

        symlink = link_dir / "jeb-link"
        symlink.symlink_to(REPO / "jeb.sh")
        linked = subprocess.run(
            [str(symlink), "status"],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(linked.returncode, 0, linked.stderr)
        self.assertIn(str(REPO), linked.stdout)

    def test_jeb_sh_missing_environment_explains_setup_without_installing(self):
        folder = self.base / "repo with spaces & punctuation"
        folder.mkdir()
        launcher = folder / "jeb.sh"
        shutil.copyfile(REPO / "jeb.sh", launcher)
        launcher.chmod(0o755)
        result = subprocess.run(
            [str(launcher), "status"],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("README.md", result.stderr)
        self.assertFalse((folder / ".venv").exists())

    def test_start_reading_demo_sh_checks_args_node_venv_port_and_xdg_open_on_wayland(self):
        help_res = subprocess.run(
            [str(REPO / "start-reading-demo.sh"), "--help"],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(help_res.returncode, 0, help_res.stderr)

        bad_arg = subprocess.run(
            [str(REPO / "start-reading-demo.sh"), "--unknown"],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(bad_arg.returncode, 2)

        isolated = self.base / "desk & demo"
        (isolated / "web").mkdir(parents=True)
        (isolated / ".venv/bin").mkdir(parents=True)
        (isolated / "fakebin").mkdir()
        launcher = isolated / "start-reading-demo.sh"
        shutil.copyfile(REPO / "start-reading-demo.sh", launcher)
        launcher.chmod(0o755)

        fake_node = isolated / "fakebin/node"
        fake_node.write_text("#!/usr/bin/env sh\nexit 1\n", encoding="utf-8")
        fake_node.chmod(0o755)
        old_node_res = subprocess.run(
            [str(launcher), "--no-open"],
            env={"PATH": f"{isolated / 'fakebin'}:/usr/bin:/bin"},
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(old_node_res.returncode, 2)
        self.assertIn("Node.js 22", old_node_res.stderr)

        fake_node.unlink()
        missing_venv = subprocess.run(
            [str(launcher), "--no-open"],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(missing_venv.returncode, 2)
        self.assertIn("Python environment is missing", missing_venv.stderr)

        fake_python = isolated / ".venv/bin/python"
        fake_python.write_text("#!/usr/bin/env sh\nexit 0\n", encoding="utf-8")
        fake_python.chmod(0o755)

        bad_port = subprocess.run(
            [str(launcher), "--no-open"],
            env={**os.environ, "PORT": "80"},
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(bad_port.returncode, 2)
        self.assertIn("1024 to 65535", bad_port.stderr)

        opened_log = isolated / "opened.txt"
        fake_xdg = isolated / "fakebin/xdg-open"
        fake_xdg.write_text(
            f'#!/usr/bin/env sh\nprintf "%s\\n" "$1" > "{opened_log}"\n',
            encoding="utf-8",
        )
        fake_xdg.chmod(0o755)

        (isolated / "web/reading-dev.mjs").write_text(
            "import http from 'node:http';\n"
            "const port = Number(process.env.PORT);\n"
            "const server = http.createServer((_, res) => res.end('ok'));\n"
            "server.listen(port, '127.0.0.1', () => console.log('ready'));\n"
            "process.on('SIGTERM', () => server.close(() => process.exit(0)));\n",
            encoding="utf-8",
        )
        port = self._free_port()
        env = {
            **os.environ,
            "PATH": f"{isolated / 'fakebin'}:{os.environ.get('PATH', '')}",
            "PORT": str(port),
            "WAYLAND_DISPLAY": "wayland-0",
            "JEB_NO_OPEN": "0",
        }
        proc = subprocess.Popen(
            [str(launcher)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + 10.0
            while not opened_log.exists() and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertTrue(opened_log.exists(), "Expected xdg-open to launch under Wayland")
            self.assertEqual(
                opened_log.read_text("utf-8").strip(), f"http://127.0.0.1:{port}/#desk"
            )
        finally:
            proc.terminate()
            stdout, stderr = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, stderr or stdout)

    def test_install_desktop_entry_creates_valid_kde_xdg_desktop_file_and_uninstalls(self):
        apps_dir = self.base / "xdg data/applications"
        installer = REPO / "assets/linux/install-desktop-entry.sh"
        install = subprocess.run(
            [str(installer), "--applications-dir", str(apps_dir)],
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )
        self.assertEqual(install.returncode, 0, install.stderr)
        desktop = apps_dir / "jeb-reading-desk.desktop"
        self.assertTrue(desktop.is_file())
        content = desktop.read_text("utf-8")
        self.assertIn(f"Icon={REPO}/assets/brand/icon.svg", content)
        self.assertIn(f"Path={REPO}", content)
        self.assertIn("Terminal=true", content)
        self.assertIn(f'"{REPO}/start-reading-demo.sh"', content)

        if shutil.which("desktop-file-validate"):
            validated = subprocess.run(
                ["desktop-file-validate", str(desktop)],
                capture_output=True,
                encoding="utf-8",
                timeout=10,
            )
            self.assertEqual(validated.returncode, 0, validated.stdout + validated.stderr)

        uninstall = subprocess.run(
            [str(installer), "--uninstall", "--applications-dir", str(apps_dir)],
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )
        self.assertEqual(uninstall.returncode, 0, uninstall.stderr)
        self.assertFalse(desktop.exists())
