from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install_to_project.py"
REPO_URL = "https://github.com/example/codex-model-team.git"
PACKAGED_AGENTS = ROOT / "plugins/codex-model-team/skills/model-team/references/agents"
LEGACY_AGENTS = ROOT / "scripts/legacy-agents"
AGENT_DEFAULTS = {
    "complex-implementer": ("gpt-6.2-sol", "high"),
    "advisor": ("gpt-6.2-astra", "medium"),
    "explorer": ("gpt-6-luna", "low"),
    "reviewer": ("gpt-6.2-sol", "medium"),
    "ui-reviewer": ("gpt-6.1-terra", "low"),
    "docs-researcher": ("gpt-6-luna", "medium"),
}


class InstallerTests(unittest.TestCase):
    def assert_model_team_defaults(self, project: Path) -> None:
        config = tomllib.loads((project / ".codex/config.toml").read_text())
        self.assertEqual(config["model"], "gpt-6.2-sol")
        self.assertEqual(config["model_reasoning_effort"], "medium")
        for role, (model, effort) in AGENT_DEFAULTS.items():
            with self.subTest(role=role):
                filename = f"{role}.toml"
                agent = (project / ".codex/agents" / filename).read_text()
                settings = tomllib.loads(agent)
                self.assertEqual(settings["name"], role)
                self.assertEqual(settings["model"], model)
                self.assertEqual(settings["model_reasoning_effort"], effort)
                self.assertEqual(agent, (PACKAGED_AGENTS / filename).read_text())

    def run_shell_installer(self, project: Path, source: Path = ROOT) -> str:
        result = subprocess.run(
            [str(ROOT / "install.sh"), "--target", str(project)],
            env={**os.environ, "CODEX_MODEL_TEAM_SOURCE_DIR": str(source)},
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result.stdout

    def test_installs_project_local_agents_marketplace_and_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "sample-project"
            project.mkdir()
            result = subprocess.run(
                [sys.executable, str(INSTALLER), str(project), "--repo-url", REPO_URL],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

            config = tomllib.loads((project / ".codex/config.toml").read_text())
            self.assert_model_team_defaults(project)
            self.assertEqual(config["agents"]["max_concurrent_threads_per_session"], 4)
            self.assertTrue(config["plugins"]["codex-model-team@codex-model-team"]["enabled"])
            self.assertTrue(os.access(project / ".codex/model-team", os.X_OK))

            marketplace = json.loads(
                (project / ".agents/plugins/marketplace.json").read_text()
            )
            plugin = marketplace["plugins"][0]
            self.assertEqual(plugin["name"], "codex-model-team")
            self.assertEqual(plugin["source"]["source"], "git-subdir")
            self.assertEqual(plugin["source"]["url"], REPO_URL)

    def test_preserves_existing_model_and_merges_marketplace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "sample-project"
            (project / ".codex").mkdir(parents=True)
            (project / ".agents/plugins").mkdir(parents=True)
            (project / ".codex/config.toml").write_text(
                'model = "gpt-6.1-sol"\nmodel_reasoning_effort = "low"\n\n[agents]\n'
                "max_concurrent_threads_per_session = 2\n"
            )
            (project / ".agents/plugins/marketplace.json").write_text(
                json.dumps(
                    {
                        "name": "team-marketplace",
                        "plugins": [
                            {
                                "name": "existing-plugin",
                                "source": {"source": "local", "path": "./plugins/existing"},
                                "policy": {
                                    "installation": "AVAILABLE",
                                    "authentication": "ON_INSTALL",
                                },
                                "category": "Productivity",
                            }
                        ],
                    }
                )
            )

            result = subprocess.run(
                [sys.executable, str(INSTALLER), str(project), "--repo-url", REPO_URL],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            config = tomllib.loads((project / ".codex/config.toml").read_text())
            self.assertEqual(config["model"], "gpt-6.1-sol")
            self.assertEqual(config["model_reasoning_effort"], "low")
            self.assertEqual(config["agents"]["max_concurrent_threads_per_session"], 2)
            self.assertTrue(
                config["plugins"]["codex-model-team@team-marketplace"]["enabled"]
            )
            marketplace = json.loads(
                (project / ".agents/plugins/marketplace.json").read_text()
            )
            self.assertEqual(marketplace["name"], "team-marketplace")
            names = [entry["name"] for entry in marketplace["plugins"]]
            self.assertIn("existing-plugin", names)
            self.assertIn("codex-model-team", names)

    def test_second_run_does_not_duplicate_marketplace_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "sample-project"
            project.mkdir()
            command = [sys.executable, str(INSTALLER), str(project), "--repo-url", REPO_URL]
            first = subprocess.run(command, check=False, capture_output=True, text=True)
            second = subprocess.run(command, check=False, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
            self.assertEqual(second.returncode, 0, second.stderr + second.stdout)
            marketplace = json.loads(
                (project / ".agents/plugins/marketplace.json").read_text()
            )
            self.assertEqual(
                sum(entry["name"] == "codex-model-team" for entry in marketplace["plugins"]),
                1,
            )
            tomllib.loads((project / ".codex/config.toml").read_text())

    def test_shell_installer_uses_defaults_and_configured_agents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.run_shell_installer(project)
            self.assert_model_team_defaults(project)
            instructions = (project / "AGENTS.md").read_text()
            self.assertIn("`complex-implementer`", instructions)
            self.assertIn("Select the named project agents so Codex loads their configured models", instructions)

    def test_model_command_changes_all_roles_without_python(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.run_shell_installer(project)
            command_tools = project / "command-tools"
            command_tools.mkdir()
            for utility in ("awk", "bash", "cmp", "cp", "dirname", "mktemp", "mv", "rm", "tail"):
                (command_tools / utility).symlink_to(shutil.which(utility))
            env = {**os.environ, "PATH": str(command_tools)}
            config_dir = project / ".codex"
            roles = {"main": "config.toml"}
            roles.update({role: f"agents/{role}.toml" for role in AGENT_DEFAULTS})
            for role, config_file in roles.items():
                with self.subTest(role=role):
                    path = config_dir / config_file
                    expected = tomllib.loads(path.read_text())
                    expected["model"] = "gpt-6.1-sol"
                    command = ["./.codex/model-team", "set-model", role, expected["model"]]
                    if role != "main":
                        expected["model_reasoning_effort"] = "high"
                        command += ["--reasoning", "high"]
                    result = subprocess.run(
                        command, cwd=project, env=env, capture_output=True, text=True
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(tomllib.loads(path.read_text()), expected)

    def test_model_command_preserves_comments_and_non_root_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.run_shell_installer(project)
            path = project / ".codex/config.toml"
            original = (
                'notes = """\nmodel = "example-model"\n"""\n'
                '"model" = """\ngpt-6.2-sol""" # main session\n'
                '[profiles.legacy]\nmodel = "gpt-6-luna"\n'
            )
            path.write_bytes(original.replace("\n", "\r\n").encode())
            result = subprocess.run(
                ["./.codex/model-team", "set-model", "main", "gpt-6.2-astra", "--reasoning", "high"],
                cwd=project,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = 'model_reasoning_effort = "high"\n' + original.replace(
                '"""\ngpt-6.2-sol"""', '"gpt-6.2-astra"'
            )
            self.assertEqual(path.read_bytes(), expected.replace("\n", "\r\n").encode())

            result = subprocess.run(
                ["./.codex/model-team", "set-model", "main", "gpt-6-luna", "--reasoning", "bad"],
                cwd=project,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(path.read_bytes(), expected.replace("\n", "\r\n").encode())

    @unittest.skipUnless(shutil.which("jq"), "shell installer needs jq to merge the marketplace")
    def test_shell_upgrades_legacy_and_previously_installed_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            agent_dir = project / ".codex/agents"
            shutil.copytree(LEGACY_AGENTS, agent_dir)

            output = self.run_shell_installer(project)
            self.assert_model_team_defaults(project)
            self.assertIn("Agent defaults updated: 5", output)

            source = Path(tmp) / "new-source"
            new_agents = source / ".codex/agents"
            shutil.copytree(ROOT / ".codex/agents", new_agents)
            plugin = Path("plugins/codex-model-team/plugin.json")
            (source / plugin).parent.mkdir(parents=True)
            shutil.copy2(ROOT / plugin, source / plugin)
            new_reviewer = new_agents / "reviewer.toml"
            new_reviewer.write_text(new_reviewer.read_text().replace("gpt-6.2-sol", "gpt-6.1-sol"))

            output = self.run_shell_installer(project, source)
            self.assertEqual((agent_dir / "reviewer.toml").read_bytes(), new_reviewer.read_bytes())
            self.assertIn("Agent defaults updated: 1", output)
            self.assertIn("Agent defaults updated: 0", self.run_shell_installer(project, source))

    @unittest.skipUnless(shutil.which("jq"), "shell installer needs jq to merge the marketplace")
    def test_shell_reinstall_preserves_customizations_and_adds_missing_role(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.run_shell_installer(project)
            agent_dir = project / ".codex/agents"
            complex_agent = agent_dir / "complex-implementer.toml"
            complex_agent.unlink()
            (project / ".codex/model-team").unlink()

            custom_agent = (agent_dir / "reviewer.toml").read_text().replace(
                'model = "gpt-6.2-sol"\nmodel_reasoning_effort = "medium"',
                'model = "gpt-6.1-sol"\nmodel_reasoning_effort = "high"',
            )
            (agent_dir / "reviewer.toml").write_text(custom_agent)
            config_path = project / ".codex/config.toml"
            config_path.write_text(config_path.read_text().replace(
                'model = "gpt-6.2-sol"\nmodel_reasoning_effort = "medium"',
                'model = "gpt-6.2-astra"\nmodel_reasoning_effort = "high"',
            ))

            self.run_shell_installer(project)

            self.assertTrue(os.access(project / ".codex/model-team", os.X_OK))
            self.assertEqual((agent_dir / "reviewer.toml").read_text(), custom_agent)
            reviewer = tomllib.loads(custom_agent)
            self.assertEqual(reviewer["model"], "gpt-6.1-sol")
            self.assertEqual(reviewer["model_reasoning_effort"], "high")
            self.assertEqual(
                complex_agent.read_text(),
                (PACKAGED_AGENTS / complex_agent.name).read_text(),
            )
            config = tomllib.loads(config_path.read_text())
            self.assertEqual(config["model"], "gpt-6.2-astra")
            self.assertEqual(config["model_reasoning_effort"], "high")


if __name__ == "__main__":
    unittest.main()
