import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "proteger_main.py"


def _git(dossier, *args):
    identite = ["-c", "user.name=test", "-c", "user.email=test@example.invalid"]
    subprocess.run(["git", "-C", str(dossier), *identite, *args], check=True, capture_output=True)


@pytest.fixture
def depot(tmp_path):
    """Dépôt sur main, avec un commit et une branche ``travail``."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "symbolic-ref", "HEAD", "refs/heads/main")
    _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "initial")
    _git(tmp_path, "branch", "travail")
    return tmp_path


def _bash(depot, commande):
    entree = {"cwd": str(depot), "tool_input": {"command": commande}}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(entree),
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(depot)},
    )


@pytest.mark.parametrize(
    "commande",
    [
        "git commit -m x",
        "git add a && git commit -m x",
        'sh -c "git commit -m x"',
        'eval "git commit -m x"',
        "git push",
        "git push origin main",
        "git push origin travail:main",
        "git push origin :main",
        "git push --all",
        "git push --mirror",
        "git push -f origin travail",
        "git push --force-with-lease origin travail",
        "git push origin +travail",
    ],
)
def test_commandes_bloquees_sur_main(depot, commande):
    resultat = _bash(depot, commande)

    assert resultat.returncode == 2
    assert "Protection de main" in resultat.stderr


@pytest.mark.parametrize(
    "commande",
    [
        "git status",
        "git commit --dry-run",
        'echo "git push origin main"',
        "git checkout -b feat/x && git commit -m x",
        "git switch travail && git commit -m x",
        "git push origin travail",
    ],
)
def test_commandes_autorisees(depot, commande):
    assert _bash(depot, commande).returncode == 0


def test_commit_autorise_sur_une_autre_branche(depot):
    _git(depot, "checkout", "-q", "travail")

    assert _bash(depot, "git commit -m x").returncode == 0


def test_script_shell_qui_commite_sur_main_bloque(depot):
    (depot / "livrer.sh").write_text("#!/bin/sh\ngit commit -m x\n", encoding="utf-8")

    resultat = _bash(depot, "bash livrer.sh")

    assert resultat.returncode == 2
    assert "livrer.sh" in resultat.stderr
