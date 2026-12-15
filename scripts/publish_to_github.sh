#!/usr/bin/env bash
set -euo pipefail

REPO="santa-2026-data-engineering-optimization-platform"
OWNER="shahinashiny"
REMOTE="https://github.com/${OWNER}/${REPO}.git"

if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) is required. Install it from https://cli.github.com/ and run: gh auth login"
  exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "Please authenticate first with: gh auth login"
  exit 1
fi

git init -b main
git add .
if ! git diff --cached --quiet; then
  git commit -m "Initial project: Santa 2026 Program Intelligence Platform"
fi

if gh repo view "${OWNER}/${REPO}" >/dev/null 2>&1; then
  echo "Repository exists; configuring remote and pushing."
  git remote remove origin >/dev/null 2>&1 || true
  git remote add origin "$REMOTE"
  git push -u origin main
else
  gh repo create "$REPO" --public --source=. --remote=origin --push --description "Data engineering and optimization analytics platform for the Santa 2026 Elf Calculator program portfolio"
fi

echo "Published: https://github.com/${OWNER}/${REPO}"
