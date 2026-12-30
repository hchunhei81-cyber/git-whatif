#!/usr/bin/env python3
"""
scan_decisions.py — Zero-dependency Git history & architectural fork scanner for git-whatif.

Inspects a local Git repository (read-only) and outputs a compact JSON summary
highlighting:
  - Repository overview (branch, commit count, date span, top authors)
  - Detected tech-stack manifests (package.json, pyproject.toml, go.mod, etc.)
  - High-churn / large-change hotspots
  - Likely dependency-introduction & architectural fork commits

Usage:
    python3 scripts/scan_decisions.py --repo . --max-commits 200
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

MANIFEST_NAMES = {
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "requirements.txt",
    "pyproject.toml",
    "Pipfile",
    "go.mod",
    "Cargo.toml",
    "Gemfile",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "composer.json",
    "docker-compose.yml",
    "docker-compose.yaml",
    "Dockerfile",
    "Makefile",
    "prisma/schema.prisma",
}

DECISION_KEYWORDS = re.compile(
    r"\b(migrate|migration|replace|switch|rewrite|refactor|split|extract|merge|"
    r"monolith|microservice|postgres|postgresql|mysql|sqlite|mongo|mongodb|"
    r"redis|kafka|rabbitmq|graphql|grpc|rest|orm|prisma|sqlalchemy|drizzle|"
    r"docker|kubernetes|k8s|init|initial|architecture|bootstrap|upgrade|drop|"
    r"remove|adopt|introduce|add\s+(?:db|database|cache|queue|auth|orm))\b",
    re.IGNORECASE,
)

REWORK_KEYWORDS = re.compile(
    r"\b(fix|hotfix|revert|rollback|bugfix|workaround|hack|patch|temp|quickfix|retry)\b",
    re.IGNORECASE,
)


def is_late_night(iso_datetime: str) -> bool:
    """Return True if commit author local time is between 23:00 and 05:59."""
    match = re.search(r"T(\d{2}):\d{2}:\d{2}", iso_datetime)
    if not match:
        return False
    hour = int(match.group(1))
    return hour >= 23 or hour <= 5


def run_git(repo: Path, args: list[str]) -> str:
    """Run a read-only git command and return stdout as UTF-8 text."""
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def is_git_repo(repo: Path) -> bool:
    try:
        out = run_git(repo, ["rev-parse", "--is-inside-work-tree"]).strip()
        return out == "true"
    except RuntimeError:
        return False


def detect_manifests(repo: Path) -> list[str]:
    """Find known manifest/config files tracked by Git."""
    try:
        tracked = run_git(repo, ["ls-files"]).splitlines()
    except RuntimeError:
        return []
    found: list[str] = []
    for rel in tracked:
        name = Path(rel).name
        if rel in MANIFEST_NAMES or name in MANIFEST_NAMES:
            found.append(rel)
    return sorted(found)[:30]


def parse_commits(
    repo: Path, max_commits: int
) -> tuple[list[dict[str, Any]], Counter[str], Counter[str], Counter[str]]:
    """Parse git log with numstat to identify fork commits, rework hotspots, and late-night spikes."""
    sep = "\x1e"
    fmt = f"{sep}%h\x1f%aI\x1f%an\x1f%s"
    raw = run_git(
        repo,
        [
            "log",
            f"-n{max_commits}",
            f"--pretty=format:{fmt}",
            "--numstat",
        ],
    )

    commits: list[dict[str, Any]] = []
    file_churn: Counter[str] = Counter()
    file_rework: Counter[str] = Counter()
    authors: Counter[str] = Counter()

    for block in raw.split(sep):
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        header = lines[0].split("\x1f")
        if len(header) < 4:
            continue
        sha, iso_dt, author, subject = header[0], header[1], header[2], header[3]
        date = iso_dt[:10]
        late_night = is_late_night(iso_dt)
        authors[author] += 1

        added = 0
        deleted = 0
        files: list[str] = []
        manifest_touched = False
        is_rework = bool(REWORK_KEYWORDS.search(subject))

        for stat_line in lines[1:]:
            parts = stat_line.split("\t")
            if len(parts) < 3:
                continue
            a_str, d_str, path = parts[0], parts[1], parts[2]
            if a_str.isdigit():
                added += int(a_str)
            if d_str.isdigit():
                deleted += int(d_str)
            files.append(path)
            delta = (int(a_str) if a_str.isdigit() else 0) + (int(d_str) if d_str.isdigit() else 0)
            file_churn[path] += max(delta, 1)
            if is_rework:
                file_rework[path] += 1
            if path in MANIFEST_NAMES or Path(path).name in MANIFEST_NAMES:
                manifest_touched = True

        total_delta = added + deleted
        is_decision = bool(DECISION_KEYWORDS.search(subject))
        commits.append(
            {
                "sha": sha,
                "date": date,
                "iso_datetime": iso_dt,
                "author": author,
                "subject": subject,
                "files_changed": len(files),
                "added": added,
                "deleted": deleted,
                "delta": total_delta,
                "manifest_touched": manifest_touched,
                "keyword_match": is_decision,
                "rework_match": is_rework,
                "late_night_spike": late_night and total_delta >= 120,
                "sample_files": files[:5],
            }
        )

    return commits, file_churn, file_rework, authors


def score_fork_commit(commit: dict[str, Any]) -> int:
    """Heuristic score for how likely a commit is an architectural fork point."""
    score = 0
    if commit["manifest_touched"]:
        score += 4
    if commit["keyword_match"]:
        score += 3
    if commit["rework_match"]:
        score += 2
    if commit["late_night_spike"]:
        score += 3
    if commit["delta"] >= 500:
        score += 3
    elif commit["delta"] >= 150:
        score += 2
    if commit["files_changed"] >= 10:
        score += 2
    return score


def scan_repo(repo: Path, max_commits: int, top_n: int, surprise_me: bool = False) -> dict[str, Any]:
    if not is_git_repo(repo):
        raise RuntimeError(f"Not a Git repository: {repo}")

    branch = run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).strip()
    total_commits_raw = run_git(repo, ["rev-list", "--count", "HEAD"]).strip()
    total_commits = int(total_commits_raw) if total_commits_raw.isdigit() else 0

    manifests = detect_manifests(repo)
    commits, file_churn, file_rework, authors = parse_commits(repo, max_commits)

    date_range = {
        "oldest_scanned": commits[-1]["date"] if commits else None,
        "newest_scanned": commits[0]["date"] if commits else None,
    }

    ranked_forks = sorted(
        (c for c in commits if score_fork_commit(c) >= 3),
        key=lambda c: (score_fork_commit(c), c["delta"]),
        reverse=True,
    )[:top_n]

    fork_points = [
        {
            "sha": c["sha"],
            "date": c["date"],
            "subject": c["subject"],
            "score": score_fork_commit(c),
            "files_changed": c["files_changed"],
            "delta": f"+{c['added']}/-{c['deleted']}",
            "manifest_touched": c["manifest_touched"],
            "late_night_spike": c["late_night_spike"],
            "rework_match": c["rework_match"],
            "sample_files": c["sample_files"],
        }
        for c in ranked_forks
    ]

    hotspots = [
        {"path": path, "churn_score": score}
        for path, score in file_churn.most_common(top_n)
    ]

    rework_hotspots = [
        {"path": path, "rework_commits": count}
        for path, count in file_rework.most_common(top_n)
    ]

    late_night_commits = [
        {
            "sha": c["sha"],
            "date": c["date"],
            "iso_datetime": c["iso_datetime"],
            "subject": c["subject"],
            "delta": f"+{c['added']}/-{c['deleted']}",
            "sample_files": c["sample_files"],
        }
        for c in commits
        if c["late_night_spike"]
    ][:top_n]

    summary: dict[str, Any] = {
        "repo": str(repo.resolve()),
        "branch": branch,
        "total_commits": total_commits,
        "scanned_commits": len(commits),
        "date_range": date_range,
        "top_authors": [{"name": name, "commits": count} for name, count in authors.most_common(5)],
        "manifests": manifests,
        "fork_points": fork_points,
        "hotspots": hotspots,
        "rework_hotspots": rework_hotspots,
        "late_night_spikes": late_night_commits,
    }

    if surprise_me:
        top_pick = fork_points[0] if fork_points else None
        top_rework = rework_hotspots[0] if rework_hotspots else None
        summary["surprise_pick"] = {
            "anchor_commit": top_pick,
            "top_rework_file": top_rework,
            "late_night_count": len(late_night_commits),
            "suggested_prompt": (
                f"What if we had reconsidered `{top_pick['subject']}` ({top_pick['sha']}) "
                f"before it touched {', '.join(top_pick['sample_files'][:2])}?"
                if top_pick
                else "What if we had simplified our initial architecture before adding current dependencies?"
            ),
        }

    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scan a local Git repository for architectural fork points and output compact JSON."
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path to the target Git repository (default: current directory).",
    )
    parser.add_argument(
        "--max-commits",
        type=int,
        default=200,
        help="Maximum number of recent commits to scan (default: 200).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Maximum number of fork points and hotspots to return (default: 10).",
    )
    parser.add_argument(
        "--surprise-me",
        action="store_true",
        help="Archaeology blind-box mode: auto-select the highest-risk historical decision.",
    )
    args = parser.parse_args(argv)

    try:
        summary = scan_repo(
            Path(args.repo),
            max_commits=args.max_commits,
            top_n=args.top,
            surprise_me=args.surprise_me,
        )
    except RuntimeError as exc:
        print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
