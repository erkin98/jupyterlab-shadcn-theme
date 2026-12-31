# Making a release

GitHub builds and publishes. Nobody needs a password or token for PyPI, and none is stored.

## Each time

1. Set the new version in `package.json`.
2. Add an entry to `CHANGELOG.md`, with the version as its title: `## 0.2.0`. It becomes the text of the GitHub release.
3. Commit, push, and wait until the workflows **Build** and **Release** are green on `main`.
4. Tag that commit and push the tag:

   ```bash
   git tag v0.2.0
   git push origin v0.2.0
   ```

5. Open the run under **Actions**, look at the list of files in the job `build`, and approve the job `publish`.

A version on PyPI can never be replaced. If something is wrong, make a new version, and "yank" the bad one on PyPI.

## Once, before the first release

- **PyPI:** under [Publishing](https://pypi.org/manage/account/publishing/) add a pending publisher for GitHub: project `jupyterlab-shadcn-theme`, owner `erkin98`, repository `jupyterlab-shadcn-theme`, workflow `release.yml`, environment `release`.
- **GitHub:** an environment called `release` that only tags starting with `v` can use, and that asks you before it runs.

## What protects a release

- The tools that build it have exact versions and checksums: `.github/release/requirements.txt` for Python, `yarn.lock` for JavaScript. Packages may not run install scripts.
- The actions in the workflows are tied to exact commits. Dependabot proposes newer ones once a month, when they are at least two weeks old.
- The job that PyPI trusts installs nothing. It only uploads the files that the job `build` made, and compares their checksums first.
- PyPI shows from which commit and workflow each file came.

Renew the Python tools now and then. The command is at the top of `requirements.txt`.
