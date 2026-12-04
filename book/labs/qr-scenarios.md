# QR demo: where did my file go?

**Prerequisites:** Chapters 1–8, a running Docker engine, and this repository as your working directory. Allow 60–90 minutes. Use Bash, Zsh, or WSL. Start with unique resource names or remove only leftovers from an earlier attempt at this lab.

The QR generator is a short-lived process. It writes a PNG, reports its path, and exits. This makes it an excellent way to separate the lifetime of a process, a container, an image, and a storage volume.

```bash
docker build -t is218-qr:1.0 .
```

## Predict the results

Before running anything, fill in your predictions. Then replace them with observations.

| Scenario | Process stops | Container removed | Replacement sees file? |
| --- | --- | --- | --- |
| File in container writable layer | File retained | Layer deleted | No |
| File copied to host with `cp` | Host copy retained | Host copy retained | Only if explicitly mounted/copied back |
| File on a bind mount | Host file retained | Host file retained | Yes, with same host path mounted |
| File on a named volume | Volume retained | Volume retained | Yes, with same volume mounted |
| File in a `--rm` container layer | Container auto-removed on exit | Layer deleted | No |

“Ephemeral” does not mean “deleted whenever the process stops.” The container's writable layer remains until the container is removed. A new container starts with its own layer and does not inherit another container's changes.

## Scenario A: a finished container retains its file

```bash
docker run --name is218-qr-layer is218-qr:1.0 --url https://www.njit.edu --output /data/layer.png
docker ps
docker ps -a --filter name=is218-qr-layer
docker inspect is218-qr-layer --format '{{.State.Status}} {{.State.ExitCode}}'
docker cp is218-qr-layer:/data/layer.png ./layer.png
```

Expected: `exited 0`, with a PNG you can open on the host. It is absent from the running-container list because its process finished. `docker cp` works on stopped containers. `docker exec is218-qr-layer ...` would fail because there is no running main process.

```bash
docker start -a is218-qr-layer
docker cp is218-qr-layer:/data/layer.png ./layer-after-start.png
```

`start` runs the same container with its existing configuration. Here it runs the generator again and overwrites the explicit path. The directory was not erased by stopping. `start` cannot replace the URL with new `run` arguments.

## Scenario B: replacement means a fresh writable layer

```bash
docker rm is218-qr-layer
docker run --rm --entrypoint python is218-qr:1.0 -c 'from pathlib import Path; print(Path("/data/layer.png").exists())'
```

Expected: `False`. This is a new container from the original image. The image never contained `layer.png`; the previous container generated it at runtime. Your host copies still exist because they are separate copies.

## Scenario C: automatic removal can hide your result

```bash
docker run --rm --name is218-qr-auto is218-qr:1.0 --output /data/auto.png
docker container inspect is218-qr-auto
```

The second command intentionally fails with “No such container” after the successful first command. The program generated the file, then Docker removed the container and its writable layer. `--rm` is useful for disposable jobs only when needed output is externalized first. Do not use `-d` as a persistence mechanism; detachment changes terminal attachment, not storage lifetime.

## Scenario D: bind mount output into a host folder

```bash
mkdir -p lab-output
docker run --rm --user "$(id -u):$(id -g)" --mount "type=bind,src=$(pwd)/lab-output,dst=/data" is218-qr:1.0 --url https://www.python.org --output /data/bind.png
ls lab-output
```

Expected: `bind.png` exists even though the container was removed. On Linux, the explicit user matches your host UID/GID so files are written with your ownership rather than requiring a world-writable directory. This assumes your current host user can write `lab-output`. Docker Desktop may translate permissions differently; inspect the actual result.

`$(pwd)` and `$(id ...)` are shell substitutions. Use WSL for this command on Windows. In native PowerShell, resolve the host folder with `(Get-Location).Path` and follow Chapter 2's mount guidance; the Unix `id` command is not a PowerShell builtin.

## Scenario E: a named volume survives its writer

```bash
docker volume create is218-qr-lab-data
docker run --rm --mount type=volume,src=is218-qr-lab-data,dst=/data is218-qr:1.0 --url https://docs.docker.com --output /data/volume.png
docker run --rm --mount type=volume,src=is218-qr-lab-data,dst=/data --entrypoint python is218-qr:1.0 -c 'from pathlib import Path; p=Path("/data/volume.png"); print(p.exists(), p.read_bytes()[:8])'
```

Expected: `True` and the PNG signature beginning with `\x89PNG`. These are two separate containers sharing one volume. The fresh empty volume is initialized from the QR image's prepared `/data` directory, preserving its non-root write permissions. A previously populated volume can have different ownership; do not assume recreating a container repairs it.

Display the same file using Apache:

```bash
docker run -d --name is218-qr-volume-web -p 127.0.0.1:8085:80 --mount type=volume,src=is218-qr-lab-data,dst=/usr/local/apache2/htdocs,readonly,volume-nocopy httpd:2.4-alpine
```

Open `http://localhost:8085/volume.png`. The directory paths differ between images, but the mounted storage is shared. Apache receives a read-only mount because its job is to serve, not modify, the output. This PNG is mounted data and will not be captured by `docker commit`.

## Evidence and cleanup

Submit the completed prediction table, the status from Scenario A, the `False` from B, the expected inspection failure from C, the host file from D, and the PNG signature plus browser response from E. Explain why the copied host files still exist after the first container is gone.

```bash
docker stop is218-qr-volume-web
docker rm is218-qr-volume-web
docker volume inspect is218-qr-lab-data
```

After recording your evidence, this next command **permanently deletes this lab's volume and QR file**:

```bash
docker volume rm is218-qr-lab-data
```

Host files in `lab-output`, `layer.png`, and `layer-after-start.png` remain until you delete them yourself. Avoid global prune commands; other courses may use the same Docker engine.

[Lab sequence](index.md) · [Storage chapter](../chapters/08-storage.md) · [Contents](../index.md)
