# Publish this project to GitHub

Target repository name: `santa-2026-data-engineering-optimization-platform`  
GitHub owner (authenticated connection): `shahinashiny`  
Suggested visibility: **Public**, because this is intended as a portfolio project.

## Option A — one-command publish (GitHub CLI)

1. Install Git and [GitHub CLI](https://cli.github.com/).
2. Open a terminal in the repository root.
3. Authenticate once: `gh auth login`.
4. Run:

   - macOS/Linux: `bash scripts/publish_to_github.sh`
   - Windows PowerShell: `./scripts/publish_to_github.ps1`

The script initializes git, commits the project, creates the public GitHub repository if it does not already exist, configures `origin`, and pushes `main`.

## Option B — create the empty repository manually

Open [GitHub's new repository page prefilled with the suggested name](https://github.com/new?name=santa-2026-data-engineering-optimization-platform). Choose **Public** and leave the options to add a README, `.gitignore`, or license unchecked because these files are already in this project. Then run from the project root:

```bash
git init -b main
git add .
git commit -m "Initial project: Santa 2026 Program Intelligence Platform"
git remote add origin https://github.com/shahinashiny/santa-2026-data-engineering-optimization-platform.git
git push -u origin main
```

After publishing, the expected repository URL is:

`https://github.com/shahinashiny/santa-2026-data-engineering-optimization-platform`
