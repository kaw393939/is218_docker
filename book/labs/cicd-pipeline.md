# Lab: a quality-gated image pipeline

## Goal and prerequisites

Run CI, inspect security evidence, configure Docker Hub credentials, and publish a scanned QR image through GitHub Actions. Read [Chapter 13](../chapters/13-ci-delivery.md) first. Use your own GitHub repository or course fork, a working Docker installation, and permission to configure repository variables and secrets. Stages 1–3 need no Docker Hub publishing token.

The publishing stages upload to your own public Docker Hub repository. Review the source and Dockerfile before distributing them. Keep a lab journal with predictions, commit IDs, workflow URLs, gate outcomes, image tags, and digests. Never include tokens or passwords.

## 1. Map the workflows

Read `.github/workflows/validate.yml` and `.github/workflows/publish.yml`. Identify the ordinary-check triggers, publishing triggers, reusable `workflow_call` entry point, and the publisher's `checks` dependency. Find the lint, unit-test, documentation, smoke-test, and security commands. Locate the first step that receives the Docker Hub credential.

**Checkpoint:** Explain why a branch push runs validation without publishing an image, why publication waits for the complete check workflow, and why a successful build is insufficient proof that an image works or meets security policy.

## 2. Reproduce quality gates

Activate the virtual environment from Chapter 11 and run from the repository root:

```bash
python -m pip install -r requirements.txt -r requirements-docs.txt
ruff check --select E9,F main.py tests scripts examples/compose-counter
python -m unittest discover -s tests -v
python scripts/check_book.py
mkdocs build --strict
python scripts/export_book.py
bash scripts/smoke_test.sh
```

The smoke test needs a running Engine and uses temporary resources. Download failures may involve a school proxy or registry outage; distinguish them from an application assertion failure.

**Checkpoint:** Record a unit-test result, strict documentation result, and Docker smoke-test result. Explain the different boundary each covers. The selected lint rules catch specific Python errors; they do not constitute a full design or security review.

## 3. Observe failure and recovery

Create a temporary branch in your own repository:

```bash
git switch -c lab/cicd-gate
```

Make one reversible change, such as adding an unused import to `main.py` or linking a chapter to a nonexistent local page. Predict the failing gate, then run it locally. If your instructor requests a remote demonstration, commit and push the temporary branch and inspect its validation run in **Actions**. Repair only your deliberate change and compare the failed and successful evidence.

Do not disable a check, remove an assertion, add `continue-on-error`, or reduce a threshold to obtain a passing result. Keep unrelated work intact when restoring the file.

Read the QR, Apache, and counter security jobs. For any finding, identify the image, finding ID, package or secret type, severity, installed/fixed version where applicable, and failing policy. The repository blocks detected HIGH/CRITICAL vulnerabilities and secrets, including unfixed vulnerabilities. Reports contain redacted JSON, readable results, and an SBOM; a database-download failure is not a passing scan.

With Trivy installed from official instructions, reproduce the QR gate:

```bash
docker build --pull -t is218-qr:scan .
trivy image --scanners vuln,secret --severity HIGH,CRITICAL --ignore-unfixed=false --exit-code 1 is218-qr:scan
```

Update and test a suitable dependency or base image when a real issue is found, or hold the release. Do not introduce actual secrets or vulnerable dependencies merely to demonstrate failure.

**Checkpoint:** Submit the prediction, failing command, error, repair, and passing result. Explain the difference between a vulnerability finding and scanner infrastructure failure.

## 4. Create the Docker Hub destination and token

