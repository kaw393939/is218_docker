# Apache httpd: run, execute, modify, commit, rebuild

**Prerequisites:** Chapters 3–6 and 9. Allow 60–90 minutes. Commands use Bash, Zsh, or WSL and the repository root. You will need two terminal windows for the foreground demonstration.

Apache HTTP Server listens for HTTP requests and keeps running. Contrast this with the QR generator, which finishes a task and exits. Both are normal container workloads. Docker keeps a container running while its main process runs; the process's purpose determines whether that is seconds or days.

## 1. Foreground execution

In terminal A:

```bash
docker pull httpd:2.4-alpine
docker run --name is218-web-fg -p 127.0.0.1:8082:80 httpd:2.4-alpine
```

The terminal remains attached and does not return to a prompt while the server runs. Open `http://localhost:8082` in a browser. The default page should load, and request logs should appear in terminal A.

In terminal B:

```bash
docker ps
docker port is218-web-fg
docker stop is218-web-fg
docker ps -a --filter name=is218-web-fg
```

Terminal A returns to its prompt when Apache stops. Stopping is different from detaching. `docker start is218-web-fg` starts the same container detached by default; `docker start -a is218-web-fg` starts it and attaches. Try one of those, stop it from terminal B, then remove it:

```bash
docker rm is218-web-fg
```

`-i` keeps standard input open; `-t` allocates a terminal. Neither is required merely to run a web server in the foreground. With an attached interactive TTY, the default detach sequence is Ctrl-P followed by Ctrl-Q. `docker attach` reconnects to the main process; `docker exec` starts an additional process. Prefer `exec` for a separate diagnostic shell.

## 2. Background execution and management

```bash
docker run -d --name is218-web-bg -p 127.0.0.1:8082:80 httpd:2.4-alpine
docker ps --filter name=is218-web-bg
docker logs --tail 20 is218-web-bg
docker top is218-web-bg
docker stats --no-stream is218-web-bg
docker inspect is218-web-bg --format '{{.State.Status}}'
```

`-d` returns a container ID and releases your terminal. The process and port still run. Browse the page, then `docker logs -f is218-web-bg`. Ctrl-C ends the log follower while leaving the container running. Confirm with `docker ps`.

## 3. Execute commands and change a page

```bash
docker exec is218-web-bg httpd -t
docker exec is218-web-bg cat /usr/local/apache2/htdocs/index.html
docker exec is218-web-bg sh -c 'printf "<h1>IS218 live edit</h1>\n" > /usr/local/apache2/htdocs/index.html'
docker diff is218-web-bg
```

Refresh the browser. The page changed because you wrote to the server's document root. `sh -c` lets the shell inside the container interpret redirection; without it, a host shell might redirect to a host path instead. `docker diff` reports changes in the container filesystem, using `A`, `C`, and `D` for added, changed, and deleted paths.

Open an interactive shell:

```bash
docker exec -it is218-web-bg sh
```

Inside it, run `pwd`, `ls /usr/local/apache2/htdocs`, then `exit`. Exiting this extra shell does not stop Apache's main process. This minimal Alpine image includes `sh`; it may not include Bash or your preferred editor. Editing through a command is sufficient for the experiment.

Use `docker stop is218-web-bg`, then `docker start is218-web-bg`. The live edit remains in the same container. `docker restart` also preserves it. A new container from the original `httpd` image would start with the original page.

## 4. Capture a snapshot with commit

```bash
docker commit --message "IS218 live Apache page" is218-web-bg is218-httpd:snapshot
docker image ls is218-httpd
docker image history is218-httpd:snapshot
docker stop is218-web-bg
docker rm is218-web-bg
docker run -d --name is218-web-snapshot -p 127.0.0.1:8082:80 is218-httpd:snapshot
```

Refresh the browser. The live edit is now the initial page in a new container because it was captured in an image. A commit does not capture running memory, external databases, or mounted volume contents. Published host ports are container settings; you supplied `-p` again. Docker can commit a stopped container too, and normally pauses a running one while taking its snapshot.

This example deliberately edits an **unmounted** path. A committed QR gallery would not capture its volume's PNG files. Never use commit as a volume-backup strategy. Also inspect a snapshot before distributing it: filesystem changes and configuration can contain credentials or other unwanted material.

## 5. Record the change as a Dockerfile

The repository contains `examples/httpd/index.html` and a short Dockerfile that updates Alpine packages and copies the page into the document root. The pipeline scans this resulting custom image; an unchanged upstream tag can have different vulnerability findings.

```bash
docker build -t is218-httpd:1.0 examples/httpd
docker run -d --name is218-web-built -p 127.0.0.1:8084:80 is218-httpd:1.0
docker image inspect is218-httpd:1.0 --format '{{.Id}}'
```

Open `http://localhost:8084`. Edit the source HTML, rebuild under a new tag, and create a replacement container to demonstrate the change. A Dockerfile plus source files lets a reviewer explain and repeat the build. A snapshot is useful for this experiment but does not explain all the manual steps that produced it.

## 6. Optional: serve host files without rebuilding

```bash
docker run -d --name is218-web-bind -p 127.0.0.1:8086:80 --mount "type=bind,src=$(pwd)/examples/httpd,dst=/usr/local/apache2/htdocs,readonly" httpd:2.4-alpine
```

Open `http://localhost:8086`. Edits to host `index.html` appear on refresh. This broad teaching mount also makes the example Dockerfile readable through Apache; a real site should mount a dedicated public-content directory that contains only intended public files. A mount hides the image's existing files at that destination. Committing this container will not package the mounted HTML.

## Deliverables and cleanup

Submit foreground and detached observations, a separate `exec` shell, a live page modification, `diff` output, a recreated snapshot page, and the Dockerfile-built page. Explain which changes survive stop/start, removal, and image recreation.

```bash
docker stop is218-web-snapshot is218-web-built
docker rm is218-web-snapshot is218-web-built
docker image rm is218-httpd:snapshot is218-httpd:1.0
```

If you ran the optional bind example, stop and remove `is218-web-bind` too. Remove only image tags you created for this lab; an image still used by a container cannot normally be removed. Restore source edits before moving to the next lab if you do not want to keep them.

[Lab sequence](index.md) · [Image chapter](../chapters/05-images-registries.md) · [Contents](../index.md)
