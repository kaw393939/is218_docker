# Docker command reference

Use this reference after working through the chapters. Examples are patterns, not a script to paste from top to bottom: a command that names a container, image, volume, or network assumes that resource exists. Replace uppercase placeholders with your own values. Commands use Bash/Zsh/WSL syntax; see [setup](../chapters/02-setup.md) for PowerShell differences.

The short commands and object commands often mean the same thing: `docker ps` is `docker container ls`, `docker images` is `docker image ls`, and `docker rmi` is `docker image rm`. This book favors readable commands and explicit resource names. Run `docker COMMAND --help` to check the options supported by your installed version.

## Find your environment and get help

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker --help` | List command groups | Help can be read without a running daemon. |
| `docker run --help` | Read options for one command | Options before and after the image have different meanings. |
| `docker version` | Show client and server versions | A client-only result can indicate a daemon connection problem. |
| `docker info` | Inspect the selected daemon's environment | Review output before sharing infrastructure details. |
| `docker context ls` | List daemon connection profiles | The active context is marked with an asterisk. |
| `docker context show` | Print the selected context name | Check this before cleanup. |
| `docker context inspect CONTEXT` | Inspect an endpoint configuration | A context is a connection profile, not a separate container. |
| `docker context create is218-local --docker host=unix:///var/run/docker.sock` | Make a Linux socket context | Linux Engine example only; Desktop/rootless socket paths differ. It does not install an engine. |
| `docker context use CONTEXT` | Select another endpoint | Later commands affect the selected daemon. |
| `docker context rm is218-local` | Remove a context you created | Switch away first; this removes the profile, not remote resources. |
| `docker system df` | Summarize Docker disk use | Shared image layers affect the totals. |
| `docker events --since 10m` | Observe recent and live daemon events | Continues until `Ctrl+C`; event history is limited. |

## Build and manage local images

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker pull httpd:2.4-alpine` | Download an image reference | A tag can change; inspect the digest for exact content. |
| `docker image ls` or `docker images` | List local images | Images are separate from containers. |
| `docker image ls --digests` | Include available registry digests | A local image ID is not necessarily its registry manifest digest. |
| `docker image inspect is218-qr:1.0` | Inspect image configuration and layers | Does not inspect the state of a running container. |
| `docker image history is218-qr:1.0` | Show recorded build history | It is not the original Dockerfile and may be incomplete for reconstruction. |
| `docker build -t is218-qr:1.0 .` | Build the root Dockerfile using the current directory as context | The final `.` selects build context; `.dockerignore` filters files. |
| `docker build -f Dockerfile -t is218-qr:1.0 .` | Choose a Dockerfile explicitly | `-f` does not change the context directory. |
| `docker build --pull -t is218-qr:1.0 .` | Check for updated base images while building | Dependency pins can still refer to older packages. |
| `docker build --no-cache -t is218-qr:1.0 .` | Rebuild without reusing instruction cache | Does not itself request a newer base image; combine with `--pull` if needed. |
| `docker buildx ls` | List configured builders | Builders and their caches can be separate. |
| `docker buildx inspect` | Inspect the current builder | Multi-platform support depends on builder setup. |
| `docker tag is218-qr:1.0 is218-qr:classroom` | Add another local reference | Does not duplicate all layers or publish anything. |
| `docker image rm is218-qr:classroom` or `docker rmi is218-qr:classroom` | Remove a local image reference | Content used by other tags or containers can remain. |
| `docker image save -o qr-image.tar is218-qr:1.0` | Archive image layers, tags, and metadata | Does not back up mounted application data. |
| `docker image load -i qr-image.tar` | Restore an image archive created by `save` | The image still targets specific OS/CPU platforms. |
| `docker export -o container-files.tar is218-stopped` | Archive a container filesystem | Mounted content and original image metadata are excluded. |
| `docker import container-files.tar is218-filesystem:1.0` | Make an image from a filesystem archive | A usable startup configuration may need to be supplied separately. |

## Authenticate and publish images

These operations use a registry account. Replace `YOUR_DOCKERHUB_USER`; publish only content you intend to share.

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker login` | Authenticate to Docker Hub using its interactive flow | Do not paste a password into a Dockerfile or command history. |
| `docker login ghcr.io` | Authenticate to another registry | Follow that registry's token and permission requirements. |
| `docker tag is218-qr:1.0 YOUR_DOCKERHUB_USER/is218-qr:1.0` | Name an image for a registry repository | The namespace must belong to an account you can publish to. |
| `docker push YOUR_DOCKERHUB_USER/is218-qr:1.0` | Upload the named image | Tagging alone never uploads it. |
| `docker pull YOUR_DOCKERHUB_USER/is218-qr:1.0` | Retrieve a published image | Pulling does not replace running containers automatically. |
| `docker logout` | End the default registry login | Credentials may be managed by a configured credential helper. |
| `docker logout ghcr.io` | End a particular registry login | Does not delete images already uploaded. |

