$ErrorActionPreference = "Stop"
$Repo = "santa-2026-data-engineering-optimization-platform"
$Owner = "shahinashiny"
$Remote = "https://github.com/$Owner/$Repo.git"

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    throw "GitHub CLI (gh) is required. Install from https://cli.github.com/ and run: gh auth login"
}
gh auth status | Out-Null

git init -b main
git add .
git diff --cached --quiet
$hasChanges = $LASTEXITCODE -ne 0
if ($hasChanges) {
    git commit -m "Initial project: Santa 2026 Program Intelligence Platform"
}

gh repo view "$Owner/$Repo" 1>$null 2>$null
$repoExists = $LASTEXITCODE -eq 0
if ($repoExists) {
    git remote remove origin 2>$null
    git remote add origin $Remote
    git push -u origin main
} else {
    gh repo create $Repo --public --source=. --remote=origin --push --description "Data engineering and optimization analytics platform for the Santa 2026 Elf Calculator program portfolio"
}
Write-Host "Published: https://github.com/$Owner/$Repo"
