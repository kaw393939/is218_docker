# Docker and containerization glossary

Use these definitions while reading the chapters and interpreting command output. Terms describe this book's Linux-container workflow unless a definition states otherwise.

| Term | Meaning |
| --- | --- |
| **API** | A defined interface through which software requests operations from another component. The Docker CLI uses the Docker Engine API to ask a daemon to manage resources. |
| **Architecture** | A CPU instruction-set target, such as `amd64` or `arm64`. An image needs compatible binaries or a suitable emulation environment. |
| **Artifact** | A produced output intended to be retained or distributed, such as an image, PNG file, test report, or archive. |
| **Attach** | Connect a client to a container's existing main-process streams. It does not start a new shell; input and signals can affect that process. |
| **Base image** | An image used as the starting point of a build stage through `FROM`. It supplies filesystem content and inherited configuration. |
| **Batch job** | An application that performs a finite task and exits. The QR generator is a batch job, so a successful exit is expected. |
| **Bind mount** | A mount connecting a particular path on the daemon host to a path inside a container. Host location and permissions matter. |
| **Bridge network** | A virtual network commonly used for containers on one Docker host. A user-defined bridge supplies useful isolation and name-based discovery. |
| **Build argument (`ARG`)** | A build-time parameter declared in a Dockerfile. It is not automatically a runtime environment variable and is unsuitable for secrets. |
| **Build cache** | Stored results from earlier build work that a builder may reuse when its cache inputs match. Cache behavior does not replace dependency management. |
| **Build context** | The set of files and directories available to a build. The final `.` in a common `docker build ... .` command selects the current directory. |
| **BuildKit** | The build engine behind modern Docker builds, supporting features such as concurrent work, caching, and build-secret mounts. |
| **Builder** | The configured environment that performs image builds. Different builders can have different capabilities and caches. |
| **Capability** | A separable Linux privilege. Dropping unneeded capabilities reduces what a container process can do. |
| **cgroups** | Linux control groups that account for and constrain resources such as memory and CPU. They complement process isolation. |
| **CLI** | Command-line interface: a program controlled through terminal commands and options. `docker` is a CLI client. |
| **Client** | The component sending requests to a service. Your Docker CLI can contact a local or remote daemon. |
| **Compose** | Docker tooling that uses a declarative configuration to manage an application's services, networks, volumes, and related resources. |
| **Compose project** | A named group of Compose-managed resources. The project name helps separate one application's containers, networks, and volumes from another's. |
| **Container** | An isolated execution environment for an application process, created from an image plus runtime configuration and a writable filesystem layer. |
| **Container ID** | An identifier for one container object. It differs from the image ID and from a Compose service name. |
| **Container port** | A port on which an application listens inside a container's network environment. It is distinct from a published host port. |
| **Container runtime** | Software that creates and manages container processes according to container configuration and isolation mechanisms. |
| **containerd** | A container-management component used by Docker Engine for lower-level tasks such as image and container lifecycle management. |
| **Containerization** | Packaging and running applications with isolated process environments and their user-space dependencies. Docker is one toolset for this approach. |
| **Context** | A Docker CLI connection profile selecting a daemon endpoint. This is different from a build context. |
| **Daemon** | A background service. The Docker daemon manages images, containers, networks, and volumes in response to API requests. |
| **Declarative configuration** | A description of desired resources or behavior, such as `compose.yaml`, rather than a list of manual changes made to a running system. |
| **Dependency** | A library, runtime, service, or other component required by an application. Image dependencies and runtime service dependencies are different concerns. |
| **Detached mode** | Client behavior selected with `-d`: start the container and return the terminal. It does not make the application independent of its main process. |
| **Digest** | A content-derived identifier such as a `sha256` digest. Manifest, image-index, and configuration digests identify different objects. |
| **Docker Desktop** | An integrated Docker development application. For Linux-container workflows on macOS and Windows, it provides a Linux execution environment as well as tooling. |
| **Docker Engine** | Docker's client/server container platform, including its daemon and API. It can run directly on supported Linux hosts. |
| **Docker Hub** | A public registry service that stores image repositories, including Docker Official Images and users' images. |
| **Dockerfile** | A text file containing instructions for building an image. It records a repeatable build procedure rather than a running container. |
| **`.dockerignore`** | A file specifying paths to exclude from a build context. It reduces unwanted input and helps keep local data out of builds. |
| **DNS** | Domain Name System: name-to-address resolution. Docker user-defined networks can resolve appropriate container names and network aliases. |
| **Entrypoint (`ENTRYPOINT`)** | Image startup configuration commonly used to select the executable. With exec-form entrypoints, `CMD` often supplies default arguments. |
| **Environment variable** | A named value provided to a process, such as `FILL_COLOR`. Runtime environment values can be visible in container metadata. |
| **Ephemeral** | Short-lived or disposable. A container can be disposable while important data persists in separately managed storage. |
| **Exec** | Start an additional process inside an already running container, as with `docker exec`. It does not replace or restart the main process. |
| **Exec form** | The JSON-array form of a Dockerfile command, such as `["python", "main.py"]`, which does not implicitly insert a command shell. |
| **Exit code** | An integer returned when a process terminates. Zero conventionally indicates success; nonzero values require application-specific interpretation. |
| **Expose (`EXPOSE`)** | Dockerfile metadata documenting a port. It does not by itself publish that port on the host. |
| **Foreground** | Execution attached to the terminal, or an application's choice to remain as the active main process rather than daemonizing. Distinguish these two meanings. |
| **Healthcheck** | A configured command that reports whether a running service appears healthy. A running process and a healthy application are not identical states. |
| **Host** | The machine or environment providing a resource. For Docker operations, the daemon host can differ from the computer running the CLI. |
| **Host port** | A port on the daemon host forwarded to a container port through publication. Use a loopback binding for local classroom servers. |
| **Image** | A packaged filesystem and startup configuration used to create containers. Its existing layers are read-only. |
| **Image ID** | A local identifier associated with an image's configuration/content. It should not be substituted blindly for a registry manifest digest. |
| **Image index** | A registry object that can point to manifests for different platforms, letting one reference select compatible content. |
| **Immutable** | Unchanged after creation. Image layers are immutable, although tags that refer to images can move. |
| **Init process** | A process responsible for forwarding signals and reaping child processes. Docker's `--init` can insert a small init inside a container. |
| **Kernel** | The operating-system component managing processes, memory, devices, and other core resources. Linux containers share their runtime host's Linux kernel. |
| **Layer** | A filesystem changeset used in an image. Shared layers let multiple images reuse content without storing every byte separately. |
| **Localhost / loopback** | A network endpoint referring to the current network environment. `localhost` inside a container refers to that container, not another service or the host. |
| **Manifest** | Image metadata describing configuration and filesystem layer references for an image, commonly associated with a specific platform. |
| **Mount** | A filesystem attachment making storage available at a path. A mount can hide the image's files at its target path while active. |
| **Multi-stage build** | A Dockerfile with multiple build stages, allowing selected artifacts to be copied into a final image without retaining every build tool. |
| **Namespace** | A Linux mechanism giving a process a restricted view of resources such as process IDs, network interfaces, or mounts. In a registry name, “namespace” instead means an account or grouping. |
| **Network alias** | An additional name by which a container endpoint can be discovered on a particular Docker network. It is scoped to that network. |
| **Non-root user** | A process identity other than UID 0. It reduces privileges but still needs appropriate permissions on files and mounts. |
| **OCI** | Open Container Initiative: an organization defining specifications for container images, runtimes, and distribution. |
| **PID 1** | The first process in a process namespace. In a container it is normally the main process or an init, with special signal and child-process responsibilities. |
| **Platform** | An operating-system and CPU-architecture combination, sometimes including a variant, such as `linux/arm64`. |
| **Port publishing** | Configuring a host-to-container port mapping. It differs from communication directly between containers on a shared network. |
| **Pull** | Retrieve an image reference and required content from a registry into an image store. It does not automatically update existing containers. |
| **Push** | Upload an image reference and required content to a registry where the account has permission. |
| **Read-only mount** | A mount that prevents writes through that attachment. Another container may still have a writable attachment to the same storage. |
| **Registry** | A service storing and distributing image repositories and related artifacts. Docker Hub and GitHub Container Registry are examples. |
| **Repository** | A named collection. In Git, it stores version-controlled project history; in a registry, it groups image references. These are different repository types. |
| **Restart policy** | Runtime configuration deciding whether a container should restart after exit or daemon restart. It does not repair the underlying application. |
| **Root filesystem** | The filesystem view beginning at `/` inside a container. It combines image content, the writable layer, and attached mounts. |
| **Rootless Docker** | A configuration running the Docker daemon and containers without host root privileges, using user namespaces and other mechanisms. |
| **Secret** | Sensitive information such as a token or password. Use an appropriate secret delivery mechanism; ordinary environment values and build arguments are not secret stores. |
| **Service** | A named application component in Compose configuration. A service definition can be used to create one or more containers. |
| **Shell form** | A Dockerfile command form interpreted through a shell, which can introduce expansion and signal-forwarding behavior different from exec form. |
| **Signal** | A process notification such as SIGTERM or SIGKILL. Graceful shutdown depends on the application handling the relevant signal. |
| **Snapshot / commit** | An image created from a container's filesystem changes and supported configuration. It excludes mounted data and process memory. |
| **Standard input/output/error** | The three conventional process streams: input (stdin), normal output (stdout), and diagnostic output (stderr). Docker can attach to or collect these streams. |
| **Tag** | A human-readable image reference such as `1.0` or `2.4-alpine`. It is movable and does not guarantee immutable content. |
| **tmpfs** | A temporary memory-backed filesystem mount. Its data does not persist after the container stops. |
| **TTY** | A terminal interface allocated with `-t`. It supports interactive programs but can interfere with pipelines that expect raw bytes. |
| **UID / GID** | Numeric user and group identifiers used by Linux permissions. Matching names on two systems do not necessarily imply matching IDs. |
| **Virtual machine (VM)** | A virtualized computer running a guest operating-system kernel. A VM can host many containers. |
| **Volume** | Docker-managed storage with a lifecycle separate from an individual container. A named volume persists until it is explicitly removed. |
| **Writable layer** | A container-specific filesystem layer storing changes outside mounts. Removing the container removes this layer. |
| **WSL 2** | Microsoft's Windows Subsystem for Linux environment using a Linux kernel, commonly used as Docker Desktop's Linux backend on Windows. |

## Official references

See the [Docker CLI reference](https://docs.docker.com/reference/cli/docker/), [Docker storage documentation](https://docs.docker.com/engine/storage/), [Docker networking overview](https://docs.docker.com/engine/network/), [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), [Compose specification](https://docs.docker.com/reference/compose-file/), and [OCI specifications](https://opencontainers.org/) for details and current terminology.

[Contents](../index.md) · [Command reference](command-reference.md)