Sign in to [Docker Hub](https://hub.docker.com/). Select **My Hub → Repositories → Create repository**, choose your namespace, and create a **Public** repository named `is218_docker`. Record the full destination `your-dockerhub-user/is218_docker` with your actual Docker ID.

Use **Account settings → Personal access tokens → Generate new token** to create a dedicated course token with an expiry and **Repo Read & Write** permission. It needs neither deletion permission nor Cloud Sandboxes access. A personal token is not scoped only to this repository, so use the minimum sufficient permission and revoke it when no longer needed. Save it in a password manager while displayed. Follow Docker's [current PAT instructions](https://docs.docker.com/security/access-tokens/personal-access-tokens/) if the interface changes.

**Checkpoint:** Record the destination and token purpose/expiry, never the value. Review copied image files before uploading publicly.

## 5. Configure GitHub settings

Open **your GitHub repository → Settings → Secrets and variables → Actions** and create:

| Tab and control | Name | Value |
| --- | --- | --- |
| Variables → New repository variable | `DOCKERHUB_USERNAME` | Your Docker Hub username |
| Variables → New repository variable | `DOCKERHUB_REPOSITORY` | `is218_docker` |
| Secrets → New repository secret | `DOCKERHUB_TOKEN` | The dedicated access token |

The repository-name variable is optional because its default is `is218_docker`. Enter only the repository name, not a namespace, URL, or tag. Keep the token in **Secrets**, never **Variables**.

**Checkpoint:** Verify names and destination without printing the secret. If a credential is exposed, revoke and replace it. Your local `docker login` does not configure the workflow's runner session.

## 6. Publish a manual rehearsal

Ensure the repaired, reviewed source is on your trusted `main` branch and the workflow exists on the default branch. Select **Actions → Publish QR image to Docker Hub → Run workflow**, choose `main`, and run it. There are no custom version inputs. Manual publication from another branch is rejected.

Watch the complete reusable `checks` jobs before the `publish` job. Then locate its release-image build, non-root PNG check, security gate, registry login, and push. Verify that scanning happens before login and that no replacement image is rebuilt between the scan and upload.

The manual run publishes `sha-` plus the full source commit SHA. It creates neither `latest` nor a version tag. Compare the Docker Hub tag with the workflow summary and record the pushed registry digest and Linux AMD64 platform.

**Checkpoint:** Connect source commit, successful gates, workflow URL, full image tag, and registry digest. A failed credential check or an artifact upload alone does not prove that Docker Hub received the image.

## 7. Publish a versioned release

On a reviewed commit in your own repository:

```bash
git switch main
git pull --ff-only
git status --short
git tag -a v1.0.0 -m "Release QR image v1.0.0"
git push origin v1.0.0
```

Verify that `origin` is yours, your working tree is clean, and the version is unused. Release names must match numeric `vN.N.N` and point to a commit already on `main`. The publisher produces `v1.0.0` plus the full SHA tag, both for the same image. Do not move an existing release tag to conceal a superseded result.

**Checkpoint:** Confirm both tags and the digest in Docker Hub. Identify the readable version and the recorded identifier that pins actual artifact content.

## 8. Pull the artifact by digest

Replace every placeholder with the actual destination and registry digest:

```bash
docker volume create is218-cicd-output
docker pull your-dockerhub-user/is218_docker@sha256:ACTUAL_DIGEST
docker run --rm --platform linux/amd64 --mount type=volume,src=is218-cicd-output,dst=/data your-dockerhub-user/is218_docker@sha256:ACTUAL_DIGEST --url https://www.njit.edu --output /data/released.png
docker run --rm --mount type=volume,src=is218-cicd-output,dst=/data,readonly alpine:3.22 ls -ln /data
```

This release is Linux AMD64. An ARM64 host needs suitable emulation or an independently tested multi-platform extension. A successful upload alone does not establish platform compatibility.

**Checkpoint:** Show `released.png` surviving its producing container. Explain how a previous tested digest could replace the current image, and why that rollback cannot recover deleted volume files.

## 9. Cleanup and submission

After saving needed output and evidence, remove this disposable volume and sign out locally:

```bash
docker volume rm is218-cicd-output
docker logout
```

Remove your temporary branch and practice image tags when no longer needed. Local image deletion does not delete Docker Hub packages. Keep a useful release or deliberately remove your own practice package through Docker Hub. Revoke the dedicated token and remove its GitHub secret when publication is no longer needed.

Submit a pipeline diagram, one failed-and-repaired quality gate, the security policy and reports, a successful publication URL, image tags and digest, a digest-pinned QR run, and cleanup explanation. If you did not configure publishing credentials, state that the upload remains incomplete and submit the non-publishing evidence separately.

[Contents](../index.md) · [Chapter 13](../chapters/13-ci-delivery.md) · [Official references](../appendices/references.md)
