# 13. CI/CD with GitHub Actions and Docker Hub

## Learning outcomes

You will explain continuous integration and delivery, read a GitHub Actions pipeline, configure Docker Hub publication without committing credentials, interpret failed quality and security gates, and identify the exact image produced by a release. The [CI/CD pipeline lab](../labs/cicd-pipeline.md) turns these ideas into a complete exercise.

## Source, artifacts, and environments

GitHub stores source code, Dockerfiles, the book, and commit history. Docker Hub stores built container images. A Git push uploads commits; an image push uploads an artifact. Cloning a repository does not install its image, and committing a Dockerfile does not automatically publish anything unless a workflow explicitly does that work.

**Continuous integration**, or CI, runs checks as changes arrive. **Continuous delivery** prepares a verified artifact for use in an environment. **Continuous deployment** automatically updates a running environment. This repository checks changes and publishes images after the gates succeed. Uploading the QR image does not deploy the gallery or start a public website.

A useful release record connects the reviewed source commit, successful checks, published image digest, platform, and runtime configuration. A tag such as `v1.0.0` helps people select a release. A digest identifies actual content because a tag can later move.

The Apache exercise uses `docker commit` to make container filesystem changes visible in a new image. That is useful for a managed experiment. It does not capture mounted data, process memory, or the commands that produced the filesystem. Translate the result into versioned source and a Dockerfile before using it as a repeatable CI release.

## Read a workflow as a chain of evidence

Open `.github/workflows/validate.yml` and `.github/workflows/publish.yml`. A **workflow** responds to an event. A **job** runs on a runner, a fresh Linux environment in this example. A **step** runs a command or uses an action. Separate jobs do not automatically share their local images and files.

![Quality gates before publication: lint, tests, book checks, Docker smoke tests, and QR, Apache, and counter scans; release publication then builds, tests, scans, pushes, and records the image digest.](../assets/quality-pipeline.svg)

`validate.yml` runs on branch pushes, pull requests, manual runs, and `workflow_call`. The last trigger lets the publisher reuse the same checks rather than maintaining a weaker duplicate. In the publisher, `publish` depends on the reusable `checks` job. All its required quality and security jobs must succeed first.

| Gate | Evidence | Example failure |
| --- | --- | --- |
| Ruff lint | Selected Python errors and unused imports are absent | Undefined name or unused import |
| Application tests | Documented Python behavior works | Invalid URL accepted or PNG output incorrect |
| Book structure and links | Required content and local destinations exist | Missing chapter or broken link |
| Strict documentation build | MkDocs builds without ignored warnings | Invalid navigation entry |
| Docker smoke tests | Images, processes, mounts, and HTTP examples work | Non-root output fails or Apache content is lost |
| Trivy image gates | No detected HIGH/CRITICAL findings under the chosen vulnerability and secret policy | Vulnerable library or embedded credential |

The lint command is deliberately focused:

```bash
ruff check --select E9,F main.py tests scripts examples/compose-counter
```

It checks selected Python problems; it is not a complete style, architecture, or security review. A unit test cannot prove that the Dockerfile copied the right file. A successful image build cannot prove that its non-root user can write to a volume. Different checks cover different boundaries.

## Start with checking, without publishing credentials

In your own GitHub repository or course fork, open **Actions** and inspect a validation run. If GitHub asks you to enable workflows in the fork, read and enable them. Expand a job and step to see its command, logs, and result. A nonzero exit status normally fails the step and blocks dependent work.

From the repository root, activate the virtual environment from Chapter 11 and reproduce the quality checks:

```bash
python -m pip install -r requirements.txt -r requirements-docs.txt
ruff check --select E9,F main.py tests scripts examples/compose-counter
python -m unittest discover -s tests -v
python scripts/check_book.py
mkdocs build --strict
python scripts/export_book.py
bash scripts/smoke_test.sh
```

The smoke test needs a running Docker Engine. Fresh CI runners expose assumptions hidden by a laptop's cached images, pre-existing volumes, or installed packages. Completed runs retain readable book artifacts. Security jobs retain separate reports and inventories, including when a completed scan finds a blocking issue.

Do not add a registry credential to fix a failing unit test or book build. Those checks do not need permission to upload images.

## Set up a Docker Hub destination

The next steps configure your own account. The checked-in workflow does not supply a Docker Hub identity or token. Remote publication remains unverified until you configure it, trigger it, and confirm a successful upload.

