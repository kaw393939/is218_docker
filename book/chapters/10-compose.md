# 10. Describing applications with Compose

## Learning goals

Read services, networks, volumes, ports, and dependencies in YAML; run one-time jobs and persistent services; distinguish readiness from startup; and stop an application without accidentally deleting its data.

## Turn a command sequence into a model

The QR application generates files. Apache serves files. They need a shared storage location, but do not need to be in the same image or process. Compose records those relationships in `compose.yaml` so a teammate can start the application without retyping many individual options.

Open the root file. Under `services`, `qr` uses the QR Dockerfile and mounts `qr_data` at `/data`. `gallery` builds the Apache example derived from `httpd:2.4-alpine` and mounts the same volume read-only at `/usr/local/apache2/htdocs`. Its loopback host port defaults to 8080. Under the top-level `volumes`, `qr_data` declares the managed volume.

```text
QR process --writes--> named volume --read-only mount--> Apache
                                                         |
                                              localhost:8080 browser
```

The paths inside the two containers differ. They still refer to the same volume. The gallery uses `nocopy` on its mount so Apache's prepackaged default page does not populate the QR volume. The QR image prepares `/data` with ownership suitable for UID 10001.

## Start, inspect, and stop

```bash
docker compose config
docker compose up --build -d
docker compose ps -a
docker compose logs qr
docker compose logs --tail 20 gallery
```

`config` validates and renders the model. `up` creates or reconciles services, networks, and volumes. `--build` builds the local QR image; `-d` detaches the CLI after startup. Open `http://localhost:8080` and select a PNG in the directory listing. If necessary, use `GALLERY_PORT=18080 docker compose up --build -d` and browse port 18080.

The QR container is expected to finish with exit code 0. Apache remains running to serve requests. Use `ps -a` because a finished job may not appear in a listing restricted to running containers. A finished batch job does not need a healthcheck that pretends it is a web service.

```bash
docker compose down
docker compose up -d
```

The gallery should still contain previous files. `down` removes project containers and its ordinary networks while retaining named volumes. **`docker compose down -v` deletes the project's declared named and attached anonymous volumes.** Use it only after saving anything needed. Explicitly external resources have their own lifecycle.

## Jobs, services, and dependencies

The gallery declares a dependency with `condition: service_completed_successfully`. It should start only after the QR job completes successfully. For a database application, simply starting a database container does not mean it accepts connections. A long-running dependency can instead declare a healthcheck and use `condition: service_healthy`.

Readiness still changes after startup. If a database crashes later, the application needs errors, retry logic, or another recovery policy. Compose dependency conditions do not provide a complete application recovery system.

```bash
docker compose run --rm qr --url https://www.python.org
docker compose exec gallery httpd -t
```

`run` creates a new one-off QR container using the service configuration and shared volume. `exec` executes a command in an already running gallery container. `exec qr ...` fails after the batch job exits. One-off `run` does not publish a service's ports by default; that matters for server services, although QR has no listener.

The Apache syntax check should report that its configuration is valid. A server-name warning in this teaching setup is not the same as an invalid configuration or process failure; check status and response rather than treating every stderr line identically.

## Project names keep experiments separate

Compose prefixes ordinary resources with a project name derived from the directory or an explicit `-p` option. `qr_data` in YAML usually becomes something like `is218_docker_qr_data` in the engine. Inspect actual names instead of guessing.

```bash
docker compose -p is218-demo config
docker compose -p is218-demo up --build -d
docker compose -p is218-demo ps -a
docker compose -p is218-demo down
```

Use the same project name consistently. Two projects cannot both bind the same host port; change `GALLERY_PORT` for the second one. Separate volume names also mean a new project starts with separate data.

## A second stack: web and Redis

From `examples/compose-counter`, follow that folder's README. The web service connects to Redis by its service name, not `localhost`. Redis has no published host port. A named volume retains the counter, and healthchecks let you observe readiness. This example complements the QR gallery: network communication connects web/Redis, while shared files connect QR/Apache.

## Exercise

Generate a second QR code with `compose run --rm`, verify it appears in the gallery, then use `down` and `up` and show both files remain. Record the actual volume name. Finish with `down`; retain the volume unless you deliberately complete the destructive cleanup after saving your evidence.

## Review

1. Why is `qr` exiting with 0 valid while `gallery` should stay running?
2. Why is startup order different from readiness?
3. What does `down` remove compared with `down -v`?
4. Why use `run --rm qr` instead of `exec qr` after generation finishes?

References: [Compose model](https://docs.docker.com/compose/intro/compose-application-model/), [startup order](https://docs.docker.com/compose/how-tos/startup-order/), [Compose CLI](https://docs.docker.com/reference/cli/docker/compose/).

[Contents](../index.md) · [Next: Development and testing](11-development-testing.md)