## Read `docker run` correctly

```text
docker run [container options] IMAGE [command or arguments]
```

Options configure a new container. Words after `IMAGE` interact with that image's `ENTRYPOINT` and `CMD`. For the QR image, `--url` after the image is a Python application argument. For Alpine, `sh` after the image replaces its default command.

| Option | Example | What to remember |
| --- | --- | --- |
| No `-d` | `docker run --rm httpd:2.4-alpine` | Attach the client to the main process's streams; the terminal stays occupied. No host port is published here. |
| `-d` | `docker run -d --name is218-web httpd:2.4-alpine` | Detach the client; the process still runs in the container. |
| `-i` | `docker run --rm -i alpine:3.22 cat` | Keep standard input open; useful for piped input. |
| `-t` | `docker run --rm -it alpine:3.22 sh` | Allocate a terminal; combine with `-i` for interactive work. Avoid `-t` for binary pipelines. |
| `--rm` | `docker run --rm alpine:3.22 echo done` | Remove the container after exit; named volumes remain separate. |
| `--name` | `docker run --name is218-once alpine:3.22 echo done` | Names must be unique among existing containers on that daemon. |
| `-p` / `--publish` | `-p 127.0.0.1:8080:80` | Host address, host port, container port; publishing does not reconfigure the application's listener. |
| `--mount` volume | `--mount type=volume,src=is218-qr-data,dst=/data` | Explicit storage syntax; a missing named volume can be created. |
| `-v` volume | `-v is218-qr-data:/data` | Short volume syntax; distinguish volume names from host paths. |
| `--mount` bind | `--mount "type=bind,src=$(pwd)/qr_codes,dst=/data"` | Create the host directory first; permissions must allow the container user to write. |
| `-v` bind | `-v "$(pwd)/qr_codes:/data"` | A missing source can become a directory, hiding a path typo. |
| Read-only mount | `--mount type=volume,src=is218-qr-data,dst=/data,readonly` | Useful for readers; a QR generator needs a writable destination. |
| `-e` / `--env` | `-e FILL_COLOR=black` | Set a runtime environment value; it is visible in container metadata. |
| `--env-file` | `--env-file .env` | Read environment values from an existing file; keep secrets out of Git. |
| `--entrypoint` | `docker run --rm --entrypoint python is218-qr:1.0 --version` | Replace the image entrypoint; the remaining argument is now for Python. |
| `--network` | `--network is218-lab-net` | The named network must exist. |
| `--user` | `--user 10001:10001` | Set process UID/GID; mounted filesystem permissions still apply. |
| `-w` / `--workdir` | `-w /app` | Set the process working directory. |
| `--memory` | `--memory 256m` | Set a memory limit; measure whether the workload fits. |
| `--cpus` | `--cpus 1` | Bound available CPU time, subject to platform support. |
| `--read-only` | `--read-only` | Make the root filesystem read-only; writable mounts can still be writable. |
| `--tmpfs` | `--tmpfs /tmp` | Supply temporary memory-backed storage; contents disappear when stopped. |
| `--restart` | `--restart on-failure` | Choose a restart policy; incompatible with `--rm`. Do not use it to conceal an application error. |
| `--init` | `--init` | Add a small init process to forward signals and reap child processes. |
| `--label` | `--label course=is218` | Attach metadata useful for finding your own resources. |

