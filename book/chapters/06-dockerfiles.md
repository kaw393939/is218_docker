# 6. Building images with Dockerfiles

## Learning goals

By the end of this chapter, you can describe a build context, explain the instructions in the QR Dockerfile, distinguish build-time commands from startup commands, and rebuild an application after a source change.

## A recipe for a filesystem and a default process

A Dockerfile records how to assemble an image. A build reads the Dockerfile and files from a build context, executes its build steps, and produces an image. Running that image creates a separate writable container layer and starts its configured process. Building does not start your finished application as a permanent service.

From the repository root:

```bash
docker build -t is218-qr:1.0 .
docker image ls is218-qr
docker image history is218-qr:1.0
```

The final dot selects the current directory as the context. `-t` gives the resulting image a repository name and tag. Docker needs access to files you `COPY`; a Dockerfile cannot use `COPY ../private-file /app/` to escape the context. A `.dockerignore` file excludes unnecessary files before they become build inputs. Git ignores and Docker ignores solve different problems: `.gitignore` alone does not protect a secret from an image build.

## Read the QR Dockerfile

Open the root `Dockerfile` in your editor. Its important steps follow this pattern:

```dockerfile
FROM python:3.12-alpine
WORKDIR /app
COPY requirements.txt .
RUN apk upgrade --no-cache && pip install --no-cache-dir -r requirements.txt
COPY main.py .
# The actual file also creates a non-root user and writable /data directory.
USER appuser
ENTRYPOINT ["python", "main.py"]
CMD ["--url", "https://www.njit.edu"]
```

This extract explains the structure; use the repository's complete file when building. `FROM` supplies Python and its Linux user-space dependencies. The Alpine variant uses musl rather than glibc, so native-library compatibility must be tested; this project's Pillow wheel works on the tested platforms. `WORKDIR` sets the directory for subsequent instructions and startup. `COPY` transfers selected context files. `RUN` executes while building; here it updates Alpine packages and installs dependencies. `USER` establishes the default runtime identity. `ENTRYPOINT` and `CMD` configure what a future container does.

These instructions are not equivalent to running a terminal script line by line at every startup. A successfully cached dependency installation can be reused by later builds. Runtime settings can differ between containers created from the same image.

## ENTRYPOINT and CMD together

The QR image fixes the executable while supplying replaceable default arguments. The JSON-array form avoids wrapping the application in a shell.

```bash
docker run --rm is218-qr:1.0
docker run --rm is218-qr:1.0 --url https://www.python.org
docker run --rm --entrypoint python is218-qr:1.0 --version
```

The first command uses the default URL. The second replaces `CMD` with your arguments, which Docker appends to the entrypoint. The third replaces the entrypoint as well and prints Python's version. Writing `docker run is218-qr:1.0 sh` would pass `sh` to the QR parser; it does not automatically open a shell.

Compare that with an image whose only startup instruction is `CMD ["httpd-foreground"]`. Additional arguments after its image name replace the entire default command. When inspecting an unfamiliar image, check both fields:

```bash
docker image inspect is218-qr:1.0 --format '{{json .Config.Entrypoint}} {{json .Config.Cmd}}'
```

## Cache and dependency order

Copy requirements before application code. If you change only `main.py`, Docker can reuse the earlier dependency step. If you copy the entire project before installing requirements, every unrelated file change may invalidate that work. Cache is an optimization, not evidence that dependencies are current.

```bash
docker build --pull -t is218-qr:1.1 .
docker build --no-cache -t is218-qr:clean .
```

`--pull` checks for an updated base image. `--no-cache` reruns build steps but is not a substitute for `--pull`. Pinned Python dependency versions narrow variation; full release reproducibility also requires controlling transitive dependencies, base digests, build inputs, and platform. Rebuild when you need updated packages; changing a file on your host does not change an already-built image.

## From a live edit to a repeatable Apache image

`docker commit` preserves a container snapshot. A Dockerfile explains how to recreate it. The book's Apache example is deliberately small:

```dockerfile
FROM httpd:2.4-alpine
RUN apk upgrade --no-cache
COPY index.html /usr/local/apache2/htdocs/index.html
```

The package update addresses known vulnerabilities in the base at build time; the pipeline scan verifies the resulting image. Rebuild regularly because new findings and fixes appear over time. Build and run it from the repository root:

```bash
docker build -t is218-httpd:1.0 examples/httpd
docker run -d --name is218-built-web -p 127.0.0.1:8084:80 is218-httpd:1.0
```

Open `http://localhost:8084`. The page is part of the image, so every new container gets the same initial content. An `EXPOSE 80` instruction, if present, would document the port; publishing still needs `-p`.

## Exercise: explain a rebuild

Change the example page, rebuild as `is218-httpd:1.1`, and run a replacement container. Record which steps were cached and why the old running container did not update itself. Restore the source page afterward if you are only experimenting.

Cleanup:

```bash
docker stop is218-built-web
docker rm is218-built-web
docker image rm is218-httpd:1.0
```

## Review

1. What does the dot in `docker build .` select?
2. Why install dependencies before copying frequently edited source?
3. How does overriding `CMD` differ from overriding `ENTRYPOINT`?
4. Why does a live container modification need a Dockerfile to become a maintainable build?

References: [Dockerfile instructions](https://docs.docker.com/reference/dockerfile/), [build contexts](https://docs.docker.com/build/concepts/context/), [cache invalidation](https://docs.docker.com/build/cache/invalidation/).

[Contents](../index.md) · [Next: Configuration](07-configuration.md)
