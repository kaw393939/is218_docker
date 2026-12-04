# 3. Run your first containers

## Learning outcomes

You will read the structure of a `docker run` command, run both short-lived and long-running applications, open a shell inside a container, and publish a web service on a local-only host port.

## Read the command before running it

The general pattern is:

```text
docker run [Docker options] IMAGE [application command or arguments]
```

Options before the image configure the container. Words after the image supply the command or arguments passed into the image's startup configuration. Their meaning depends on the image's `ENTRYPOINT` and `CMD`, which [Chapter 6](06-dockerfiles.md) explains.

```bash
docker run --rm alpine:3.22 echo "Hello from a container"
```

Docker looks for `alpine:3.22` locally and downloads it if necessary. It creates a container, starts `echo` inside that container, prints the message, and removes the container when the command finishes. Alpine is a small Linux distribution; its image supplies basic user-space programs.

A container's lifetime follows its main process. `echo` finishes almost immediately, so this container finishes immediately. Docker has not failed. The container performed the task you requested.

| Part | Meaning |
| --- | --- |
| `docker run` | Create and start a new container |
| `--rm` | Remove that container when it exits |
| `alpine:3.22` | Image repository and version tag |
| `echo` | Command to run inside the container |
| `"Hello from a container"` | Argument passed to `echo` |

The image remains in your local image store after the container is removed. Images and containers are different resources.

## A useful application need not be a server

The QR generator in this repository takes an input URL and creates a PNG file. It then exits. It is a **batch job**, like a report generator or an image conversion command.

A web server behaves differently. It listens for requests, so its main process stays running until it is stopped. Choose the container's behavior according to the application, rather than adding an endless loop merely to keep every container alive.

Repeat this command twice:

```bash
docker run --rm alpine:3.22 hostname
```

You should see a container hostname each time, usually different. Each `run` creates a new container even though both executions use the same cached image.

## Interactive work with `-i` and `-t`

For a temporary shell:

```bash
docker run --rm -it alpine:3.22 sh
```

`-i` keeps standard input open. `-t` allocates a terminal interface. Together, they make an interactive shell convenient. They are separate options: automated pipelines often need `-i` without a terminal.

Inside the container, try:

```sh
cat /etc/os-release
pwd
ls /
echo "temporary note" > /tmp/note.txt
cat /tmp/note.txt
exit
```

The container's filesystem is its own view. Its `/tmp/note.txt` is not your host's `/tmp/note.txt`. Because this container used `--rm`, its writable layer disappears when you exit. Starting another container from the same image will not recover the note.

Alpine supplies `sh`; it does not include every tool you have on your laptop. Do not assume `bash`, `curl`, or a package manager is present in every image. A small image can be entirely appropriate without an interactive shell.

## Run a local web server

Apache HTTP Server's image is named `httpd`. First experience an attached foreground service:

```bash
docker run --rm --name is218-web-foreground -p 127.0.0.1:8082:80 httpd:2.4-alpine
```

The terminal remains occupied because you are attached to the server's output. Open `http://localhost:8082` in a browser. Press `Ctrl+C` in the original terminal to stop the foreground server; `--rm` removes its container. “Foreground” here describes how Docker attaches the terminal; the image's startup command keeps Apache running as the container's main process.

Now run Apache in detached mode. First check that another class exercise is not already using port 8080:

```bash
docker run -d --name is218-web -p 127.0.0.1:8080:80 httpd:2.4-alpine
docker ps
docker port is218-web
```

`-d` starts the container in detached mode and returns control to your terminal. `--name` supplies a readable container name. The port mapping has three parts:

```text
127.0.0.1 : 8080 : 80
host address : host port : container port
```

Open [http://localhost:8080](http://localhost:8080) in your browser. You should see the Apache “It works!” page. If `curl` is available on your host, you can also use:

```bash
curl http://localhost:8080
```

The host listens on loopback port 8080 and forwards requests to port 80 in the container. Specifying `127.0.0.1` keeps this classroom service local to the host in normal Docker configurations. A mapping such as `-p 8080:80` normally publishes on all host interfaces and may expose the service to other machines.

`EXPOSE` in an image documents a port; it does not publish that port. Publishing requires a run option or Compose configuration.

## Observe and stop the service

```bash
docker logs --tail 20 is218-web
docker stop is218-web
docker ps
docker ps -a
```

After stopping Apache httpd, it disappears from the running-container list but remains in the all-container list. This time you did not use `--rm`, so Docker keeps the stopped container until you explicitly remove it.

```bash
docker start is218-web
```

The same container resumes with its original configuration. `docker start` does not create a new container and does not accept a replacement port mapping. To change the mapping, remove and recreate the container using the desired `docker run` options.

## Common run options

These options belong before the image name. Later chapters put configuration, storage, and security options into practice.

| Option | Purpose |
| --- | --- |
| `--name NAME` | Give the container a readable, unique name |
| `--rm` | Remove the container automatically when it exits |
| `-d` | Detach the client from the running container |
| `-i`, `-t` | Keep input open; allocate a terminal |
| `-p HOST_IP:HOST_PORT:CONTAINER_PORT` | Publish a container port |
| `-e KEY=value`, `--env-file FILE` | Supply environment variables |
| `--mount ...`, `-v ...` | Attach storage; `--mount` is more explicit |
| `--network NAME` | Connect to a chosen network |
| `-w PATH`, `--user UID:GID` | Choose a working directory or process user |
| `--entrypoint COMMAND` | Replace the image's entrypoint |
| `--restart on-failure` | Restart a failed process according to policy |
| `--memory 256m`, `--cpus 1` | Set resource limits |
| `--read-only` | Make the container's root filesystem read-only |

Do not combine `--rm` with a restart policy. A command-line tool normally runs once, while a service might use a restart policy. Resource limits and read-only filesystems require choices suited to the actual application.

## Exercise: change one thing and predict the result

1. Stop and remove the named Apache container using the cleanup commands below.
2. Run it again with host port `8081` and container port `80`.
3. Open `http://localhost:8081`.
4. Explain why changing the container port to `8081` would not make Apache httpd listen there automatically.
5. Run a one-shot Alpine command that prints your name, then identify whether it should appear in `docker ps`.

**Expected observation:** The browser reaches Apache httpd through the host port you chose. The application still listens on port 80 inside its container. The one-shot command exits after printing its output.

**Cleanup:** Remove only the container created by this exercise:

```bash
docker stop is218-web
docker rm is218-web
```

If the name is already in use when you repeat the exercise, inspect it with `docker ps -a --filter name=is218-web` before deciding whether it is safe to remove.

## Review questions

1. What is the difference between an image option and an application argument?
2. Why does `docker run alpine:3.22 echo hello` exit?
3. What do `-i`, `-t`, and `-d` each do?
4. Which port does your browser contact in `127.0.0.1:8080:80`?
5. Why does stopping a container differ from removing it?

## Further reading

Consult Docker's [running containers guide](https://docs.docker.com/engine/containers/run/) and [port publishing documentation](https://docs.docker.com/engine/network/port-publishing/).

[Contents](../index.md) · [Previous: setup](02-setup.md) · [Next: lifecycle](04-container-lifecycle.md)
