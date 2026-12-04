# 12. Build smaller, safer containers

## Learning outcomes

You will explain why containers still need security controls, run the course application with restricted privileges and resources, keep credentials out of images, and improve builds without hiding their dependencies.

## Isolation is a starting point

Linux containers share a kernel with the Linux host environment. On Docker Desktop that environment is typically a virtual machine. Namespaces separate views of resources, while other kernel mechanisms restrict access and resource use. A vulnerable application can still expose data, exhaust resources, or attack reachable services. Isolation reduces some risks; it does not replace application security or operating-system updates.

Begin with a concrete inventory: which files must this application write, which network connections must it make, which privileges does it require, and where do its dependencies come from? For the QR generator, the answers are small: it needs to read its code and libraries, write PNG files under `/data`, and accept command-line arguments. Encoding a URL requires no network request and no privileged port.

Avoid mounting the Docker socket into a student application. Access to the Docker daemon commonly grants broad control over containers and the host environment. Similarly, `--privileged` is a large expansion of access, not a normal solution to a file ownership error. Membership in a rootful Linux Engine's `docker` group is also highly privileged. Rootless Engine is an alternative deployment mode with its own setup and constraints.

## Apply controls to the running example

First inspect the image's configured user and confirm the actual process identity:

```sh
docker image inspect is218-qr:1.0 --format '{{.Config.User}}'
docker run --rm --entrypoint id is218-qr:1.0
```

The course image runs as UID 10001. The application does not need to own `/app`, alter its installed libraries, or become root to generate an image. Keeping application code unwritable to that user makes accidental changes harder.

Now run it with a writable output volume and a read-only container root filesystem:

```sh
docker volume create is218-security-output
docker run --rm --read-only --network none --cap-drop ALL --security-opt no-new-privileges:true --memory 128m --cpus 0.5 --pids-limit 64 --tmpfs /tmp:rw,noexec,nosuid,size=16m --mount type=volume,src=is218-security-output,dst=/data is218-qr:1.0 --url https://www.njit.edu --output /data/restricted.png
docker run --rm --mount type=volume,src=is218-security-output,dst=/data,readonly alpine:3.22 ls -l /data
```

The PNG should still appear. Each control has a specific purpose:

| Control | Purpose |
| --- | --- |
| Non-root image user | Avoid ordinary application execution as container root |
| `--read-only` | Prevent writes to the container root filesystem |
| Writable `/data` mount | Permit the application's actual persistent output |
| `--network none` | Remove unneeded ordinary network connectivity |
| `--cap-drop ALL` | Remove Linux capabilities the application does not need |
| `no-new-privileges` | Prevent gaining privileges through mechanisms such as setuid execution |
| Memory, CPU, PID limits | Bound selected resources available to the container |
| Small `/tmp` tmpfs | Permit disposable scratch files without making the root filesystem writable |

These settings are examples to test against the application, not universal settings for every image. A service that listens on a network or performs different system operations needs an appropriate configuration. A read-only root filesystem also leaves mounted writable paths writable; it does not make every byte the container can see immutable.

## Resource limits and observations

CPU limits constrain processing capacity and can make work take longer. A memory limit can cause allocation failures or an out-of-memory termination; exit status alone does not establish the cause. Inspect the container's state and logs. PID limits constrain the number of processes or threads in the container's cgroup and can also break applications if set too low.

For a process that remains running long enough to observe:

```sh
docker run -d --name is218-resource-lab --memory 128m --cpus 0.5 --pids-limit 64 --entrypoint python is218-qr:1.0 -c 'import time; time.sleep(120)'
docker stats --no-stream is218-resource-lab
docker inspect is218-resource-lab --format '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}}'
```

This idle process demonstrates configuration and measurement, not a performance benchmark. Compare representative workloads before selecting production limits. Docker Desktop's virtual machine also has overall CPU, memory, and disk allocations, separate from each container's limits.

## Protect the build and its dependencies

Start from an appropriate trusted base image, install only necessary packages, and review dependency updates. Versioned tags improve clarity but can still move. Digests identify specific content; pinning a digest improves repeatability while requiring an intentional process for security updates. Scanning can reveal known vulnerabilities, but a clean scan is not proof that an application is safe.

Keep credentials out of source control and image layers. Deleting a secret in a later Dockerfile instruction does not remove it from an earlier layer. `ARG` and `ENV` are unsuitable secret stores, and copying a `.env` file into an image can publish its contents to everyone able to pull the image. Use `.dockerignore` to keep unrelated local files out of the build context.

For a build that genuinely needs credentials, BuildKit can temporarily mount a secret for a specific `RUN` instruction:

```dockerfile
# Illustrative fragment for a project that installs from a private package index.
RUN --mount=type=secret,id=pip_config,target=/etc/pip.conf \
    pip install --no-cache-dir -r requirements.txt
```

The corresponding build would supply `--secret id=pip_config,src=/path/to/private/pip.conf`. This QR project needs no private package credential. Secret mounts prevent the mounted file from being automatically committed as an image layer; a build command can still leak it by printing or copying it. Runtime secrets need a separate delivery mechanism, such as a restricted mounted file or a platform secret store. Environment variables are convenient configuration but may be visible through inspection, process access, or application logs.

## Make rebuilding efficient

Order Dockerfile instructions by how often their inputs change. Copy dependency manifests and install dependencies before copying frequently edited application code. This lets a code-only change reuse the dependency layer. Keep the context focused so the builder does not receive virtual environments, generated QR images, Git history, or credentials.

A multi-stage build uses one stage for build tools and copies only required output into a later runtime stage. It is especially useful for compiled applications. It does not automatically reduce size: copying an entire toolchain into the final stage defeats the purpose. For this small Python application, inspect the actual dependency and runtime needs before adding stages solely for appearance.

Compare build output, image size, and application behavior after an improvement. `docker history is218-qr:1.0` helps explain layers. A cache hit improves build time, while a smaller runtime image can improve transfer and storage costs; these are different measurements.

## Practice and review

Run the restricted QR command, verify the output, and describe why `/data` must remain writable. Then attempt an ordinary write under `/app` using a temporary container with `--read-only` and the Python entrypoint. Record the expected failure and explain which control caused it.

Clean up these lab resources:

```sh
docker stop is218-resource-lab
docker rm is218-resource-lab
docker volume rm is218-security-output
```

If the sleep process has already exited, skip the stop command and remove it directly.

1. Why does a non-root user still need a correctly owned output directory?
2. Why is removing a secret in a later image layer insufficient?
3. What are the maintenance consequences of pinning a base-image digest?
4. Which evidence would justify lowering an application's memory limit?

Further reading: [Engine security](https://docs.docker.com/engine/security/), [resource constraints](https://docs.docker.com/engine/containers/resource_constraints/), [build secrets](https://docs.docker.com/build/building/secrets/), and [build best practices](https://docs.docker.com/build/building/best-practices/).

[Contents](../index.md)
