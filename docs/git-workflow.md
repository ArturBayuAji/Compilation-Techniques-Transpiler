# Git and GitHub Workflow

## Branching

- `main`: branch stabil yang berisi versi yang telah diperiksa.
- `feature/<scope>`: branch untuk pekerjaan baru, misalnya `feature/phase2-ast-transpiler`.
- Hindari mengerjakan eksperimen langsung di `main` setelah Phase 1 ditandai selesai.

## Commit Convention

Gunakan pesan commit singkat dengan pola:

```text
<type>(<scope>): <summary>
```

Contoh:

```text
feat(phase1): add R-like lexical analyzers
 docs(phase1): document setup and usage
feat(phase2): add Python AST parser
fix(phase2): handle nested if indentation
 test(phase2): cover arithmetic transpilation
```

Tipe yang disarankan: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`.

## Phase 1 Baseline Tag

Setelah repository berisi seluruh source code Phase 1, README, `.gitignore`, dan setup berhasil diverifikasi, tandai baseline dengan annotated tag:

```powershell
git tag -a phase1-v1.0.0 -m "Completed Phase 1: R-Like lexical analyzer"
git push origin phase1-v1.0.0
```

Tag tersebut menjadi penanda bahwa Phase 1 telah selesai sebelum perubahan Phase 2 dimulai.

## Typical Phase 2 Workflow

```powershell
git switch -c feature/phase2-ast-transpiler
# implement one small feature
python -m pytest

git status
git add .
git commit -m "feat(phase2): add simple statement transpilation"
```

Setelah satu bagian selesai dan diperiksa, gabungkan branch ke `main` melalui pull request atau merge lokal. Buat commit kecil dan fokus; hindari satu commit besar untuk seluruh Phase 2.

## Useful Inspection Commands

```powershell
git status
git branch --show-current
git log --oneline --decorate --graph -10
git remote -v
git tag --list
```
