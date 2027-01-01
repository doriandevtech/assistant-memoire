#!/usr/bin/env python3
"""Hook : rend obligatoires les skills du projet avant commit, PR et fusion.

  - `git commit`, `merge`, `revert`, `cherry-pick` exigent le skill commit-message, sauf s'ils ne
    créent pas de commit (`--abort`, `--no-commit`, `merge --ff-only`…) ;
  - `gh pr create` exige le skill pr-prepare ;
  - `gh pr merge` exige le skill pr-review, et `--delete-branch` pour supprimer la branche ;
    une fusion de PR par `gh api` est refusée, car elle laisse la branche en place ;
  - `gh api` exige le même skill quand l'appel crée ou fusionne une PR. Les lectures sont libres.

Un lancement de skill (par Claude, ou tapé `/nom` par l'utilisateur) vaut pour une seule
commande de la même session : il est consommé quand la commande est autorisée, même si elle
échoue ensuite. Les marqueurs sont dans le dossier git, donc jamais committés.

C'est un garde-fou pour les sessions Claude Code, pas une barrière de sécurité : une commande
tapée hors Claude Code ou le site GitHub ne passent pas par ici, et une requête GraphQL lue
depuis un fichier n'est pas analysée.

Vos hooks tournent avec le ``python3`` du système, qui peut être plus ancien que celui du projet :
garder l'import ``annotations`` ci-dessous.
"""

from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from proteger_main import (  # noqa: E402
    PREFIXES,
    PROFONDEUR_MAX,
    commandes_cachees,
    depot_commun,
    git,
    segments,
)

EXIGENCES = {"commit": "commit-message", "create": "pr-prepare", "merge": "pr-review"}

# Marque une fusion de PR qui ne supprimerait pas la branche.
SANS_SUPPRESSION = "sans-suppression"
_SUPPRIME = re.compile(r"^(--delete-branch(=true)?|-[A-Za-z]*d[A-Za-z]*)$")
_FUSION_API = re.compile(r"pulls/[^/\s]+/merge\b|\b(mergePullRequest|enablePullRequestAutoMerge)\b")

# Options avec lesquelles la sous-commande git ne crée aucun commit.
SANS_COMMIT = {
    "commit": {"--dry-run"},
    "merge": {"--abort", "--quit", "--no-commit", "--ff-only", "--squash"},
    "revert": {"--abort", "--quit", "--skip", "--no-commit", "-n"},
    "cherry-pick": {"--abort", "--quit", "--skip", "--no-commit", "-n"},
}

# Options de `gh api` suivies d'une valeur.
CHAMPS_API = {"-f", "-F", "--field", "--raw-field", "--input"}
VALEURS_API = CHAMPS_API | {
    "-X",
    "--method",
    "-H",
    "--header",
    "-q",
    "--jq",
    "-t",
    "--template",
    "--hostname",
    "--cache",
    "-p",
    "--preview",
}


def action_api(args: list[str]) -> str | None:
    """Skill exigé par les arguments d'un `gh api`, ou None (lecture, autre ressource)."""
    methode, chemin, champs, i = None, "", False, 0
    while i < len(args):
        option, egal, valeur = args[i].partition("=")
        if args[i].startswith("-X") and len(args[i]) > 2:
            methode = args[i][2:].lstrip("=")
        elif option in VALEURS_API:
            champs = champs or option in CHAMPS_API
            if not egal:
                i += 1
                valeur = args[i] if i < len(args) else ""
            if option in ("-X", "--method"):
                methode = valeur
        elif not args[i].startswith("-") and not chemin:
            chemin = args[i].split("?")[0].rstrip("/")
        i += 1
    methode = (methode or ("POST" if champs else "GET")).upper()

    if chemin == "graphql":
        requete = " ".join(args)
        if re.search(r"\b(mergePullRequest|enablePullRequestAutoMerge|mergeBranch)\b", requete):
            return EXIGENCES["merge"]
        return EXIGENCES["create"] if re.search(r"\bcreatePullRequest\b", requete) else None
    if methode == "PUT" and re.search(r"(^|/)pulls/[^/]+/merge$", chemin):
        return EXIGENCES["merge"]
    if methode == "POST" and re.search(r"(^|/)repos/[^/]+/[^/]+/merges$", chemin):
        return EXIGENCES["merge"]
    if methode == "POST" and re.search(r"(^|/)repos/[^/]+/[^/]+/pulls$", chemin):
        return EXIGENCES["create"]
    return None


