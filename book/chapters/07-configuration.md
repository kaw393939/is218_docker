# 7. Configuring an application

## Learning goals

Use command-line arguments and environment variables, distinguish build-time inputs from runtime settings, explain Compose interpolation, and avoid storing credentials inside an image.

## One image, several scenarios

The QR generator accepts a URL and output path through its command line. It reads `QR_CODE_DIR`, `FILL_COLOR`, and `BACK_COLOR` from its process environment. In the image, the output directory defaults to `/data`; direct host Python defaults to `qr_codes`. The default foreground color is black and background is white, making the generated code easy to scan.

```bash
docker run --name is218-color -e FILL_COLOR=navy -e BACK_COLOR=white is218-qr:1.0 --url https://www.njit.edu --output /data/navy.png
docker cp is218-color:/data/navy.png ./navy.png
docker rm is218-color
```

You changed behavior without rebuilding the image. The output path is inside the container until copied out or mounted. An explicit output filename replaces a previous file at that path; omitting it produces a unique filename. Avoid encoding private credentials in a QR demonstration: the resulting image is designed to be read.

## Files and variables are different mechanisms

A file named `.env` does not automatically become every process's environment. The application reads variables already supplied to it. Docker's `--env-file` reads key/value entries and passes them into the container:

```text
FILL_COLOR=navy
BACK_COLOR=white
```

Save those two lines as `qr-demo.env` in your working directory, then:

```bash
docker run --rm --env-file qr-demo.env is218-qr:1.0 --url https://www.python.org
```

This output disappears with the automatically removed container. The purpose here is configuration, not retention; use the storage lab to preserve the PNG. Remove `qr-demo.env` when done. Keep Docker env files simple `KEY=value` entries; they are not general shell scripts.

Use `-e NAME=value` for an explicit setting. `-e NAME` asks Docker to pass the corresponding variable from the client environment, if defined. That second form can be harder to reproduce because it depends on the invoking shell.

## Compose interpolation versus container environment

Compose can substitute values into its YAML before starting services. For example:

```yaml
environment:
  FILL_COLOR: ${FILL_COLOR:-black}
```

Here, Compose resolves `${FILL_COLOR:-black}` from its interpolation inputs, then passes the result as the service's runtime variable. An entry in the root `.env` can influence interpolation, but only entries connected through `environment` or `env_file` reach a container. This book's root configuration wires the relevant color settings explicitly.

```bash
docker compose config
FILL_COLOR=navy docker compose run --rm qr --url https://www.python.org
```

The inline assignment is Bash/Zsh syntax. In PowerShell, set `$env:FILL_COLOR = 'navy'`, run the Compose command, then `Remove-Item Env:FILL_COLOR`. Inspect the rendered configuration when a setting appears ineffective. Do not share that output if your real configuration contains secrets.

## Build variables and runtime variables

`ARG` supplies a build variable. `ENV` establishes a value in the built image and usually also for subsequent build instructions. An `ARG` alone is not automatically available to the running application. Neither is a safe place for a secret: build metadata, layers, caches, logs, or image inspection can expose sensitive values.

For an ordinary non-secret build option, a Dockerfile might declare `ARG APP_VERSION=dev` and use it to set an image label. That describes the artifact. A runtime `FILL_COLOR` controls what a particular container does. Keeping these roles distinct prevents rebuilding an image solely because one deployment needs a different setting.

Production secrets need a suitable secret-delivery system. BuildKit secret mounts can provide build credentials without baking the credential into a layer; runtime secret files or an external manager serve a different purpose. Local Compose secrets are file delivery, not a complete encrypted secret-management service.

## Failure is observable behavior

```bash
docker run --name is218-invalid is218-qr:1.0 --url not-a-url
docker inspect is218-invalid --format '{{.State.ExitCode}}'
docker logs is218-invalid
docker rm is218-invalid
```

Expected: an error and exit code 2. The generator accepts HTTP/HTTPS URLs with a host, but URL syntax validation does not establish that a website exists or is safe. An invalid color or unwritable path is an operational failure with exit code 1. Scripts and CI can use these statuses rather than guessing from log text.

## Exercise and review

Generate two QR files from the same image using different valid URLs and colors. Preserve both with `docker cp`, and explain why no build was required. Then deliberately use an invalid URL, capture its exit code, and remove only your test containers.

1. Does placing `.env` beside `main.py` make direct Python load it?
2. What is the difference between Compose interpolation and `environment`?
3. Why should a registry password never be placed in `ARG` or `ENV`?

References: [runtime environment options](https://docs.docker.com/reference/cli/docker/container/run/#env), [Compose interpolation](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/), [build secrets](https://docs.docker.com/build/building/secrets/).

[Contents](../index.md) · [Next: Storage](08-storage.md)