A real command combining several options is:

```bash
docker run --rm --name is218-qr-job --memory 256m --cpus 1 --mount type=volume,src=is218-qr-data,dst=/data -e FILL_COLOR=black is218-qr:1.0 --url https://www.njit.edu
```

This job writes output to the named volume and exits. `--rm` removes its container, not the named volume. See the [storage lab](../chapters/08-storage.md) before deleting generated data.

## Container lifecycle and observation

Here `is218-web` means your named Apache container. Commands requiring a running process will fail after it has stopped.

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker create --name is218-created alpine:3.22 echo ready` | Create a container without starting it | No application process is running yet. |
| `docker run --name is218-once alpine:3.22 echo done` | Create and start a new container | Repeating the same name requires removing or renaming the old one. |
| `docker ps` | List running containers | Short for `docker container ls`. |
| `docker ps -a` | Include stopped containers | An exited QR job can be a successful job. |
| `docker ps -a --filter name=is218-web` | Narrow a listing | Name filters can match substrings; inspect the results. |
| `docker start is218-created` | Start an existing stopped container | Uses its original configuration and command. |
| `docker start -a is218-created` | Start and attach to output | Does not rebuild the image or create a new container. |
| `docker stop --timeout 10 is218-web` | Request graceful shutdown | Docker eventually forces termination if the process does not exit. |
| `docker restart is218-web` | Stop and start the same container | Does not apply edited Compose or Dockerfile configuration. |
| `docker pause is218-web` | Suspend its processes | Connections can hang; this is not an application-consistent backup. |
| `docker unpause is218-web` | Resume suspended processes | The original processes continue. |
| `docker wait is218-once` | Wait for termination and print its exit code | Can block while a service continues running. |
| `docker attach is218-web` | Connect to the existing main process's streams | Does not open a new shell; input or signals can affect the application. |
| `docker exec is218-web httpd -v` | Run an additional command in a running container | The executable must be present inside the image. |
| `docker exec -it is218-web sh` | Open an additional interactive shell | Exiting that shell does not normally stop the main service. |
| `docker logs --tail 30 is218-web` | Read captured standard output/error | Log availability depends on the logging configuration. |
| `docker logs -f is218-web` | Follow new output | `Ctrl+C` stops following; the container continues. |
| `docker top is218-web` | List container processes | PID display details can differ by platform. |
| `docker stats --no-stream is218-web` | Take a resource snapshot | Live `docker stats` continues until interrupted. |
| `docker port is218-web` | Show published port mappings | An unexposed container port may have no host mapping. |
| `docker inspect is218-web` | Inspect container state and configuration | Environment values can include sensitive information. |
| `docker inspect --format '{{.State.ExitCode}}' is218-once` | Extract a completed process's exit code | Status must be interpreted alongside application output. |
| `docker diff is218-web` | Show writable-layer changes: added, changed, deleted | It does not list all changes inside mounted volumes. |
| `docker cp is218-web:/usr/local/apache2/htdocs/index.html ./apache-index.html` | Copy a container file to the host | Also works for stopped containers; not an automatic data-backup strategy. |
| `docker rename is218-created is218-stopped` | Change a container's name | Does not change its image or filesystem. |
| `docker update --cpus 1 is218-web` | Adjust a supported runtime resource setting | Not every create/run option can be changed this way. |
| `docker kill is218-web` | Force termination using SIGKILL by default | Prefer `stop` for a graceful shutdown. |
| `docker rm is218-stopped` | Remove a stopped container | Its writable-layer data disappears. |
| `docker rm -f is218-web` | Force-remove a specific container | Stops its process abruptly; use only when that is intended. |

### `attach`, `exec`, and foreground/background

`docker run` without `-d` starts a new container and attaches your client. `docker run -d` starts a new container and detaches. Neither changes whether Apache must remain in the foreground **inside** its container: its main process must remain alive.

`docker attach` reconnects to that main process's streams. `docker exec` starts another process in an already running container. To observe output without interactive control, prefer `docker logs -f`. In a container started with interactive terminal settings (`-it`), Docker's usual detach key sequence is `Ctrl+P`, then `Ctrl+Q`; `Ctrl+C` can instead send an interrupt to the application. Behavior also depends on terminal settings and signal handling.

## Snapshot a container with `commit`

Use this sequence with a container whose Apache document root is **not mounted**:

```bash
docker run -d --name is218-snapshot-source httpd:2.4-alpine
docker exec is218-snapshot-source sh -c 'printf "<h1>IS218</h1>\n" > /usr/local/apache2/htdocs/index.html'
docker diff is218-snapshot-source
docker commit is218-snapshot-source is218-apache:snapshot
docker stop is218-snapshot-source
docker rm is218-snapshot-source
docker run --rm --entrypoint cat is218-apache:snapshot /usr/local/apache2/htdocs/index.html
```

`docker commit` accepts running or stopped containers. By default it pauses a running container during the snapshot. The resulting image excludes bind-mounted and volume-mounted content and does not preserve process memory, published host ports, or the whole host environment. It can preserve accidental files and credentials in the writable layer. Use it to study snapshots, then express maintainable changes in a Dockerfile. See [images and registries](../chapters/05-images-registries.md) for the full exercise.

## Named volumes

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker volume ls` | List named and anonymous volumes | Compose normally prefixes volume names with its project name. |
| `docker volume create is218-qr-data` | Create a named volume | A name identifies reusable storage independently of one container. |
| `docker volume inspect is218-qr-data` | Inspect metadata | A Docker Desktop mountpoint is inside its Linux environment, not necessarily accessible as a host path. |
| `docker run --rm --mount type=volume,src=is218-qr-data,dst=/data,readonly alpine:3.22 ls -l /data` | Inspect files through a read-only mount | Reading the file successfully still does not prove it is a valid QR image. |
| `docker volume rm is218-qr-data` | Delete a specific unused volume | Permanently removes its data; stop users and verify your backup first. |