def actions(commande: str, depart: str, projet: str, profondeur: int = 0) -> list[str]:
    """Liste des skills exigés par la ligne de commande, un par action trouvée."""
    trouves, dossier = [], depart
    for mots in segments(commande):
        while mots and (re.match(r"^\w+=", mots[0]) or mots[0] in PREFIXES):
            mots = mots[1:]
        if not mots:
            continue
        if mots[0] == "cd" and len(mots) > 1:
            dossier = os.path.join(dossier, os.path.expanduser(mots[1]))
            continue
        nom = os.path.basename(mots[0])
        if nom == "git":
            ici, i = dossier, 1
            while i < len(mots) and mots[i].startswith("-"):
                if mots[i] == "-C" and i + 1 < len(mots):
                    ici = os.path.join(ici, os.path.expanduser(mots[i + 1]))
                    i += 2
                else:
                    i += 2 if mots[i] == "-c" else 1
            sous, options = "".join(mots[i : i + 1]), set(mots[i + 1 :])
            if sous in SANS_COMMIT and not options & SANS_COMMIT[sous]:
                if depot_commun(ici) == depot_commun(projet):
                    trouves.append(EXIGENCES["commit"])
        elif nom == "gh":
            reste, i = [], 1
            while i < len(mots):
                if mots[i] in ("-R", "--repo"):
                    i += 2
                    continue
                if not mots[i].startswith("-"):
                    reste.append(mots[i])
                i += 1
            if reste[:1] == ["api"]:
                args = mots[mots.index("api") + 1 :]
                skill = action_api(args)
                if skill:
                    trouves.append(skill)
                if skill == EXIGENCES["merge"] and _FUSION_API.search(" ".join(args)):
                    trouves.append(SANS_SUPPRESSION)
            elif reste[:1] == ["pr"] and "--help" not in mots:
                action = {"new": "create"}.get("".join(reste[1:2]), "".join(reste[1:2]))
                if action in ("create", "merge"):
                    trouves.append(EXIGENCES[action])
                if action == "merge" and "--disable-auto" not in mots:
                    if not any(_SUPPRIME.match(mot) for mot in mots):
                        trouves.append(SANS_SUPPRESSION)
        else:
            cache = commandes_cachees(mots, dossier)
            if cache and profondeur < PROFONDEUR_MAX:
                trouves += actions(cache[0], dossier, projet, profondeur + 1)
    return trouves


def marqueur(projet: str, session: str, skill: str) -> str:
    dossier = git(projet, "rev-parse", "--absolute-git-dir")
    session = re.sub(r"[^A-Za-z0-9-]", "_", session)
    return os.path.join(dossier, "claude-skills", f"{session}.{skill}") if dossier else ""


def noter(projet: str, session: str, skill: str) -> None:
    chemin = marqueur(projet, session, skill)
    if skill in EXIGENCES.values() and chemin:
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with open(chemin, "w", encoding="utf-8"):
            pass


def verifier(commande: str, depart: str, projet: str, session: str) -> str | None:
    """Renvoie la raison du blocage, ou None. Consomme les marqueurs si tout est en règle."""
    try:
        exiges = actions(commande, depart, projet)
    except ValueError:  # ligne impossible à analyser
        surveillees = r"\bgit\b.*\b(commit|merge|revert|cherry-pick)\b|\bgh\b.*\b(pr|api)\b"
        if re.search(surveillees, commande):
            return "commande impossible à analyser : la simplifier."
        return None
    if SANS_SUPPRESSION in exiges:  # avant de consommer les marqueurs
        return "fusionner avec `gh pr merge <numéro> --merge --delete-branch`."
    if len(exiges) != len(set(exiges)):
        return "un skill vaut pour une seule action : séparer les commandes."
    chemins = {skill: marqueur(projet, session, skill) for skill in exiges}
    manquants = [skill for skill, chemin in chemins.items() if not os.path.isfile(chemin)]
    if manquants:
        return f"lancer d'abord le skill {', '.join(manquants)} (outil Skill), puis relancer."
    for chemin in chemins.values():
        os.remove(chemin)
    return None


def main() -> int:
    try:
        entree = json.load(sys.stdin)
    except ValueError:
        return 0
    depart = entree.get("cwd") or os.getcwd()
    projet = os.environ.get("CLAUDE_PROJECT_DIR") or depart
    session = entree.get("session_id", "")
    evenement = entree.get("hook_event_name")
    if evenement == "UserPromptSubmit":
        saisie = re.match(r"\s*/([\w-]+)(?!\S)", entree.get("prompt", ""))
        if saisie:
            noter(projet, session, saisie.group(1))
    elif evenement == "PostToolUse":
        noter(projet, session, entree.get("tool_input", {}).get("skill", ""))
    elif evenement == "PreToolUse":
        raison = verifier(entree.get("tool_input", {}).get("command", ""), depart, projet, session)
        if raison:
            print(f"Commande bloquée : {raison}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
