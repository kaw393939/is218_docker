# 4. Manage the container lifecycle

## Learning outcomes

You will distinguish creation, execution, stopping, and removal; inspect failures without guessing; run a diagnostic command inside a live container; and preserve useful evidence before cleanup.

## The lifecycle follows a process

A container has a configuration and a filesystem even when it is stopped. Its main process runs only while the container is running. A simplified lifecycle is:

![Container states: created, running, exited, restarted, and removed, with their Docker commands.](../assets/container-lifecycle.svg)

`docker run` combines creation and startup. It creates a **new** container each time. `docker start` starts an **existing** stopped container with its saved configuration. `docker restart` stops and starts that existing container. These commands do not rebuild images or apply new environment variables.

A stopped container still occupies disk space. Removing it deletes its writable layer and metadata. A mounted named volume has its own lifecycle and usually survives container removal.

## Create an observable process

Use a named container so that the commands below refer to one clear object:

```bash
docker run -d --name is218-clock alpine:3.22 sh -c 'while true; do date; sleep 5; done'
docker ps --filter name=is218-clock
```

The shell runs in the container and repeatedly prints the time. Its output goes to standard output, where Docker's logging system can collect it. Containerized applications should normally send operational logs to standard output and standard error rather than hiding them in an arbitrary file.

```bash
docker logs --tail 5 is218-clock
docker logs --follow is218-clock
```

Press `Ctrl+C` to stop **following the logs**. The container continues running. This is different from an attached interactive application, where `Ctrl+C` may send a signal to its process.

## Inspect before changing anything

```bash
docker inspect is218-clock
docker inspect --format '{{.State.Status}}' is218-clock
docker inspect --format '{{.State.ExitCode}}' is218-clock
docker top is218-clock
docker stats --no-stream is218-clock
```

`inspect` returns structured metadata. A format expression extracts a small part of that information. `top` lists container processes, while `stats` reports a resource snapshot. Exact process IDs, memory use, and timestamps differ between machines.

Inspection can reveal environment variables and other sensitive configuration. Use classroom values in exercises and review output before publishing screenshots or logs.

## `exec` starts an additional process

```bash
docker exec is218-clock cat /etc/os-release
docker exec -it is218-clock sh
```

`docker exec` runs a command in an already running container. It does not modify the image's startup command. If you open a shell, type `exit` to end that additional shell; the main clock process remains running.

Try creating a diagnostic file through `exec`, then copy it to your host:

```bash
docker exec is218-clock sh -c 'echo "diagnostic evidence" > /tmp/evidence.txt'
docker cp is218-clock:/tmp/evidence.txt ./is218-evidence.txt
```

`docker cp` can copy files between your host and a container, including a stopped container. It is useful for retrieving evidence, but a volume or bind mount is the normal solution for ongoing application data. Copying code into a live container also does not update the image; rebuilding remains the repeatable development workflow.

## PID 1 and shutdown

The container's main process is PID 1 in its process namespace. PID 1 has special responsibilities, including handling signals and reaping child processes. Shell wrappers can complicate signal forwarding, so application images commonly use the JSON-array, or exec, form of `ENTRYPOINT` and `CMD`.

`docker stop` requests a graceful shutdown using the configured stop signal, normally SIGTERM, then forcibly terminates the process if it does not exit within the allowed time. You can supply a timeout:

```bash
docker stop --timeout 5 is218-clock
docker inspect --format '{{.State.Status}} {{.State.ExitCode}}' is218-clock
```

Do not expect one universal exit code after stopping this shell-loop demonstration. The shell and its children may handle signals differently across images. For a real application, test that shutdown finishes safely and that incomplete work can be retried.

`docker kill` sends a signal, SIGKILL by default. It is appropriate when a process cannot stop normally, but it gives the application no opportunity to finish a write. Prefer graceful shutdown first.

## Investigate a failed container

Create an intentionally failing container:

```bash
docker run --name is218-failure alpine:3.22 sh -c 'echo "missing classroom configuration" >&2; exit 7'
docker ps -a --filter name=is218-failure
docker logs is218-failure
docker inspect --format '{{.State.ExitCode}}' is218-failure
```

The Docker command returns a nonzero status, and inspection should show exit code `7`. The message is on standard error and is available through `docker logs`. Keeping this container without `--rm` allows investigation after it exits.

An exit code of `0` normally means the process completed successfully. It does not prove that its output is correct. A QR image that cannot be scanned might still have been written successfully; application-level validation remains necessary.

You cannot use `docker exec` on a stopped container. Read logs, inspect configuration, copy files, or run a new diagnostic container from the image. Do not repeatedly restart a failing process without first reading what it reports.

## Exercise: collect evidence, then clean up

Restart the clock, wait for new output, then record its status, one log line, and one resource snapshot. Stop it and verify that `docker exec` no longer works. Copy `/tmp/evidence.txt` again from the stopped container and explain why that operation still succeeds.

**Expected observation:** Restarting preserves the same container and writable layer. Running another new Alpine container would create a different writable layer. The deliberately failing container preserves exit code `7` until it is restarted or removed.

**Cleanup:**

```bash
docker stop --timeout 5 is218-clock
docker rm is218-clock is218-failure
rm is218-evidence.txt
```

If the clock is already stopped, Docker may simply report its name again. Remove only resources you recognize. Commands such as `docker container prune` operate across all stopped containers in the selected daemon and are inappropriate as an unexplained classroom reset.

## Review questions

1. Which command creates a new container: `run` or `start`?
2. Why can you read logs after the main process exits?
3. Why does an interactive `exec` shell not become the container's main process?
4. Why should an application handle SIGTERM?
5. What evidence would you collect before removing a failed container?

## Further reading

See the official references for [`exec`](https://docs.docker.com/reference/cli/docker/container/exec/), [`stop`](https://docs.docker.com/reference/cli/docker/container/stop/), and [`inspect`](https://docs.docker.com/reference/cli/docker/inspect/).

[Contents](../index.md) · [Previous: first containers](03-first-containers.md) · [Next: images and registries](05-images-registries.md)
