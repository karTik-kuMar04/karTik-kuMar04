# Installation

1. Create a public repository named `karTik-kuMar04` under your GitHub account (or use the existing profile repository).
2. Copy `README.md`, `assets/`, `scripts/` and `.github/` into the repository root. The hidden `.github` directory is required for the scheduled workflow.
3. Commit and push to the default branch.
4. Open Actions → Update profile activity → Run workflow. Approve/enable workflows if GitHub prompts you. The workflow requests contents: write to commit the two generated assets; organization or repository policies may prevent pushes. It runs daily at approximately 02:24 UTC thereafter, subject to GitHub scheduling delays. No personal access token is required for the public REST metrics. The optional contribution calendar depends on the permissions of the automatic token; if unavailable, the cards show public account metrics without a graph.
5. Visit your public profile: https://github.com/karTik-kuMar04

## Editing

- Edit `README.md` to change your introduction, skills and projects.
- Edit the banner SVG files to change typography and colors.
- GitHub's supported `<picture>` markup selects light/dark assets. Actual rendering can depend on theme/browser.
- The project links were taken from prior resume details and should be checked before publishing. The workshop projects are not linked because their URLs were not established.
- No live API numbers are included in this initial package: the first workflow run generates them. GitHub Actions and actual rendering on GitHub must be tested after upload.