Volumes have no general `docker volume backup` command. Use an application-appropriate procedure, then perform a restore test. Copying live database files is not automatically a valid database backup.

## Networks

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker network ls` | List networks | Built-in and Compose-created networks may coexist. |
| `docker network create is218-lab-net` | Create a user-defined bridge network | Containers on the same network can discover one another by appropriate names/aliases. |
| `docker network inspect is218-lab-net` | Inspect endpoints and configuration | Container IP addresses can change after recreation. |
| `docker network connect is218-lab-net is218-web` | Connect an existing container | The application still needs to listen on an appropriate container interface. |
| `docker network disconnect is218-lab-net is218-web` | Disconnect an endpoint | Can interrupt active communication. |
| `docker network rm is218-lab-net` | Remove a specific unused network | Disconnect attached containers first. |

Containers communicating across a shared Docker network normally use the service/container name and **container port**, rather than the host-published port. `localhost` inside a container refers to that container itself.

## Compose: use the root `compose.yaml`

Run these commands from the repository root. The root services are `qr`, a one-shot generator, and `gallery`, an Apache reader of the shared volume. The gallery uses host loopback port 8080 by default. Its data remains when you run ordinary `down`.

| Command | Purpose and example | Caveat |
| --- | --- | --- |
| `docker compose version` | Verify the Compose subcommand | This book uses `docker compose`, not legacy `docker-compose`. |
| `docker compose config` | Render and validate the effective configuration | May display interpolated environment values; review before sharing. |
| `docker compose config --services` | List service names | Service names differ from generated container names. |
| `docker compose build qr` | Build the QR image | Building alone does not start the job. |
| `docker compose pull gallery` | Pull the Apache image | Pulling alone does not recreate its container. |
| `docker compose up --build -d` | Build as needed, create/recreate, and start the application | Follow with `ps -a` and logs to verify the one-shot job. |
| `docker compose up` | Start and attach to service output | `Ctrl+C` stops the attached application. |
| `docker compose ps` | List current service containers | Use `-a` to include the completed QR job. |
| `docker compose ps -a` | Include exited service containers | QR exit code `0` is expected after successful generation. |
| `docker compose logs --tail 30 qr` | Read one service's output | Useful after the one-shot process exits. |
| `docker compose logs -f gallery` | Follow the server logs | Interrupting log-following does not stop the service. |
| `docker compose run --rm qr --url https://www.njit.edu` | Start another one-off QR job | `run` does not publish service ports unless requested; it can start dependencies. |
| `docker compose exec gallery httpd -v` | Execute a command in the running gallery | Cannot `exec` into the already completed QR job. |
| `docker compose exec -T gallery httpd -v` | Disable Compose's default terminal allocation | Useful in scripts and CI. |
| `docker compose stop gallery` | Stop a service while keeping its container | Does not remove data or the network. |
| `docker compose start gallery` | Start a previously created service container | Does not apply configuration edits. |
| `docker compose restart gallery` | Restart an existing service | Use `up -d` to apply a changed Compose configuration. |
| `docker compose images` | List images used by the application | Images may be shared with other projects. |
| `docker compose ls` | List Compose projects | A project groups related resources. |
| `docker compose top gallery` | Show service processes | The server must be running. |
| `docker compose stats --no-stream gallery` | Show a resource snapshot | Availability depends on installed Compose version. |
| `docker compose port gallery 80` | Show the host address for container port 80 | Expect the configured loopback mapping. |
| `docker compose cp gallery:/usr/local/apache2/htdocs ./gallery-copy` | Copy gallery files to the host | The source directory is mounted data, separate from its image. |
| `docker compose down` | Remove project containers and project networks | Named volume data remains by default. |
| `docker compose down --volumes` | Also remove project-managed volumes | Destructive reset: use only after intentionally discarding or backing up the generated files. |

