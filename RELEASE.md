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

If only one of the two files reached PyPI, use **Re-run failed jobs** within 14 days, not "Re-run all jobs": a new build makes other files, and PyPI refuses them.

A version on PyPI can never be replaced. If something is wrong, make a new version, and "yank" the bad one on PyPI.

## Once, before the first release, in this order

1. **GitHub:** an environment called `release` that only tags starting with `v` can use, and that asks you before it runs. Without it, GitHub makes one that asks nobody.
2. **PyPI:** under [Publishing](https://pypi.org/manage/account/publishing/) add a pending publisher for GitHub: project `jupyterlab-shadcn-theme`, owner `erkin98`, repository `jupyterlab-shadcn-theme`, workflow `release.yml`, environment `release`. It does not reserve the name, and PyPI deletes it after 30 days without a release.

## What protects a release

- The tools that build it have exact versions and checksums: `.github/release/requirements.txt` for Python, `yarn.lock` for JavaScript. One is fixed by its version only: Rspack's program, because Yarn 3 keeps no checksum for programs that fit one system. Packages may not run install scripts.
- `check_lock.py` refuses a `yarn.lock` with a foreign address, a swapped package or a missing checksum.
- The actions in the workflows are tied to exact commits. Dependabot proposes newer ones once a month, when they are at least two weeks old.
- The job that PyPI trusts runs only the uploader. It compares the checksums of the files with those from the job `build` first, and the uploader's image is tied to its content.
- The job `test` stops if the package has a new file, a dependency or more JavaScript than expected.
- PyPI shows from which commit and workflow each file came.

Nothing here helps if somebody takes over your GitHub or PyPI account: use a passkey for both.

## Renewing things

- **Python tools:** the command is at the top of `requirements.txt`.
- **`yarn.lock`:** make it yourself with `jlpm`. Never merge one from somebody else.
- **The uploader:** when Dependabot proposes a new one, `main` stays red until you also change the commit and the digest in the step "The uploader's image has the known content". The digest is on the [page of the image](https://github.com/pypa/gh-action-pypi-publish/pkgs/container/gh-action-pypi-publish).
