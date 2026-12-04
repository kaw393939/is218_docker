# Docker Hub publishing cheat sheet

Use the [publishing how-to](../labs/publishing-howto.md) for the complete setup and explanation. This page collects the commands used to release, verify, and run the QR image. Commands use Bash/Zsh/WSL syntax and assume you are in the project checkout.

**Release status:** `kaw393939/is218_docker:v1.0.0` was published and verified on **December 4, 2026, at 2:20:33 p.m. EST**. All five jobs in the [publishing workflow](https://github.com/kaw393939/is218_docker/actions/runs/47406665517) succeeded, followed by a digest-pinned pull, matching OCI labels, QR generation, host copy, and persistence checks. See the [verification receipt](../assets/releases/v1.0.0-verification.json).

| Verified release value | Result |
| --- | --- |
| Source commit | `81ea1713b3a7aa683d88052a798f4c29ec3eb4f7` |
| Version tag | `kaw393939/is218_docker:v1.0.0` |
| Full-SHA tag | `kaw393939/is218_docker:sha-81ea1713b3a7aa683d88052a798f4c29ec3eb4f7` |
| Registry index digest for both tags | `sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349` |
| Platform and runtime user | `linux/amd64`; `10001:10001` |

## Know which identity you are using

| Identity or value | Meaning | Where to find it |
| --- | --- | --- |
| GitHub repository | Source code and workflow history: `kaw393939/is218_docker` | [GitHub repository](https://github.com/kaw393939/is218_docker) |
| Docker Hub repository | Published image destination: `kaw393939/is218_docker` | [Docker Hub repository](https://hub.docker.com/r/kaw393939/is218_docker) |
| `DOCKERHUB_USERNAME` | Actions variable containing the Docker ID | Repository **Settings → Secrets and variables → Actions → Variables** |
| `DOCKERHUB_REPOSITORY` | Actions variable containing the image repository name, `is218_docker` | The same Variables tab |
| `DOCKERHUB_TOKEN` | Actions secret authorizing publication | The **Secrets** tab; view the name, not the secret value |
| Git commit SHA | Identifies a source-code commit | `git rev-parse HEAD` or the workflow's source commit |
| Docker image digest | Identifies registry image content | Successful publication evidence and `RepoDigests` |

The GitHub and Docker Hub repositories happen to have the same owner/name here; they remain separate services. Git's author name/email identifies commits. It does not authenticate to Docker Hub. A Git SHA, local image ID, registry digest, and version tag are different identifiers.

For your own copy, use your own accounts and repository variables. Enter a dedicated, appropriately scoped Docker Hub token through GitHub's browser secret form. Never paste it into source files, terminal commands, screenshots, or this book. The workflow retrieves the secret only for its login step after the required checks succeed.

## Check your source before releasing

These commands inspect your checkout without publishing:

```bash
git remote -v
git status --short
git branch --show-current
git log -5 --oneline
git rev-parse HEAD
git tag --list 'v*'
```

Confirm `origin` is **your own repository** before pushing a student release. Commit and merge the changes you intend to release, run the local checks from the [CI/CD lab](../labs/cicd-pipeline.md), then update your local main branch:

```bash
git switch main
git pull --ff-only origin main
git status --short
git log -1 --oneline
```

A clean status prints no changed files. The publisher requires release commits to belong to `main`. Creating a tag does not include uncommitted files.

## Trigger publication in your own repository

Choose an **unused** semantic version. The sample below uses `v1.0.1`; replace it consistently with your next release. Do not recreate or force-move an existing release tag, and do not run this against the instructor's repository.

```bash
git tag -a v1.0.1 -m "Release v1.0.1"
git show --no-patch v1.0.1
git push origin main
git push origin v1.0.1
```

Pushing the tag triggers `publish.yml`. It reuses validation, builds the release image once, tests and scans that same image, and uploads it only after the gates pass. It publishes a version tag and a full-commit reference of the form `sha-FULL_COMMIT_SHA`. `FULL_COMMIT_SHA` here describes a placeholder, not a known release identifier.

A manual run from `main` is another supported path. It publishes the commit-based reference; it does not invent a semantic version tag. Use GitHub **Actions → Publish QR image to Docker Hub → Run workflow** and select `main`.

## Follow the workflow

You can use the GitHub Actions browser interface, or the optional [GitHub CLI](https://cli.github.com/). Run these commands inside your own repository checkout:

```bash
gh run list --workflow publish.yml --limit 5
```

Copy the numeric run ID from that listing. Replace `RUN_ID` below before running:

```bash
gh run view RUN_ID
gh run watch RUN_ID --exit-status
gh run view RUN_ID --log-failed
```

`watch --exit-status` waits and returns failure if the workflow fails. A failed security gate means publication should remain blocked. Read the failing job and report rather than bypassing it. For a successful run, inspect the job summary and download the publication-evidence artifact. Record the source SHA, version reference, registry digest, and scan result together.

## Pull and generate a QR code

Pull the verified instructor release and generate a QR image:

```bash
docker pull --platform linux/amd64 kaw393939/is218_docker:v1.0.0
docker volume create is218-release-qr-data
docker run --platform linux/amd64 --rm --mount type=volume,src=is218-release-qr-data,dst=/data kaw393939/is218_docker:v1.0.0 --url https://www.njit.edu --output /data/njit.png
```

The release workflow currently publishes `linux/amd64`. An ARM-based machine needs working amd64 emulation to run it; `--platform` selects a platform but does not install emulation. A native local build is another option for classroom development.

The QR job should print its output path and exit successfully. Its container is removed by `--rm`, while the named volume keeps `njit.png`.

```bash
docker run --rm --mount type=volume,src=is218-release-qr-data,dst=/data,readonly alpine:3.22 ls -l /data
```

To retrieve the image without relying on host directory permissions, create a stopped helper from the QR image with the same mount, copy the PNG, then remove only that helper:

```bash
docker create --platform linux/amd64 --name is218-release-copy --mount type=volume,src=is218-release-qr-data,dst=/data,readonly kaw393939/is218_docker:v1.0.0
docker cp is218-release-copy:/data/njit.png ./njit-release.png
docker rm is218-release-copy
```

`docker create` does not start the QR program. `docker cp` works with the stopped container's mounted filesystem. Open `njit-release.png` and scan it to check the encoded URL. If the helper name already exists, inspect it before deciding whether to remove it.

## Verify source labels and registry identity

```bash
docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.source"}}' kaw393939/is218_docker:v1.0.0
docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' kaw393939/is218_docker:v1.0.0
docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.version"}}' kaw393939/is218_docker:v1.0.0
docker image inspect --format '{{json .RepoDigests}}' kaw393939/is218_docker:v1.0.0
```

Expect the source label to identify the GitHub repository, the revision label to contain the full source commit SHA, and the version label to be `v1.0.0`. Compare them with the successful release run. These labels provide traceability; they are not cryptographic signatures.

Pull exact registry content using the observed **OCI image index digest**. It identifies the registry index and is distinct from a local image ID and a platform-specific manifest digest:

```bash
docker pull --platform linux/amd64 kaw393939/is218_docker@sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349
docker run --platform linux/amd64 --rm --mount type=volume,src=is218-release-qr-data,dst=/data kaw393939/is218_docker@sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349 --url https://www.njit.edu --output /data/njit.png
```

Do not substitute a Git SHA or a local image ID. Tags can move; use the registry digest when you need a content-specific reference.

## Practice tagging and pushing your own image

The automated publisher is the project's tested release path. For a separate registry practice exercise, create your own Docker Hub repository, replace `YOUR_DOCKER_ID`, and use a practice tag:

```bash
docker tag kaw393939/is218_docker:v1.0.0 YOUR_DOCKER_ID/is218_docker:practice-1
docker login
docker push YOUR_DOCKER_ID/is218_docker:practice-1
docker logout
```

Use Docker's interactive login flow. Do not put a token after a command-line password option. Tagging creates a local reference; pushing uploads that reference. Retagging the instructor image does not rebuild it or change its OCI source/revision labels, so do not present that copy as an image built from your own Git commit.

## Cleanup and nearby commands

Keep `is218-release-qr-data` until you no longer need its PNG. To intentionally delete that specific unused volume and its data:

```bash
docker volume inspect is218-release-qr-data
docker volume rm is218-release-qr-data
```

Delete the local `njit-release.png` separately only if you no longer need it. Avoid broad prune commands as a routine reset.

For server practice, see the [Apache foreground/background and lifecycle lab](../labs/httpd-lifecycle.md), [image snapshots with `commit`](../chapters/05-images-registries.md), and the [complete command reference](command-reference.md). Remember: `run` creates a container; `exec` starts an additional process in a running container; `commit` snapshots writable-layer changes while excluding mounted data.

## Official references

See [Docker image pulling](https://docs.docker.com/reference/cli/docker/image/pull/), [Docker login](https://docs.docker.com/reference/cli/docker/login/), [GitHub CLI run watching](https://cli.github.com/manual/gh_run_watch), and [GitHub Actions secret setup](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets).

[Contents](../index.md) · [Publishing how-to](../labs/publishing-howto.md) · [Command reference](command-reference.md)
