# How to publish this project to Docker Hub

This walkthrough records the setup for `kaw393939/is218_docker` and explains how its source becomes a tested, scanned image. Use the [publishing cheat sheet](../appendices/publishing-cheat-sheet.md) for a shorter command reference and [Chapter 13](../chapters/13-ci-delivery.md) for the underlying CI/CD concepts.

## Current setup and release status

The public Docker Hub repository [kaw393939/is218_docker](https://hub.docker.com/r/kaw393939/is218_docker) has been created. The GitHub repository has its publishing variables and access-token secret configured.

The first release, `kaw393939/is218_docker:v1.0.0`, was successfully published and verified on **December 4, 2026, at 2:20:33 p.m. EST**. All five jobs in the [publishing workflow](https://github.com/kaw393939/is218_docker/actions/runs/47406665517) succeeded. A subsequent pull by digest, OCI-label comparison, QR generation, host copy, and persistence check also succeeded.

The release source is commit [`81ea1713b3a7aa683d88052a798f4c29ec3eb4f7`](https://github.com/kaw393939/is218_docker/commit/81ea1713b3a7aa683d88052a798f4c29ec3eb4f7). It adds source, revision, and version labels to the published image and verifies those labels during publication.

## 1. Prepare the destination

In Docker Hub, open **My Hub → Repositories → Create repository**. Choose namespace `kaw393939`, repository name `is218_docker`, and **Public** visibility. This step has been completed for this project.

Students reproducing the process should choose their own namespace and substitute it throughout. The namespace is a Docker Hub identity; it does not have to match the student's GitHub username. Public visibility means other people can pull the image, so review the Dockerfile's copied files before publishing.

## 2. Create and protect the automation token

In Docker Home, use **Account settings → Personal access tokens → Generate new token**. The project uses a dedicated token with **Repo Read & Write** permission and a 90-day lifetime. Its approved expiry is **March 4, 2027, at the end of the day in America/New_York (EST)**.

This token does not have deletion permission or Cloud Sandboxes access. A personal token's repository permission applies across repositories the account can access; it is not restricted to this one image repository. Use the minimum sufficient permission and keep the token private.

The token was entered into GitHub's secret storage. Its plaintext value is not stored in the repository and must not be included in screenshots, terminal recordings, lab submissions, or documentation. Do not use the Docker Hub account password as the workflow credential.

Before expiry, create a replacement token, update the GitHub secret, verify a subsequent publication, and revoke the old token. If a token is exposed, revoke it immediately and replace it; removing the visible copy does not make the old credential safe again.

## 3. Configure the GitHub repository

Open **GitHub → kaw393939/is218_docker → Settings → Secrets and variables → Actions**. The completed configuration is:

| Tab | Name | Configured value |
| --- | --- | --- |
| Variables | `DOCKERHUB_USERNAME` | `kaw393939` |
| Variables | `DOCKERHUB_REPOSITORY` | `is218_docker` |
| Secrets | `DOCKERHUB_TOKEN` | Dedicated Docker Hub access token; value is private |

Use **New repository variable** for the first two settings and **New repository secret** for the token. The repository-name variable contains only `is218_docker`, without a username, URL, or tag. The workflow defaults to that name if the optional variable is absent.

Ordinary variables are configuration, not secret storage. Check setting names when debugging; never print the token to prove it exists. Pull-request validation does not receive this Docker Hub publishing secret.

## 4. Connect the source commit to a release tag

The verified release trace is:

```text
Source commit 81ea1713b3a7aa683d88052a798f4c29ec3eb4f7
  → Git tag v1.0.0
  → Reusable validation and three custom-image security gates
  → Build one Linux AMD64 release image
  → Verify labels, non-root execution, PNG output, and security
  → Log in to Docker Hub
  → Push that same image under its SHA and version tags
  → Record the registry digest and verify a pull
```

On GitHub, use **Releases → Draft a new release**, choose or create tag `v1.0.0`, and select the intended source commit as its target. Verify the full commit before publishing the release. Creating a new release tag triggers `publish.yml`; merely editing release notes on an existing tag does not create a new tag push.

The equivalent Git commands below show the explicit commit-to-tag relationship. They are instructions for an authorized release maintainer, not commands to repeat after this version already exists:

```bash
git fetch origin main --tags
git show --no-patch --oneline 81ea1713b3a7aa683d88052a798f4c29ec3eb4f7
git merge-base --is-ancestor 81ea1713b3a7aa683d88052a798f4c29ec3eb4f7 origin/main
git tag -a v1.0.0 81ea1713b3a7aa683d88052a798f4c29ec3eb4f7 -m "Release IS218 Docker v1.0.0"
git push origin refs/tags/v1.0.0
```

Use a new version for a later release. Do not move `v1.0.0` to another commit. The workflow requires numeric `vN.N.N` tags whose source commit already belongs to `main`.

The alternative is **Actions → Publish QR image to Docker Hub → Run workflow** on `main`. That manual path has no custom inputs and publishes only the full SHA tag, without a version tag.

## 5. Follow the checks before the upload

Open the publishing run in **Actions**. Its `checks` job reuses `validate.yml`, which runs Python lint, application tests, book checks, a strict documentation build, and real Docker smoke tests. Its security matrix builds and scans three custom images: the QR application, customized Apache image, and counter application. The upstream Redis image is not part of that three-image scan matrix.

The security policy blocks detected HIGH and CRITICAL vulnerabilities and secrets, including vulnerabilities without an available fix. A scanner download failure is not a clean scan. Repair a real issue or an infrastructure failure instead of weakening the gate.

After all reusable checks succeed, the publisher builds one Linux AMD64 QR release image. It records its local image ID, applies and verifies OCI provenance labels, checks UID 10001 and valid PNG output, generates an SBOM, and scans that exact artifact.

Only then does the runner receive `DOCKERHUB_TOKEN` for a login through standard input. It pushes the scanned image without rebuilding, checks that the local image ID has not changed, and records the registry digest. Both published references below resolve to the same verified registry index digest:

```text
kaw393939/is218_docker:v1.0.0
kaw393939/is218_docker:sha-81ea1713b3a7aa683d88052a798f4c29ec3eb4f7
```

The run retains publication evidence, a software inventory, and redacted scan results. An artifact can exist after a failed run, so inspect the actual push and final job result before claiming success.

## 6. Verify the published identity

Use these commands to inspect the verified release:

```bash
docker pull --platform linux/amd64 kaw393939/is218_docker:v1.0.0
docker image inspect kaw393939/is218_docker:v1.0.0 --format '{{json .RepoDigests}}'
docker image inspect kaw393939/is218_docker:v1.0.0 --format '{{json .Config.Labels}}'
```

The verified source and version labels are:

| Label | Expected value |
| --- | --- |
| `org.opencontainers.image.source` | `https://github.com/kaw393939/is218_docker` |
| `org.opencontainers.image.revision` | `81ea1713b3a7aa683d88052a798f4c29ec3eb4f7` |
| `org.opencontainers.image.version` | `v1.0.0` |

Compare the pulled registry digest with the workflow's recorded digest. A Git commit identifies source; an OCI revision label describes the image's source claim; the registry digest identifies the published artifact. Labels are useful traceability metadata, not a cryptographic signature of trust.

This release's verified digest is an **OCI image index digest**. It identifies the registry index, which refers to the platform image; it is distinct from a local image ID and a platform-specific manifest digest. Pull its exact content with:

```bash
docker pull --platform linux/amd64 kaw393939/is218_docker@sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349
```

The explicit platform is important because this release is Linux AMD64. An ARM64 machine needs suitable emulation to execute it. Do not treat a local image ID as a registry digest, and do not assume that a successful AMD64 build proves ARM64 compatibility.

## 7. Generate, retain, and inspect a QR image

Keep the output on a named volume and retain the stopped producer long enough to copy its file. These commands select the verified artifact by digest:

```bash
docker volume create is218-published-qr
docker run --name is218-published-run --platform linux/amd64 --mount type=volume,src=is218-published-qr,dst=/data kaw393939/is218_docker@sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349 --url https://www.njit.edu --output /data/release-check.png
docker inspect is218-published-run --format '{{.State.ExitCode}}'
docker cp is218-published-run:/data/release-check.png ./release-check.png
docker rm is218-published-run
```

Expected: exit status 0 and a host file named `release-check.png`. Open it or scan it with a QR reader. The generator encodes the URL; it does not contact the website.

Use a new container to validate the retained PNG after the producing container has been removed:

```bash
docker run --rm --platform linux/amd64 --mount type=volume,src=is218-published-qr,dst=/data,readonly --entrypoint python kaw393939/is218_docker@sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349 -c 'from pathlib import Path; from PIL import Image; path = Path("/data/release-check.png"); assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"); Image.open(path).verify(); print("Retained PNG verified")'
```

This checks PNG structure and demonstrates persistence across container replacement. It does not independently decode the QR payload. The copied host file and named-volume file have separate lifetimes. Remove the volume only after saving anything you need:

```bash
docker volume rm is218-published-qr
```

## Verification receipt

**Status: published and verified.** These results were observed from the actual release and its subsequent digest-pinned pull and execution. The [machine-readable verification receipt](../assets/releases/v1.0.0-verification.json) records the same release identity.

| Evidence | Recorded result |
| --- | --- |
| GitHub source commit | `81ea1713b3a7aa683d88052a798f4c29ec3eb4f7` |
| Git and Docker image version | `v1.0.0` |
| Docker Hub destination | `kaw393939/is218_docker` |
| Publishing workflow run | [Run 47406665517](https://github.com/kaw393939/is218_docker/actions/runs/47406665517); all five jobs succeeded |
| Reusable quality and security results | Passed validation and the QR, Apache, and counter custom-image gates |
| Release-image test and scan results | Passed runtime, PNG, provenance-label, vulnerability, and secret checks |
| Successful Docker Hub push | Version and full-SHA tags both published and resolving to the same index digest |
| Registry index digest | `sha256:26d60348ec2ffb2fed889888cc87ee16b9ee9441698ab5d07fa472e2ea555349` |
| Pull by digest and platform check | Passed; `linux/amd64` |
| Runtime user | `10001:10001` |
| OCI label comparison | Source, full revision, and version matched the values above |
| QR generation, persistence, and PNG validation | Passed: digest-pinned generation, host copy, writer removal, and replacement-container read-only PNG signature and Pillow verification |
| Verification date and time | `2026-12-04T14:20:33-05:00` |

[Contents](../index.md) · [Publishing cheat sheet](../appendices/publishing-cheat-sheet.md) · [CI/CD chapter](../chapters/13-ci-delivery.md)
