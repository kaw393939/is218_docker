# Official references and project provenance

This book uses original explanations and exercises grounded in the primary references below. Consult the official documentation for changing installation requirements, command options, package versions, and registry authentication rules. The edition was prepared on December 4, 2026; image tags can move after an exercise is written.

## Original teaching project

The running QR-code example is adapted from [kaw393939/module7_is601](https://github.com/kaw393939/module7_is601). That repository supplies the starting application and Git history. This book expands it into a course on containerization, application packaging, storage, networking, lifecycle management, and delivery. The original project and the upstream software dependencies retain their own authorship and applicable licenses.

## Concepts and installation

| Reference | Use it for |
| --- | --- |
| [Docker's container introduction](https://docs.docker.com/learn/content/what-is-a-container/) | Images, isolated processes, and comparison with virtual machines |
| [Docker Engine](https://docs.docker.com/engine/) | Client, daemon, runtime, and Engine capabilities |
| [Open Container Initiative](https://opencontainers.org/) | Image, runtime, and distribution interoperability specifications |
| [Docker Desktop for macOS](https://docs.docker.com/desktop/setup/install/mac-install/) | Current Mac installation and hardware requirements |
| [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) | Current Windows and WSL setup requirements |
| [Install Docker Engine](https://docs.docker.com/engine/install/) | Distribution-specific Linux installation |
| [Linux post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) | Daemon access, groups, and operating-system setup |
| [Rootless mode](https://docs.docker.com/engine/security/rootless/) | Running Engine without a rootful daemon |
| [Microsoft WSL installation](https://learn.microsoft.com/en-us/windows/wsl/install) | WSL setup on supported Windows systems |
| [Git documentation](https://git-scm.com/doc) | Git setup, cloning, commits, and repository workflows |

## Command line and container lifecycle

| Reference | Use it for |
| --- | --- |
| [Docker CLI reference](https://docs.docker.com/reference/cli/docker/) | Complete command and option reference |
| [Running containers](https://docs.docker.com/engine/containers/run/) | Container options, processes, exit status, and runtime configuration |
| [`docker container run`](https://docs.docker.com/reference/cli/docker/container/run/) | Create-and-start behavior and run flags |
| [`docker container exec`](https://docs.docker.com/reference/cli/docker/container/exec/) | Additional processes inside running containers |
| [`docker container stop`](https://docs.docker.com/reference/cli/docker/container/stop/) | Stop signals and graceful-shutdown timeouts |
| [`docker inspect`](https://docs.docker.com/reference/cli/docker/inspect/) | Structured resource metadata and format expressions |
| [`docker container cp`](https://docs.docker.com/reference/cli/docker/container/cp/) | Copying between containers and the host |
| [`docker container commit`](https://docs.docker.com/reference/cli/docker/container/commit/) | Snapshot behavior, pausing, supported configuration, and excluded mounts |
| [`docker image save`](https://docs.docker.com/reference/cli/docker/image/save/) | Image archives for later loading |
| [Docker contexts](https://docs.docker.com/engine/manage-resources/contexts/) | Selecting the daemon targeted by commands |
| [Pruning unused data](https://docs.docker.com/engine/manage-resources/pruning/) | Cleanup scopes and resource removal |

## Dockerfiles and image builds

| Reference | Use it for |
| --- | --- |
| [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) | `FROM`, `RUN`, `COPY`, `USER`, `ENTRYPOINT`, `CMD`, and other instructions |
| [Build contexts](https://docs.docker.com/build/concepts/context/) | Build inputs and `.dockerignore` |
| [Build cache invalidation](https://docs.docker.com/build/cache/invalidation/) | Why steps run again or reuse earlier results |
| [Build best practices](https://docs.docker.com/build/building/best-practices/) | Dependency order, focused images, and maintained inputs |
| [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/) | Separating build tools from runtime content |
| [Build secrets](https://docs.docker.com/build/building/secrets/) | Temporary credential mounts during builds |
| [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/) | AMD64, ARM64, builders, and emulation |

## Compose, configuration, storage, and networking

| Reference | Use it for |
| --- | --- |
| [How Compose works](https://docs.docker.com/compose/intro/compose-application-model/) | Services, networks, volumes, and the Compose application model |
| [Compose specification](https://docs.docker.com/reference/compose-file/) | Current Compose file syntax |
| [Compose CLI](https://docs.docker.com/reference/cli/docker/compose/) | `up`, `run`, `exec`, `logs`, `ps`, and other commands |
| [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/) | Dependency conditions, health checks, and completed jobs |
| [Compose interpolation](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/) | Shell values, `.env`, defaults, and YAML substitution |
| [`docker compose down`](https://docs.docker.com/reference/cli/docker/compose/down/) | Container, network, and optional volume removal |
| [Storage overview](https://docs.docker.com/engine/storage/) | Writable layers, volumes, bind mounts, and temporary storage |
| [Volumes](https://docs.docker.com/engine/storage/volumes/) | Volume lifecycle, initialization, and backup considerations |
| [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) | Host paths, permissions, and obscured image content |
| [Networking overview](https://docs.docker.com/engine/network/) | Container network behavior and available drivers |
| [Bridge networks](https://docs.docker.com/engine/network/drivers/bridge/) | User-defined networks and container-name resolution |
| [Port publishing](https://docs.docker.com/engine/network/port-publishing/) | Host bindings and container ports |

## Security and delivery

| Reference | Use it for |
| --- | --- |
| [Docker Engine security](https://docs.docker.com/engine/security/) | Daemon access, capabilities, and isolation boundaries |
| [Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/) | Memory and CPU controls |
| [Docker builds in GitHub Actions](https://docs.docker.com/build/ci/github-actions/) | Building and publishing container artifacts in CI |
| [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) | GHCR authentication, package access, and publication |
| [Docker registry login](https://docs.docker.com/reference/cli/docker/login/) | Registry sessions and credential handling |
| [Create a Docker Hub repository](https://docs.docker.com/docker-hub/repos/create/) | Namespace, repository name, and public visibility setup |
| [Docker personal access tokens](https://docs.docker.com/security/access-tokens/personal-access-tokens/) | Dedicated automation credentials, expiration, and rotation |
| [Docker token permission reference](https://docs.docker.com/security/access-tokens/reference/) | Minimum repository read/write permission for publication |
| [GitHub Actions secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) | Repository secret setup and restrictions on forked pull requests |
| [GitHub Actions variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables) | Non-secret configuration and variable contexts |
| [Reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) | Sharing the complete validation gates through `workflow_call` |
| [Manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) | `workflow_dispatch`, branch selection, and the Actions interface |
| [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Immutable action selection and untrusted-workflow risks |
| [Trivy image command reference](https://trivy.dev/docs/latest/references/configuration/cli/trivy_image/) | Image scanning, scanners, output formats, and CLI options |
| [Trivy filtering](https://trivy.dev/docs/latest/guide/configuration/filtering/) | Severity, vulnerability status, and unfixed findings |
| [Trivy exit-code behavior](https://trivy.dev/docs/latest/guide/configuration/others/) | Turning a detected finding into a blocking gate |
| [Ruff documentation](https://docs.astral.sh/ruff/) | Focused Python lint rules and configuration |

## Apache HTTP Server and QR libraries

| Reference | Use it for |
| --- | --- |
| [Official Apache HTTP Server image](https://hub.docker.com/_/httpd) | `httpd` image variants, document-root paths, and container examples |
| [Apache HTTP Server 2.4 documentation](https://httpd.apache.org/docs/2.4/) | Server configuration, starting and stopping, logs, modules, and HTTP behavior |
| [Python `qrcode` on PyPI](https://pypi.org/project/qrcode/) | QR generation API, image factories, and package metadata |
| [Pillow on PyPI](https://pypi.org/project/pillow/) | Python image-library package metadata and release information |
| [Pillow documentation](https://pillow.readthedocs.io/en/stable/) | Image files, colors, and PNG behavior |
| [PyPNG on PyPI](https://pypi.org/project/pypng/) | The alternative PNG library used by some `qrcode` configurations and the original project |
| [Python `argparse`](https://docs.python.org/3/library/argparse.html) | CLI arguments and argument errors |
| [Python `unittest`](https://docs.python.org/3/library/unittest.html) | The native test runner and test discovery |

Use the repository's requirements files for this edition's declared dependencies. A library mentioned for background is not necessarily installed in the current application image. For example, the current QR app uses the Pillow image backend, while PyPNG also appears in the original project's dependency list.

[Contents](../index.md) · [Review answers](review-answers.md)
