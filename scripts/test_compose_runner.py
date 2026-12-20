"""Exercise E2E isolation, preflight and cleanup without starting Docker."""

import base64
import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

RUNNER = Path(__file__).with_name("test_auth_e2e.py")


class ComposeRunnerTests(unittest.TestCase):
    def run_runner(
        self, key=None, failure=None, running="", unsafe=None, shutdown_failure=False
    ):
        calls = []
        config = {
            "services": {
                "api": {
                    "environment": {
                        "AEGIS_LOCAL_SECRET_KEY": key
                        if key is not None
                        else base64.urlsafe_b64encode(b"x" * 32).decode(),
                        "AEGIS_PROFILE": "test",
                        "AEGIS_DATABASE_URL": "postgresql://test-postgres/test",
                        "AEGIS_REDIS_URL": "redis://test-redis/0",
                    },
                    "tmpfs": ["/var/lib/aegis/reports:uid=10001"],
                },
                "worker": {"environment": {"AEGIS_REDIS_URL": "redis://test-redis/0"}},
                "test-postgres": {"tmpfs": ["/var/lib/postgresql/data"]},
                "test-redis": {"tmpfs": ["/data"]},
            }
        }
        if unsafe == "volume":
            config["services"]["test-redis"]["volumes"] = ["saved:/data"]
        elif unsafe == "worker":
            config["services"]["worker"]["environment"]["AEGIS_REDIS_URL"] = (
                "redis://redis/0"
            )
        elif unsafe == "reports":
            config["services"]["api"]["tmpfs"] = []

        def run(args, **kwargs):
            calls.append(args)
            if "config" in args:
                self.assertTrue(kwargs["capture_output"])
                return subprocess.CompletedProcess(args, 0, stdout=json.dumps(config))
            if "ps" in args:
                if "--all" in args:
                    return subprocess.CompletedProcess(
                        args,
                        0,
                        stdout="api 137\nworker 0"
                        if shutdown_failure
                        else "api 0\nworker 0",
                    )
                return subprocess.CompletedProcess(args, 0, stdout=running)
            if (failure == "browser" and args[0] == "pnpm") or (
                failure == "startup" and "up" in args
            ):
                raise subprocess.CalledProcessError(1, args)
            return subprocess.CompletedProcess(args, 0)

        with patch("subprocess.run", side_effect=run), patch("sys.argv", [str(RUNNER)]):
            try:
                runpy.run_path(str(RUNNER), run_name="__main__")
            except (SystemExit, subprocess.CalledProcessError) as exc:
                return calls, exc
        return calls, None

    def assert_read_only(self, calls):
        self.assertTrue(all("config" in call or "ps" in call for call in calls))

    def test_missing_or_invalid_key_stops_before_stack_mutation(self):
        for key in ("", "invalid", base64.urlsafe_b64encode(b"short").decode()):
            calls, error = self.run_runner(key=key)
            self.assertIsInstance(error, SystemExit)
            self.assert_read_only(calls)

    def test_retained_storage_is_rejected(self):
        for unsafe in ("volume", "worker", "reports"):
            calls, error = self.run_runner(unsafe=unsafe)
            self.assertIsInstance(error, SystemExit)
            self.assert_read_only(calls)

    def test_active_application_is_not_replaced(self):
        for name in ("api", "worker", "web", "scanner-worker", "grafana"):
            calls, error = self.run_runner(running=name)
            self.assertIsInstance(error, SystemExit)
            self.assert_read_only(calls)

    def test_success_and_failures_clean_only_owned_services(self):
        for failure in (None, "browser", "startup"):
            calls, error = self.run_runner(
                failure=failure, running="postgres\nredis\ntest-postgres\ntest-redis"
            )
            self.assertEqual(error is not None, failure is not None)
            compose = [call for call in calls if call[0] != "pnpm"]
            self.assertTrue(any("stop" in call for call in compose))
            self.assertIn("rm", compose[-1])
            self.assertNotIn("postgres", compose[-1])
            self.assertNotIn("redis", compose[-1])
            for call in compose:
                self.assertEqual(call[call.index("-p") + 1], "aegisforge")
                self.assertIn("docker-compose.test.yml", call)
                for forbidden in ("down", "-v", "--volumes", "--remove-orphans"):
                    self.assertNotIn(forbidden, call)

    def test_forced_shutdown_fails_but_still_removes_only_owned_services(self):
        calls, error = self.run_runner(shutdown_failure=True)
        self.assertIsInstance(error, SystemExit)
        self.assertIn("did not stop cleanly", str(error))
        self.assertIn("rm", calls[-1])
        self.assertNotIn("-v", calls[-1])
        self.assertNotIn("postgres", calls[-1])


if __name__ == "__main__":
    unittest.main()
