import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "exiger_skills.py"


@pytest.fixture
def depot(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def _hook(depot, evenement, session="s1", **champs):
    entree = {"hook_event_name": evenement, "session_id": session, "cwd": str(depot), **champs}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(entree),
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(depot)},
    )


def _bash(depot, commande, session="s1"):
    return _hook(depot, "PreToolUse", session, tool_input={"command": commande})


def _skill(depot, nom, session="s1"):
    return _hook(depot, "PostToolUse", session, tool_input={"skill": nom})


@pytest.mark.parametrize(
    ("commande", "skill"),
    [
        ("git commit -m x", "commit-message"),
        ("git add a && git -C . commit -m x", "commit-message"),
        ('sh -c "git commit -m x"', "commit-message"),
        ("gh pr create --base main", "pr-prepare"),
        ("gh -R a/b pr new", "pr-prepare"),
        ("gh pr merge 7 --merge --delete-branch", "pr-review"),
    ],
)
def test_bloque_sans_le_skill_puis_autorise_apres(depot, commande, skill):
    refus = _bash(depot, commande)
    assert refus.returncode == 2
    assert skill in refus.stderr

    _skill(depot, skill)
    assert _bash(depot, commande).returncode == 0


def test_un_lancement_vaut_pour_une_seule_commande(depot):
    _skill(depot, "commit-message")

    assert _bash(depot, "git commit -m a").returncode == 0
    assert _bash(depot, "git commit -m b").returncode == 2


def test_deux_commits_dans_la_meme_ligne_sont_refuses(depot):
    _skill(depot, "commit-message")

    assert _bash(depot, "git commit -m a && git commit -m b").returncode == 2


def test_le_skill_d_une_autre_session_ne_compte_pas(depot):
    _skill(depot, "pr-review", session="autre")

    assert _bash(depot, "gh pr merge 1 -d").returncode == 2


def test_commande_slash_tapee_par_l_utilisateur(depot):
    _hook(depot, "UserPromptSubmit", prompt="/pr-review 9")

    assert _bash(depot, "gh pr merge 9 -d").returncode == 0


def test_mention_dans_une_phrase_ne_compte_pas(depot):
    _hook(depot, "UserPromptSubmit", prompt="lance /pr-review plus tard")

    assert _bash(depot, "gh pr merge 9 -d").returncode == 2


@pytest.mark.parametrize(
    "commande",
    ["git status", "gh pr view 9", "git commit --dry-run", 'echo "git commit"'],
)
def test_commandes_sans_exigence(depot, commande):
    assert _bash(depot, commande).returncode == 0


@pytest.mark.parametrize(
    ("commande", "skill"),
    [
        ("git merge feat/x", "commit-message"),
        ("git merge --continue", "commit-message"),
        ("git revert HEAD", "commit-message"),
        ("git cherry-pick abc123", "commit-message"),
        ("gh api repos/o/r/merges -f base=main -f head=x", "pr-review"),
        ("gh api -XPOST repos/o/r/pulls --input pr.json", "pr-prepare"),
        ("gh api repos/o/r/pulls -f title=t -f head=x -f base=main", "pr-prepare"),
        ("gh api graphql -f query='mutation{createPullRequest(input:{}){x}}'", "pr-prepare"),
    ],
)
def test_autres_commandes_surveillees(depot, commande, skill):
    refus = _bash(depot, commande)
    assert refus.returncode == 2
    assert skill in refus.stderr

    _skill(depot, skill)
    assert _bash(depot, commande).returncode == 0


@pytest.mark.parametrize(
    "commande",
    [
        "git merge --abort",
        "git merge --ff-only origin/main",
        "git revert --no-commit HEAD",
        "git cherry-pick -n abc123",
        "git merge-base HEAD main",
        "gh api repos/o/r/pulls",
        "gh api repos/o/r/pulls/7/merge",
        "gh api -X GET repos/o/r/pulls -f state=open",
        "gh api repos/o/r/issues -f title=t",
        "gh api graphql -f query='query { viewer { login } }'",
    ],
)
def test_lectures_et_commandes_sans_commit(depot, commande):
    assert _bash(depot, commande).returncode == 0


HOOKS = sorted(HOOK.parent.glob("*.py"))


@pytest.mark.parametrize("fichier", HOOKS, ids=lambda f: f.name)
def test_hook_annote_reporte_l_evaluation_des_annotations(fichier):
    # Sans cet import, ``str | None`` fait planter le hook avant Python 3.10.
    source = fichier.read_text(encoding="utf-8")
    if " | None" in source:
        assert "from __future__ import annotations" in source


@pytest.mark.parametrize("fichier", HOOKS, ids=lambda f: f.name)
def test_hook_demarre_avec_le_python3_du_systeme(fichier, depot):
    # C'est l'interpréteur de settings.json, pas celui de l'environnement virtuel.
    resultat = subprocess.run(
        [shutil.which("python3"), str(fichier)],
        input="{}",
        capture_output=True,
        text=True,
        cwd=depot,
    )
    assert resultat.returncode == 0, resultat.stderr


def test_les_hooks_bloquants_bloquent_aussi_s_ils_plantent():
    reglages = json.loads((HOOK.parents[1] / "settings.json").read_text(encoding="utf-8"))
    for hook in reglages["hooks"]["PreToolUse"][0]["hooks"]:
        assert hook["command"].endswith("|| exit 2")


@pytest.mark.parametrize(
    "commande",
    [
        "gh pr merge 7 --merge",
        "gh pr merge 7 --delete-branch=false",
        'gh pr merge 7 --body "sans -d"',
        "gh api -X PUT repos/o/r/pulls/7/merge",
        "gh api --method=PUT /repos/{owner}/{repo}/pulls/7/merge",
        "gh api graphql -f query='mutation { mergePullRequest(input: {}) { x } }'",
    ],
)
def test_fusion_sans_suppression_de_branche_refusee(depot, commande):
    _skill(depot, "pr-review")

    refus = _bash(depot, commande)

    assert refus.returncode == 2
    assert "--delete-branch" in refus.stderr
    # le refus ne consomme pas le lancement du skill
    assert _bash(depot, "gh pr merge 7 --delete-branch").returncode == 0


@pytest.mark.parametrize("option", ["--delete-branch", "-d", "-md"])
def test_fusion_avec_suppression_de_branche_autorisee(depot, option):
    _skill(depot, "pr-review")

    assert _bash(depot, f"gh pr merge 7 {option}").returncode == 0