## Clean up deliberately

Inspect the current context and list resources before removing anything. A typical scoped Apache cleanup is:

```bash
docker context show
docker ps -a --filter name=is218-snapshot-source
docker image ls --filter reference='is218-apache:*'
```

Then stop/remove only the containers and tags you created. Remove `is218-apache:snapshot` with `docker image rm is218-apache:snapshot` when no container needs it. Delete exported archives or copied files separately from the host only when you no longer need them.

Prune commands act on **all eligible resources in the selected daemon**, which may include other courses or projects. This book does not use blanket prune as its default reset. In particular, volume removal can permanently destroy application data, and removing images does not replace a data backup.

## Official references

The authoritative option lists are the [Docker CLI reference](https://docs.docker.com/reference/cli/docker/), [container commands](https://docs.docker.com/reference/cli/docker/container/), [image commands](https://docs.docker.com/reference/cli/docker/image/), [volume commands](https://docs.docker.com/reference/cli/docker/volume/), [network commands](https://docs.docker.com/reference/cli/docker/network/), and [Compose reference](https://docs.docker.com/reference/cli/docker/compose/). For subtle behavior, see [`attach`](https://docs.docker.com/reference/cli/docker/container/attach/), [`commit`](https://docs.docker.com/reference/cli/docker/container/commit/), and [`save`](https://docs.docker.com/reference/cli/docker/image/save/).

[Contents](../index.md) · [Glossary](glossary.md)
