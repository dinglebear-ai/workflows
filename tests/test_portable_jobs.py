"""Run embedded job programs with disposable local inputs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


def job(filename):
    workflow = yaml.safe_load((ROOT / ".github/workflows" / filename).read_text())
    return next(iter(workflow["jobs"].values()))


def execute(filename, cwd, **env):
    step = next(s for s in job(filename)["steps"] if "PYCODE" in s.get("run", ""))
    code = step["run"].split("\n", 1)[1].rsplit("PYCODE", 1)[0]
    return subprocess.run([sys.executable, "-c", code], cwd=cwd,
                          env={**os.environ, **env}, capture_output=True, text=True)


class PortableJobs(unittest.TestCase):
    def test_per_prefix_floor_and_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "lcov.info").write_text("SF:src/api.rs\nDA:1,1\nDA:2,0\nSF:src/ui.rs\nDA:1,2\n")
            for prefix, floor, ok in [("src/api.rs", "50", True), ("src/api.rs", "51", False),
                                      ("src/missing/", "0", False), ("src/ui.rs", "100", True)]:
                result = execute("rust-coverage.yml", root, PREFIXES=prefix,
                                 OVERALL="65", CRITICAL=floor, GITHUB_STEP_SUMMARY=str(root / "summary"))
                self.assertEqual(result.returncode == 0, ok, result.stderr)

    def test_both_loaders_must_have_a_portable_transport(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for client in ("claude", "codex"):
                plugin = root / client
                plugin.mkdir()
                (plugin / "plugin.json").write_text(json.dumps({"name": client}))
                (plugin / "SKILL.md").write_text("# Example")
                (plugin / "mcp.json").write_text(json.dumps({"example": {"command": "example"}}))
            self.assertEqual(execute("mcp-plugin-contract.yml", root, PLUGIN_ROOT=".").returncode, 0)
            (root / "codex/mcp.json").write_text('{"example":{"command":"${CLAUDE_PLUGIN_ROOT}/example"}}')
            self.assertNotEqual(execute("mcp-plugin-contract.yml", root, PLUGIN_ROOT=".").returncode, 0)

    def test_mac_archive_is_native_and_not_published(self):
        build = job("hosted-mac-cli.yml")
        self.assertEqual(build["runs-on"], "macos-15")
        command = next(s["run"] for s in build["steps"] if "run" in s)
        self.assertIn("lipo -verify_arch arm64", command)
        self.assertIn("shasum -a 256 -c", command)
        self.assertNotIn("gh release", command)

    def test_retry_checks_visibility_without_republishing(self):
        steps = job("npm-trusted-publish.yml")["steps"]
        self.assertEqual(sum("npm publish " in step.get("run", "") for step in steps), 1)
        self.assertIn("npm view", steps[-1]["run"])
        self.assertNotIn("npm publish", steps[-1]["run"])

    def test_updated_action_consumers_keep_existing_contracts(self):
        def action_step(filename, action):
            return next(step for step in job(filename)["steps"]
                        if step.get("uses", "").startswith(action + "@"))

        for filename in ("fast-pnpm.yml", "hosted-web-release.yml", "pages-deploy.yml"):
            with self.subTest(workflow=filename):
                setup = action_step(filename, "pnpm/action-setup")
                self.assertEqual(setup["with"]["version"], "${{ inputs.pnpm-version }}")
                self.assertIs(setup["with"]["run_install"], False)
                self.assertTrue(any(step.get("name") == "Locked install"
                                    for step in job(filename)["steps"]))

        java = action_step("hosted-android-release.yml", "actions/setup-java")
        self.assertEqual(java["with"]["distribution"], "temurin")
        self.assertEqual(java["with"]["java-version"], "${{ inputs.java-version }}")
        # setup-java 6.3 no longer registers diagnostics by default.
        self.assertIs(java["with"]["problem-matcher"], True)

        pages = action_step("pages-deploy.yml", "actions/upload-pages-artifact")
        self.assertEqual(pages["with"]["path"], "${{ inputs.artifact-path }}")

        for filename in ("hosted-ci-images-release.yml", "hosted-container-release.yml"):
            with self.subTest(workflow=filename):
                scan = action_step(filename, "aquasecurity/trivy-action")
                self.assertIn("@${{ steps.build.outputs.digest }}", scan["with"]["image-ref"])
                self.assertEqual(scan["with"]["severity"], "CRITICAL,HIGH")
                self.assertIs(scan["with"]["ignore-unfixed"], True)
                self.assertEqual(scan["with"]["exit-code"], "1")