Sign in to [Docker Hub](https://hub.docker.com/). Select **My Hub → Repositories → Create repository**, choose your personal namespace, name the repository `is218_docker`, and select **Public** for this teaching exercise. Add a short description and create it. Record the full image name, such as `your-dockerhub-user/is218_docker`. Your Docker ID may differ from your GitHub username. Docker's [repository instructions](https://docs.docker.com/docker-hub/repos/create/) document current visibility and naming options.

The repository name is the portion after the namespace. This pipeline stores username and repository name separately. Do not enter a full image URL, `docker.io/` prefix, or `:tag` in its repository-name setting.

Review the Dockerfile's copied files before uploading. Public images distribute those files and layers. Deleting a secret in a later layer does not remove it from an earlier layer or retract already downloaded copies.

## Create a dedicated access token

In Docker Home, use your avatar's **Account settings → Personal access tokens → Generate new token**. Give it a descriptive name such as `is218-github-actions`, choose a course-appropriate expiry, and select **Repo Read & Write** for image pushes. This workflow needs neither deletion permission nor Cloud Sandboxes access. Copy the token to a password manager when Docker displays it; it is not shown again. Follow the current [PAT instructions](https://docs.docker.com/security/access-tokens/personal-access-tokens/) and [permission reference](https://docs.docker.com/security/access-tokens/reference/).

A personal token's repository permission applies across repositories the account can access; it is not restricted to this one repository. Use the lowest sufficient permission, a dedicated token, and an expiry. Organization token options exist, but this beginner workflow uses your personal namespace.

Use the token instead of your account password. Never put it into a Git commit, Dockerfile, issue, screenshot, or command's literal text. GitHub secret storage supplies the credential to the automated publisher.

## Add GitHub variables and the secret

In **your GitHub repository → Settings → Secrets and variables → Actions**, use the **Variables** and **Secrets** tabs as follows. You need sufficient repository access to configure them.

| Name | Create it under | Value |
| --- | --- | --- |
| `DOCKERHUB_USERNAME` | Variables → New repository variable | Your lowercase Docker Hub username |
| `DOCKERHUB_REPOSITORY` | Variables → New repository variable | `is218_docker`, or another repository name you created |
| `DOCKERHUB_TOKEN` | Secrets → New repository secret | The dedicated Docker Hub PAT |

The repository-name variable is optional and defaults to `is218_docker`. The username and token are required for publication. Save the token as a **secret**, not a variable. Variables are ordinary configuration; the workflow reads them through `vars`, while the credential uses `secrets`. GitHub's [secret setup instructions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) describe the controls.

Confirm setting names and destination without printing the token. If it is exposed, revoke it, create a replacement, and update the secret. Deleting a screenshot or rewriting a commit does not make an exposed token safe to reuse.

## Rehearse publication, then make a release

The publisher accepts these triggers:

| Trigger | Docker Hub tags |
| --- | --- |
| Manual run on `main`, with no custom inputs | `sha-` followed by the full source commit SHA |
| Push `vN.N.N`, such as `v1.0.0`, on a commit already belonging to `main` | Full SHA tag and the matching `v1.0.0` tag |

The event listens for `v*`, but validation rejects names that are not plain numeric `vN.N.N`. This edition does not accept arbitrary prerelease suffixes. It does not automatically publish `latest`. Manual publication from another branch fails; release tags must identify commits already on `main`.

For the first attempt, select **Actions → Publish QR image to Docker Hub → Run workflow**, choose `main`, and run it. There are no custom version inputs; repository settings supply the destination. GitHub offers the manual button when a workflow with `workflow_dispatch` exists on the default branch.

The complete reusable validation workflow runs first. The publication job then builds the release image once, tests its non-root runtime and PNG output, and scans that local artifact. Only successful gates permit Docker Hub login and upload. Additional tags point to the same image; the publisher does not rebuild between scanning and pushing. It records the local image ID and checks it again before pushing.

After a successful rehearsal, tag a reviewed source commit in your own repository:

```bash
git switch main
git pull --ff-only
git status --short
git tag -a v1.0.0 -m "Release IS218 Docker QR image v1.0.0"
git push origin v1.0.0
```

Check that your working tree is clean and `origin` is your intended repository. Use a new version if that tag already exists. Avoid moving a published release tag. Configure team rules so only trusted maintainers can tag reviewed commits. A protected GitHub environment can optionally require a reviewer before the publishing job receives credentials, where supported by the repository's plan and settings.

## Read a security gate accurately

Trivy inventories detected packages and matches them with vulnerability advisories. It also detects likely secrets. A correct QR image can still contain a vulnerable runtime library; a clean scanner result does not prove application correctness or identify every possible security issue.

The repository blocks detected **HIGH and CRITICAL** vulnerabilities and secrets. Vulnerability coverage includes operating-system and language packages. **Unfixed vulnerabilities also block**: `ignore-unfixed` is false. This is the selected release policy, not a promise that every upstream image will satisfy it on every date.

With Trivy installed from its official instructions, reproduce the core QR gate:

```bash
docker build --pull -t is218-qr:scan .
trivy image --scanners vuln,secret --severity HIGH,CRITICAL --ignore-unfixed=false --exit-code 1 is218-qr:scan
```

The validation matrix also builds and scans the customized Apache and web/Redis counter images. A scan can become red when the advisory database changes even if your source does not. Read the image identity, scanner version, database details, package, installed version, finding ID, severity, and fixed version. Artifacts contain a redacted JSON report, readable table, and CycloneDX software bill of materials, or **SBOM**. An SBOM lists components; it is not a certificate that they are safe. Raw secret matches and source snippets are removed from retained scan evidence.

During preparation of this edition, the initial strict scan found 86 HIGH/CRITICAL OS-package findings in the original Debian-based QR image, mostly without fixes, and 14 fixable HIGH findings in the initial Apache image. The Python application tests passed and its Python packages had no detected findings. This demonstrates why application tests and image scanning are separate gates. Those counts describe that scan, not a permanent assessment of either image family. A maintained replacement base or updated packages still need full behavioral and security verification; a smaller distribution is not automatically safer.

The remediation changed the QR and counter bases to the maintained `python:3.12-alpine` image and upgraded Alpine packages with `apk upgrade --no-cache`. The customized Apache image also upgrades its Alpine packages. Subsequent strict local scans of all three customized images detected zero HIGH/CRITICAL findings and zero secrets at that check time. The threshold was not weakened. Every new build must still rerun its checks.

Upgrading packages during a build trades some repeatability for receiving current repository fixes: a moving base tag and changing package repositories can produce a different result tomorrow. Record the built digest, package inventory, and scan evidence. Stronger reproducibility requires deliberately controlled base digests and package inputs together with a maintained update process, rather than freezing a vulnerable image indefinitely.

When a fix exists, update the affected dependency or base, rebuild, and rerun tests and scans. For an unfixed issue, investigate vendor guidance, test a maintained alternative where appropriate, or hold the release. Do not lower severity, force exit status zero, add blanket ignores, or set `continue-on-error` merely to get green. A failed database download is infrastructure failure, not a clean scan. Repair or retry that transient failure separately.

Read Trivy's [filtering policy](https://trivy.dev/docs/latest/guide/configuration/filtering/) and [exit-code behavior](https://trivy.dev/docs/latest/guide/configuration/others/) before proposing a policy change. Larger organizations may document reviewed exceptions with an owner and expiry; this teaching pipeline ships without exemptions.

## Verify the artifact and preserve a rollback path

Open your Docker Hub repository's tag list and compare it with the successful workflow summary. Record the source commit, SHA tag, optional version tag, registry digest, workflow URL, and platform. Publication evidence is retained as a workflow artifact even when a later step fails; the existence of an artifact alone does not establish a successful upload.

This publisher produces **Linux AMD64**. Apple Silicon may require emulation to run it; a successful AMD64 release is not a multi-platform claim. Multi-platform delivery requires suitable builders and behavior checks for each intended platform.

Replace the placeholders with your own namespace and the actual digest printed by the push:

```bash
docker pull your-dockerhub-user/is218_docker@sha256:ACTUAL_DIGEST
docker run --rm --platform linux/amd64 your-dockerhub-user/is218_docker@sha256:ACTUAL_DIGEST --url https://www.njit.edu
```

This check intentionally discards its PNG when the container is removed. Add the named-volume pattern from Chapter 8 to keep it. Do not invent a digest or substitute a local image ID for a registry manifest digest.

A rollback recreates the affected container from a previously tested digest and saved configuration. Restarting the existing container does not select a different image. Restoring an older image does not recover deleted volume data or necessarily reverse a data-format migration. Keep release records and backup procedures together.

Compose remains a single-Engine application model. Successful publication or `compose up` does not supply public DNS, TLS, monitoring, resilient multi-host storage, capacity planning, or an operational update process. A cluster scheduler such as Kubernetes adds another layer of responsibilities beyond this beginner pipeline.

## Protect the workflow and its credentials

Pull-request validation uses read access and does not receive the Docker Hub token. Forked pull requests normally do not receive repository secrets. Do not switch to `pull_request_target` and execute untrusted pull-request code with privileged credentials. Review workflow changes as carefully as application changes.

The shipped workflows pin external actions to immutable commits with readable version comments. That selects the action code reviewed; a movable version tag does not provide the same guarantee. Maintain reviewed updates for actions, scanners, base images, runners, and packages. Keep credentials limited to the step that needs them and avoid commands that dump the environment. Secret masking is a safeguard, not permission to print sensitive values. Consult GitHub's [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use).

For an optional local login, use Bash or WSL Bash and standard input. On macOS, enter `bash` first if your shell is Zsh:

```bash
dockerhub_user="your-dockerhub-user"
IFS= read -r -s -p 'Docker Hub PAT: ' dockerhub_token
printf '\n'
printf '%s' "$dockerhub_token" | docker login --username "$dockerhub_user" --password-stdin
unset dockerhub_token
```

This sends the token to Docker without echoing it to the terminal or placing its literal value in shell history. Docker uses its configured credential mechanism for the resulting session. Use `docker logout` on shared machines. Your laptop login does not configure a GitHub runner's session.

## Practice and review

Complete the [pipeline lab](../labs/cicd-pipeline.md): demonstrate a failed gate, repair it without weakening checks, and trace publication from source to digest. If Docker Hub credentials are not configured, finish the non-publishing stages and state that the remote upload remains unverified.

1. What is the difference between pushing source code and pushing an image?
2. Why should pull-request tests usually run without registry write credentials?
3. What does a digest add to a release record?
4. Why can one architecture pass its tests while another fails?
5. Which operational responsibilities remain after `docker compose up` succeeds?

[Contents](../index.md) · [CI/CD lab](../labs/cicd-pipeline.md) · [Official references](../appendices/references.md)
