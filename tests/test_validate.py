from __future__ import annotations

import json
import pathlib
import subprocess
import tempfile
import unittest

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[1]


class WorkflowLibraryTests(unittest.TestCase):
    def test_catalog_profiles_are_nonempty(self) -> None:
        catalog = json.loads((ROOT / "catalog.json").read_text())
        self.assertTrue(catalog["profiles"])
        for name, workflows in catalog["profiles"].items():
            with self.subTest(profile=name):
                self.assertTrue(workflows)

    def test_reusable_workflows_have_inputs_mapping(self) -> None:
        catalog = json.loads((ROOT / "catalog.json").read_text())
        kinds = {item["file"]: item["kind"] for item in catalog["workflows"]}
        for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
            if kinds[path.name] == "internal":
                continue
            workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
            with self.subTest(workflow=path.name):
                call = workflow["on"]["workflow_call"]
                self.assertIsInstance(call, dict)

    def test_no_template_is_empty(self) -> None:
        for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
            with self.subTest(workflow=path.name):
                self.assertGreater(path.stat().st_size, 200)

    def test_starters_use_immutable_workflow_placeholder(self) -> None:
        starters = ROOT / "starters"
        self.assertEqual(
            {path.stem for path in starters.glob("*.yml")},
            {"rust", "python", "node", "pnpm", "bun"},
        )
        for path in starters.glob("*.yml"):
            with self.subTest(starter=path.name):
                text = path.read_text()
                self.assertIn("@__WORKFLOWS_SHA__", text)
                self.assertNotIn("@main", text)

    def test_caller_inputs_match_reusable_interfaces(self) -> None:
        callers = list((ROOT / "starters").glob("*.yml"))
        callers.extend((ROOT / "templates/callers").glob("*.yml"))
        for caller in sorted(callers):
            workflow = yaml.load(caller.read_text(), Loader=yaml.BaseLoader)
            for job_name, job in workflow["jobs"].items():
                uses = job.get("uses", "")
                if "dinglebear-ai/workflows/.github/workflows/" not in uses:
                    continue
                reusable_name = uses.split("/.github/workflows/", 1)[1].split("@", 1)[0]
                reusable = yaml.load(
                    (ROOT / ".github/workflows" / reusable_name).read_text(),
                    Loader=yaml.BaseLoader,
                )
                accepted = set(
                    reusable["on"]["workflow_call"].get("inputs", {})
                )
                supplied = set(job.get("with", {}))
                with self.subTest(caller=caller.name, job=job_name):
                    self.assertFalse(supplied - accepted)

    def test_release_caller_templates_are_release_only(self) -> None:
        for caller in sorted((ROOT / "templates/callers").glob("*release.yml")):
            workflow = yaml.load(caller.read_text(), Loader=yaml.BaseLoader)
            with self.subTest(caller=caller.name):
                self.assertEqual(set(workflow["on"]), {"release"})
                self.assertEqual(
                    workflow["on"]["release"]["types"],
                    ["published"],
                )

    def test_ci_images_pin_exact_base_manifests(self) -> None:
        for profile in ("rust", "python", "typescript"):
            dockerfile = (ROOT / "images" / profile / "Dockerfile").read_text()
            with self.subTest(profile=profile):
                first_from = next(
                    line for line in dockerfile.splitlines() if line.startswith("FROM ")
                )
                self.assertRegex(first_from, r"@sha256:[0-9a-f]{64}$")
                self.assertIn("ci-image-smoke", dockerfile)

    def test_python_contract_uses_uv_ruff_ty_and_pytest(self) -> None:
        workflow = (ROOT / ".github/workflows/fast-python.yml").read_text()
        dockerfile = (ROOT / "images/python/Dockerfile").read_text()
        smoke = (ROOT / "images/smoke.sh").read_text()
        for tool in ("uv", "ruff", "ty", "pytest"):
            with self.subTest(tool=tool):
                self.assertIn(tool, workflow)
                self.assertIn(tool, dockerfile)
                self.assertIn(f"{tool} --version", smoke)

    def test_hosted_python_wheels_use_platform_specific_architectures(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-python-wheels.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        matrix = workflow["jobs"]["wheels"]["strategy"]["matrix"]["include"]
        architectures = {entry["platform"]: entry.get("arch") for entry in matrix}

        self.assertEqual(
            architectures,
            {"linux": "x86_64", "macos": "x86_64", "windows": "AMD64"},
        )
        text = (ROOT / ".github/workflows/hosted-python-wheels.yml").read_text()
        self.assertIn("CIBW_ARCHS: ${{ matrix.arch }}", text)
        self.assertIn(
            "CIBW_ENVIRONMENT_MACOS: MACOSX_DEPLOYMENT_TARGET=10.12",
            text,
        )

    def test_npm_trusted_publish_is_token_free_and_oidc_capable(self) -> None:
        path = ROOT / ".github/workflows/npm-trusted-publish.yml"
        workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        call = workflow["on"]["workflow_call"]
        publish = workflow["jobs"]["publish"]
        text = path.read_text()

        self.assertNotIn("secrets", call)
        self.assertNotIn("env", publish)
        self.assertEqual(call["inputs"]["node-version"]["default"], "24")
        self.assertEqual(call["inputs"]["npm-version"]["default"], "11.21.3")
        self.assertIn('npm install --global "npm@${NPM_VERSION}"', text)
        self.assertNotIn("NODE_AUTH_TOKEN", text)
        self.assertNotIn("NPM_TOKEN", text)
        self.assertNotIn("npm whoami", text)

    def test_marketplace_caches_are_independently_optional(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/marketplace-ci.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        inputs = workflow["on"]["workflow_call"]["inputs"]
        self.assertEqual(inputs["enable-python-cache"]["default"], "true")
        self.assertEqual(inputs["enable-node-cache"]["default"], "true")
        self.assertEqual(inputs["validation-setup-command"]["default"], "")
        text = (ROOT / ".github/workflows/marketplace-ci.yml").read_text()
        self.assertIn(
            "cache: ${{ inputs.enable-python-cache && 'pip' || '' }}",
            text,
        )
        self.assertIn(
            "cache: ${{ inputs.enable-node-cache && 'npm' || '' }}",
            text,
        )
        self.assertLess(
            text.index("- name: Install validation tools"),
            text.index("- name: Validate manifests, schemas, generators, and tests"),
        )

    def test_kache_action_uses_shard_capable_pin(self) -> None:
        pinned = (
            "kunobi-ninja/kache-action"
            "@66f8e9fa2c4dc1d4e3e1b2018a2cd8161ae41288"
        )
        for workflow_name in (
            "hosted-incus-image.yml",
            "hosted-rust-release.yml",
        ):
            text = (ROOT / ".github/workflows" / workflow_name).read_text()
            with self.subTest(workflow=workflow_name):
                self.assertIn(pinned, text)
                self.assertIn("\n          namespace:", text)
                self.assertIn('\n          pr-comment: "false"', text)

    def test_canary_keeps_shared_credentials_off_pull_requests(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-kache-canary.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        for job_name in ("seed", "verify"):
            job = workflow["jobs"][job_name]
            self.assertIn("github.event_name == 'push'", job["if"])
            self.assertIn("github.ref_protected", job["if"])
            self.assertIn("github.ref == 'refs/heads/main'", job["if"])
            cache = next(step for step in job["steps"] if "kache-action@" in step.get("uses", ""))
            self.assertEqual(cache["with"]["s3-prefix"], "${{ env.CANARY_CACHE_PREFIX }}")
        self.assertEqual(workflow["on"]["push"]["branches"], ["main"])
        self.assertNotIn("schedule", workflow["on"])
        self.assertIn("github.run_id", workflow["env"]["CANARY_CACHE_PREFIX"])
        self.assertIn("kache-2.6.1", workflow["env"]["CANARY_CACHE_PREFIX"])
        self.assertNotIn("secrets.", str(workflow["jobs"]["pr-build"]))

    def test_canary_upload_is_scoped_to_its_build_root(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-kache-canary.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        steps = workflow["jobs"]["seed"]["steps"]
        upload = next(step for step in steps if step.get("name") == "Drain seed transfers and upload the canary workspace")
        self.assertIn('kache sync --push --manifest-path "$CANARY_MANIFEST"', upload["run"])
        self.assertLess(upload["run"].index("kache daemon stop"), upload["run"].index("kache sync"))
        self.assertIn("Uploaded:", upload["run"])
        self.assertIn("Listing remote keys", upload["run"])
        verify = workflow["jobs"]["verify"]["steps"]
        self.assertTrue(any("Downloaded:" in step.get("run", "") for step in verify))
        self.assertTrue(any(".misses == 0" in step.get("run", "") for step in verify))

    def test_canary_recognizes_one_uploaded_key(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-kache-canary.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        steps = workflow["jobs"]["seed"]["steps"]
        upload = next(step for step in steps if step.get("name") == "Drain seed transfers and upload the canary workspace")
        pattern = upload["run"].split("grep -Eq '", 1)[1].split("'", 1)[0]
        listing = "Listing remote keys for 1 crate...INFO loaded S3 credentials\n"
        cases = {
            listing + " 1 key\nNothing to sync.\n": 0,
            "Listing remote keys... 1 keys\n": 0,
            "Uploaded: 1/1\n": 0,
            listing + " 0 keys\n": 1,
            listing + " 11 keys\n": 1,
            listing + "error: listing remote keys: PermissionDenied\n": 1,
        }
        for log, expected in cases.items():
            with self.subTest(log=log):
                result = subprocess.run(["grep", "-Eq", pattern], input=log, text=True, check=False)
                self.assertEqual(result.returncode, expected)

    def test_platform_release_cache_stays_credentialless(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-rust-platform-release.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        steps = workflow["jobs"]["build"]["steps"]
        cache = next(step for step in steps if "kache-action@" in step.get("uses", ""))
        self.assertEqual(cache["with"]["github-cache"], "true")
        self.assertEqual(cache["with"]["pr-comment"], "false")
        self.assertFalse(any(key.startswith("s3-") for key in cache["with"]))
        self.assertFalse(workflow["on"]["workflow_call"].get("secrets"))
        self.assertLess(steps.index(cache), next(
            index for index, step in enumerate(steps) if step.get("name") == "Build release"
        ))

    def test_fast_rust_uses_private_fleet_kache_contract(self) -> None:
        path = ROOT / ".github/workflows/fast-rust.yml"
        workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        call = workflow["on"]["workflow_call"]
        self.assertEqual(call["secrets"]["KACHE_S3_ACCESS_KEY"]["required"], "false")
        self.assertEqual(call["secrets"]["KACHE_S3_SECRET_KEY"]["required"], "false")
        text = path.read_text()
        self.assertIn("runs-on: ci-pool-rust", text)
        self.assertIn("uses: ./.github/actions/setup-rust-kache", text)
        self.assertEqual(call["inputs"]["toolchain"]["default"], "1.99.1")
        self.assertIn("s3-endpoint: ${{ vars.KACHE_S3_ENDPOINT }}", text)
        self.assertIn('enable-cache: "true"', text)
        self.assertNotIn("kunobi-ninja/kache-action", text)
        self.assertNotIn("s3.tootie.tv", text)

    def test_fast_rust_supports_optional_project_setup(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/fast-rust.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        setup = workflow["on"]["workflow_call"]["inputs"]["setup-command"]
        self.assertEqual(setup["default"], "")
        uv_version = workflow["on"]["workflow_call"]["inputs"]["uv-version"]
        self.assertEqual(uv_version["default"], "")
        text = (ROOT / ".github/workflows/fast-rust.yml").read_text()
        self.assertIn(
            "astral-sh/setup-uv@08807647e7069bb48b6ef5acd8ec9567f424441b",
            text,
        )
        self.assertLess(
            text.index("- name: Project setup"),
            text.index("- name: Format"),
        )

    def test_rust_security_uses_cvss4_capable_cargo_deny(self) -> None:
        workflow_path = ROOT / ".github/workflows/rust-security.yml"
        workflow = yaml.load(
            workflow_path.read_text(),
            Loader=yaml.BaseLoader,
        )
        version = workflow["on"]["workflow_call"]["inputs"]["cargo-deny-version"]
        self.assertEqual(version["default"], "0.20.2")
        self.assertIn(
            "cargo-deny@${{ inputs.cargo-deny-version }}",
            workflow_path.read_text(),
        )

    def test_hosted_incus_kache_is_opt_in(self) -> None:
        workflow = yaml.load(
            (ROOT / ".github/workflows/hosted-incus-image.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        call = workflow["on"]["workflow_call"]
        self.assertEqual(call["inputs"]["enable-kache"]["default"], "false")
        self.assertEqual(
            call["secrets"]["KACHE_S3_ACCESS_KEY"]["required"],
            "false",
        )
        self.assertEqual(
            call["secrets"]["KACHE_S3_SECRET_KEY"]["required"],
            "false",
        )

    def test_bootstrap_profiles_create_immutable_callers(self) -> None:
        bootstrap = ROOT / "scripts" / "bootstrap.sh"
        release_types = {
            "rust": "rust",
            "python": "python",
            "node": "node",
            "pnpm": "node",
            "bun": "node",
        }
        for profile, release_type in release_types.items():
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as temp:
                target = pathlib.Path(temp)
                subprocess.run(
                    ["git", "init", "-q", str(target)],
                    check=True,
                )
                subprocess.run(
                    [str(bootstrap), profile, str(target)],
                    check=True,
                    env={
                        "PATH": "/usr/local/bin:/usr/bin:/bin",
                        "WORKFLOWS_SHA": "0123456789abcdef0123456789abcdef01234567",
                    },
                    stdout=subprocess.DEVNULL,
                )
                ci = (target / ".github/workflows/ci.yml").read_text()
                policy = (target / ".github/workflows/policy.yml").read_text()
                self.assertNotIn("__WORKFLOWS_SHA__", ci)
                self.assertIn(
                    "@0123456789abcdef0123456789abcdef01234567",
                    ci,
                )
                self.assertNotIn("__PROFILE__", policy)
                self.assertIn(f"profile: {profile if profile != 'pnpm' and profile != 'bun' else 'node'}", policy)
                self.assertIn("runner-labels-json:", ci)
                release_config = (
                    target / "release-please-config.json"
                ).read_text()
                self.assertIn(f'"release-type": "{release_type}"', release_config)
                self.assertNotIn("__RELEASE_TYPE__", release_config)
                self.assertTrue((target / "AGENTS.md").is_symlink())
                self.assertEqual((target / "AGENTS.md").readlink(), pathlib.Path("CLAUDE.md"))
                self.assertTrue((target / "GEMINI.md").is_symlink())


class McpRegistryWorkflowTests(unittest.TestCase):
    def test_mcp_registry_workflow_is_canonical_and_idempotent(self) -> None:
        path = ROOT / ".github/workflows/mcp-registry-publish.yml"
        workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        inputs = workflow["on"]["workflow_call"]["inputs"]
        self.assertEqual(inputs["registry-domain"]["default"], "dinglebear.ai")
        self.assertNotIn("auth-method", inputs)
        self.assertEqual(inputs["expected-version"]["default"], "")
        self.assertEqual(inputs["version-prefix"]["default"], "v")
        text = path.read_text()
        for required in (
            "ai.dinglebear/",
            "publisher namespace must be ai.dinglebear",
            "publisher dnsDomain must be dinglebear.ai",
            "Authenticate with DNS ownership",
            "mcp-publisher login dns",
            "manifest description exceeds the Registry limit",
            "docker\", \"manifest\", \"inspect",
            "Reconcile existing Registry state",
            "Verify public Registry state",
            "public Registry entry is not active",
            "for attempt in range(1, 21)",
            "mcpName",
            "mcp-name:",
        ):
            self.assertIn(required, text)

    def test_mcp_registry_caller_template_pins_the_library(self) -> None:
        path = ROOT / "templates/callers/mcp-registry.yml"
        workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["on"]), {"release", "workflow_dispatch"})
        publish = workflow["jobs"]["publish"]
        self.assertIn("@WORKFLOW_LIBRARY_SHA", publish["uses"])
        self.assertNotIn("auth-method", publish["with"])
        self.assertEqual(publish["with"]["manifest-path"], "server.json")


class RunnerChoiceTests(unittest.TestCase):
    def workflow(self, name: str) -> dict:
        return yaml.load(
            (ROOT / ".github/workflows" / name).read_text(), Loader=yaml.BaseLoader
        )

    def test_runner_choice_defaults_to_the_private_pool(self) -> None:
        import sys

        sys.path.insert(0, str(ROOT / "scripts"))
        import validate

        with tempfile.TemporaryDirectory() as temp:
            workflows = pathlib.Path(temp)
            for path in (ROOT / ".github/workflows").glob("*.yml"):
                (workflows / path.name).write_text(path.read_text())
            original = validate.WORKFLOWS
            validate.WORKFLOWS = workflows
            try:
                self.assertEqual(validate.validate(), [])
                target = workflows / "toml-format.yml"
                target.write_text(
                    target.read_text().replace("'\"ci-pool-ops\"'", "'\"ubuntu-24.04\"'")
                )
                self.assertIn(
                    "toml-format.yml: runner-labels-json must default to one private pool",
                    validate.validate(),
                )
            finally:
                validate.WORKFLOWS = original

    def test_every_declared_runner_choice_is_used(self) -> None:
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            text = path.read_text()
            if "\n      runner-labels-json:" in text:
                with self.subTest(workflow=path.name):
                    self.assertIn("fromJSON(inputs.runner-labels-json)", text)


class DependabotMergeTests(unittest.TestCase):
    """Runs the merge step with a stand-in for the GitHub command."""

    def merge(self, **env: str) -> tuple[int, list[str]]:
        workflow = yaml.load(
            (ROOT / ".github/workflows/dependabot-automerge.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        script = workflow["jobs"]["dependabot-automerge"]["steps"][-1]["run"]
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            gh = root / "gh"
            gh.write_text(f'#!/bin/bash\necho "$GH_TOKEN $*" >> "{root}/calls"\n')
            gh.chmod(0o755)
            result = subprocess.run(
                ["bash", "-c", script],
                env={
                    "PATH": f"{root}:/usr/bin:/bin",
                    "ALLOWED_UPDATE_TYPES": "version-update:semver-patch",
                    "UPDATE_TYPE": "version-update:semver-patch",
                    "MERGE_METHOD": "squash",
                    "PR_URL": "PR",
                    "GH_TOKEN": "default",
                    "MERGE_TOKEN": "",
                    "APPROVE": "true",
                    "REQUIRE_MERGE_TOKEN": "false",
                    **env,
                },
                capture_output=True,
            )
            calls = root / "calls"
            return result.returncode, calls.read_text().splitlines() if calls.exists() else []

    def test_approval_and_token_choices(self) -> None:
        review, merge = "pr review --approve PR", "pr merge --auto --squash PR"
        self.assertEqual(self.merge(), (0, [f"default {review}", f"default {merge}"]))
        self.assertEqual(self.merge(APPROVE="false"), (0, [f"default {merge}"]))
        self.assertEqual(
            self.merge(MERGE_TOKEN="own"), (0, [f"default {review}", f"own {merge}"])
        )
        self.assertEqual(self.merge(REQUIRE_MERGE_TOKEN="true"), (1, []))
        self.assertEqual(self.merge(UPDATE_TYPE="version-update:semver-major"), (0, []))


class SecretScanTests(unittest.TestCase):
    def test_scan_reads_the_whole_history_with_a_checked_program(self) -> None:
        text = (ROOT / ".github/workflows/secret-scan.yml").read_text()
        for required in (
            "fetch-depth: 0",
            "sha256sum --check --strict",
            "--redact=100",
            "--exit-code 1",
            "commits scanned",
        ):
            self.assertIn(required, text)
        self.assertNotIn("continue-on-error", text)


if __name__ == "__main__":
    unittest.main()
