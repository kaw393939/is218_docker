# 14. Troubleshooting with evidence

## Learning outcomes

You will locate a failure at the correct layer, distinguish normal completion from a crash, investigate common Docker problems, and clean up only resources you intend to remove.

## Diagnose one boundary at a time

“Docker is broken” can describe many unrelated problems. The client may not reach the daemon, a build may fail to install a dependency, the application may reject an argument, or a browser may use the wrong port. Begin with a precise observation: which command failed, what was its exit status, and what output appeared?

Record the working directory, operating system, selected Docker context, and relevant version information. Compare the actual command with the book, including flags before the image name and application arguments after it. Change one thing at a time and predict its effect. Otherwise, you may get a working result without learning what was wrong.

Use this sequence before changing configuration:

```sh
docker version
docker context show
docker info
docker compose version
docker compose config
docker compose ps -a
```

Run the Compose commands from the repository root. `docker compose config` renders the configuration after interpolation and merging; it does not start the application. It can reveal sensitive environment values in other projects, so review it before sharing the output publicly.

## The client cannot reach the daemon

If `docker version` prints client information followed by a connection error, Docker's CLI is installed but cannot reach the selected server. On a Docker Desktop machine, start Desktop and wait for its Engine to become ready. On a Linux Engine installation, inspect the service through the distribution's documented service manager. Check `docker context ls` for an accidentally selected remote or unavailable context.

On Linux, a permission-denied error for the Docker socket differs from a stopped daemon. Follow the installation's documented user-access or rootless configuration. Do not make the socket world-writable, and recognize that access to a rootful Docker daemon is highly privileged. In WSL, also check Docker Desktop's integration for the Linux distribution you are actually using.

## The container exited

`docker ps` shows running containers. Add `-a` when investigating an application that has already stopped. For the course Compose application:

```sh
docker compose ps -a
docker compose logs --tail 100 qr
docker compose logs --tail 100 gallery
```

The QR job is supposed to exit with status 0 after writing a PNG. The gallery is a long-running HTTP server. A stopped QR job is therefore not equivalent to a stopped gallery. Detached mode does not convert a batch program into a server; it only changes how the client attaches to the process.

For a standalone container retained for investigation, replace the name below with its actual name:

```sh
docker inspect CONTAINER_NAME --format '{{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} error={{.State.Error}}'
docker logs --tail 100 CONTAINER_NAME
```

Common clues include application status 0 for successful completion, a nonzero application status for a reported error, Docker CLI status 125 for a failure to run the container, and 126 or 127 for command execution problems. A status such as 137 can result from a forceful kill; inspect `OOMKilled` and other evidence before calling it an out-of-memory problem.

If you used `--rm`, Docker removes the exited container and its inspectable state. For a difficult failure, repeat the command without `--rm`, give the container a distinctive name, inspect it, and then remove it after collecting the evidence. `docker exec` requires a running container, while `docker cp` can retrieve files from a stopped container that still exists.

## The image builds, but the application fails

Read the first meaningful error, not only the final summary. A package download failure differs from a Python syntax error or a missing file. Confirm the build context—the final `.` in a typical build command—and whether `.dockerignore` excludes a required file. File names can behave differently on case-sensitive Linux filesystems than on a typical macOS working directory.

Rebuild after changing files copied into an image:

```sh
docker build -t is218-qr:1.0 .
```

Restarting a container does not rebuild its image. In Compose, use `docker compose up --build` when the source or Dockerfile has changed. A bind mount can hide a file copied into the image, so inspect mounts before concluding that `COPY` failed.

Use `--no-cache` only when the evidence calls for it. It repeats build steps but does not by itself force a newer base image; `--pull` requests checking the base-image reference. Neither option repairs an incorrect Dockerfile. Native-package failures or `exec format error` can indicate an architecture mismatch; compare the image's `Os` and `Architecture` with your intended environment and review Chapter 13.

## The QR image is missing or unwritable

First read the path in the application log. Is it `/data/name.png`, and did the container mount the directory you expected? Inspect the mount and the volume separately. A normal `--rm` run with no mount loses its output when the container is removed; that is the storage model from Chapter 8 working as designed.

A read-only mount intentionally rejects writes. A bind-mounted Linux directory may belong to a different numeric UID than the application user. Inspect identity and ownership instead of recursively changing permissions:

```sh
docker run --rm --entrypoint id is218-qr:1.0
docker volume ls
docker compose config --volumes
```

For an existing volume, use a narrowly scoped helper mount to list its contents as shown in Chapter 8. Check whether you are using the correct Compose project name; running the same configuration under another project name can create a different volume and make the old data appear missing.

## The browser cannot connect

Distinguish three outcomes. Connection refused often means no process accepts that address and port. A timeout suggests a different class of reachability or response problem. An HTTP response such as 403 or 404 proves that an HTTP server answered, although it may be the wrong server or requested path.

Check `docker compose ps`, gallery logs, and the rendered port mapping. The course gallery uses `http://localhost:8080`; container peers use `gallery:80` on their shared network. If the host port is already allocated, stop only the conflicting service you own or select a different host port. Changing a host port does not require changing the internal HTTP port.

Inside a container, `localhost` normally points back to that same container. Use a service name for another Compose service. If a name fails, check common network membership with `docker network inspect`. A DNS name resolving successfully does not guarantee that the destination application is ready or that its credentials are correct.

## Disk usage and cleanup

Start by measuring:

```sh
docker system df
docker ps -a
docker image ls
docker volume ls
```

Remove specific stopped containers or unused image tags when you understand what they contain. `docker container prune` removes all stopped containers on the selected Engine; those may include another course's work. `docker image prune` without `-a` targets dangling images, while `-a` broadens it to unused images. Build cache removal affects future build speed. Read the prompt and scope before approving a prune command.

For this Compose project, ordinary cleanup is:

```sh
docker compose down
```

This retains named-volume data. **Adding `-v` deletes the project's declared named volumes and attached anonymous volumes.** Avoid broad `docker system prune` recipes as a first response to a missing file or failed build. A backup is useful only if it covers the right data and can be restored.

## Practice and review

Choose two controlled failures: request the wrong host port, omit the output mount, or pass an invalid URL. Predict each symptom, reproduce it, and write a short incident note with the failing command, observed output, root cause, repair, and verification. Do not create failures by deleting persistent data you want to keep.

1. Why can a successful batch container appear only in `docker ps -a`?
2. What useful evidence disappears after a run with `--rm`?
3. Why does an HTTP 404 suggest a different investigation from connection refused?
4. Why can changing a Compose project name appear to lose a volume's files?
5. What should you inspect before using any prune command?

Further reading: [running containers](https://docs.docker.com/engine/containers/run/), [Docker contexts](https://docs.docker.com/engine/manage-resources/contexts/), [Compose CLI](https://docs.docker.com/reference/cli/docker/compose/), and [pruning unused data](https://docs.docker.com/engine/manage-resources/pruning/).

[Contents](../index.md)
