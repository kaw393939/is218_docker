# Review answers and lab checkpoints

Try the questions and exercises before consulting these answers. The numbered answers follow each chapter's review-question order. A strong submission includes observed evidence and an explanation of what that evidence establishes.

## Chapter 1: Containerization

1. Identical source can encounter different runtimes, dependency versions, configuration, permissions, or available services. Source code alone does not define its execution environment.
2. Both containers use the same read-only image content, but each has its own identity, process state, and writable layer. Runtime configuration and mounts can also differ.
3. Changes stored only in that container's writable layer disappear. The source image and files copied onto the host remain separate resources.
4. Linux executables need Linux kernel interfaces. Docker Desktop supplies a Linux environment, commonly through a VM or WSL, rather than running them directly on the macOS kernel.
5. The Docker daemon receives the client's API requests and manages the selected Engine's resources.

## Chapter 2: Setup

1. `docker --version` checks the installed client. Running a container also requires access to a working daemon and a usable image.
2. Use Bash inside the WSL distribution integrated with Docker Desktop. PowerShell commands require different shell syntax.
3. The selected context identifies the daemon receiving your commands. Images, mounts, and cleanup actions apply to that environment.
4. No. The built QR image includes Python. Host Python is needed only for optional native development or book tools.
5. Broad socket access grants extensive control over Docker and often its host. Use the installation's documented access setup or rootless mode instead of weakening socket permissions.

## Chapter 3: First containers

1. Docker options before the image configure the container. Words after the image supply the command or arguments interpreted through that image's `ENTRYPOINT` and `CMD`.
2. Its main process, `echo`, prints its output and finishes. The container has completed its requested task.
3. `-i` keeps standard input open, `-t` allocates a terminal, and `-d` detaches the client from the running container.
4. The browser contacts host loopback port 8080. Docker forwards that connection to port 80 inside the container.
5. Stopping ends execution while retaining the container's configuration and writable layer. Removing deletes that container and its writable layer.

## Chapter 4: Container lifecycle

1. `docker run` creates a new container. `docker start` starts an existing stopped container.
2. The logging system can retain output after the process ends while the container record still exists. Logs are not limited to the application's current terminal session.
3. `exec` adds a process to an already running container. Exiting that additional shell does not replace or end the original main process.
4. Handling SIGTERM gives an application an opportunity to finish work and release resources before Docker's stop timeout causes a forced termination.
5. Collect the failing command, logs, exit status, state including `OOMKilled`, image identity, relevant configuration and mounts, and any output needed to reproduce the issue. Remove sensitive values before sharing the evidence.

## Chapter 5: Images and registries

1. A tag is a movable name. A digest identifies specific image content or a manifest/index object; record which object your digest identifies.
2. `docker tag` creates another local reference. `docker push` performs the registry upload.
3. Contents supplied through volumes and bind mounts are excluded from the committed image. They need separate storage or backup handling.
4. A Dockerfile and versioned inputs record how to recreate and review the result. A manual snapshot does not explain the sequence of actions that produced its filesystem.
5. Use `save` and `load` to transfer images with their layers and metadata. `export` and `import` work with a container filesystem archive and do not preserve the original image structure or full startup configuration.

## Chapter 6: Dockerfiles

1. The final dot selects the current directory as the build context: the input files available to the build, subject to `.dockerignore`.
2. Dependency layers can be reused when only application code changes. Copying changing source first unnecessarily invalidates that earlier installation work.
3. Replacing `CMD` changes the default command or arguments. In the QR image, arguments after the image replace `CMD` and are appended to the existing entrypoint. `--entrypoint` replaces the executable configured as `ENTRYPOINT`.
4. The Dockerfile makes the change reproducible from reviewed source and declared inputs. A live edit alone neither changes the original image nor provides a maintainable build recipe.

## Chapter 7: Configuration

1. No. This application reads its existing process environment; it does not automatically load a nearby `.env` file.
2. Compose interpolation substitutes values into YAML before service creation. A service's `environment` supplies variables to the container process. An interpolation input reaches the process only when the configuration wires it into that environment or another delivery mechanism.
3. Build arguments and image environment variables can expose values through metadata, layers, inspection, caches, or logs. Use an appropriate build-secret or runtime-secret mechanism.

## Chapter 8: Storage

1. A stopped container retains its writable layer. Removing the container deletes that layer; mounted persistent storage has a separate lifetime.
2. Use a bind mount when you need direct host access, such as editing source or retrieving generated files in a known working directory. Account for host paths and ownership.
3. An existing volume keeps its own files and ownership. Rebuilding the image does not overwrite that stored metadata with the image directory's new ownership.
4. Restore into a fresh volume, verify filenames and content or hashes, and confirm that the application can read and write as its intended user. The existence of an archive alone is insufficient.

## Chapter 9: Networking

1. Container peers address the server's internal listening port 80. Host clients use published host port 8081, which Docker maps to that internal port.
2. A replacement container can receive a different IP address. A service name continues to express the intended relationship through network DNS.
3. `EXPOSE` records intended port information in image metadata. The application must actually listen on an appropriate interface, and host access needs an explicit port publication.
4. The generator encodes the URL as text; it does not contact that website. Ordinary network connectivity is unnecessary for generation once the image is available locally.

## Chapter 10: Compose

1. `qr` is a batch job: exit status 0 means generation completed successfully. `gallery` is an HTTP server and should remain running to accept requests.
2. A started process may still be initializing. A readiness check tests whether it can serve its intended purpose. `service_completed_successfully` waits for a batch job to finish; `service_healthy` depends on a declared health check for a running service.
3. `docker compose down` removes the project's service containers and non-external application networks. Adding `-v` also removes its declared named volumes and attached anonymous volumes. External volumes and networks are excluded, and images remain unless separately requested for removal.
4. `docker compose run --rm qr` creates a new one-off container using the service configuration and removes it after completion. `exec qr` needs an already running QR container, which is normally unavailable because that batch job has exited.

## Chapter 11: Development and testing

1. Rebuilding creates an image; it does not replace an already running container. Recreate the relevant container from the rebuilt image to run the new code.
2. Verify that an invalid URL is rejected with the documented nonzero status—2 for this CLI's argument error—and that no QR output is produced. Check observable behavior rather than only matching a log string.
3. Native tests isolate application logic. Image tests cover the packaged runtime, copied files, entrypoint, default user, configuration, and storage behavior. Each can catch failures that the other misses.

## Chapter 12: Security and performance

1. Non-root execution does not bypass normal filesystem permissions. The output directory or mount must permit that numeric UID/GID to write.
2. Earlier image layers may still contain the secret. A later deletion changes the final filesystem view without erasing those earlier contents.
3. The digest fixes the selected base content, so security updates require intentionally selecting and testing a new digest. Pinning is useful only with an update process.
4. Measure representative workloads, including startup and peak usage, and verify acceptable behavior with headroom under the proposed limit. An idle sample or a single successful request is insufficient.

## Chapter 13: CI and delivery

1. A Git push publishes source commits to a Git repository. An image push uploads a built container artifact to an image registry.
2. Checking a proposed change rarely needs permission to publish artifacts. Keeping write credentials out of those checks limits what untrusted or mistaken changes can access.
3. A digest identifies the actual published content, making a release record more precise than a tag that can later move.
4. Different architectures use different interpreter and native-library binaries and may have different dependency availability. A successful AMD64 build does not prove ARM64 behavior, or vice versa.
5. Persistent data, backups, secrets, public routing and TLS where required, readiness, monitoring, capacity, updates, and rollback still need an operational plan.

## Chapter 14: Troubleshooting

1. `docker ps` lists running containers. A successful batch container has exited, so its retained record appears with `docker ps -a` instead.
2. Automatic removal deletes the container record, its inspectable state and writable layer, and ordinarily its locally associated logs. Preserve necessary output separately or rerun without `--rm` for investigation.
3. An HTTP 404 proves that an HTTP server answered the request and suggests checking the requested path or server configuration. Connection refused means the connection was not accepted at that address and port.
4. Compose normally prefixes resource names with its project name. A different project can use a different volume, while the original data remains in the earlier project's volume.
5. Inspect the selected context, disk usage, resource names and dependencies, the command's exact scope, and any data that needs a verified backup. Prune commands can affect work outside the current directory.

## Chapter 15: Capstone

1. Generate a known file, remove its producing container, start a replacement using the same persistent storage, and verify the original file's content or hash. Re-running generation alone does not prove that the earlier output survived.
2. Save the intended HTML as source, add a Dockerfile `COPY` into Apache's document root, build a new image, and run a fresh container that serves the expected page. Commit the source and recipe to Git.
3. A tag can move to different content. Record the source commit, tested image digest, platform, and relevant runtime configuration to identify the release precisely.

## QR lab: ephemeral-state checkpoints

The output is a file, the image is a package, and the container is one execution. Keep those three objects distinct when interpreting this matrix.

| Action or setup | Container record afterward | What happens to the generated PNG? |
| --- | --- | --- |
| Batch finishes without `--rm` and without a mount | Stopped container remains | File remains in that container's writable layer |
| `docker start` on that stopped container | Same container runs again | Earlier writable files remain; an explicit repeated output path may be overwritten |
| New `docker run` from the same original image | A different container is created | It does not inherit the earlier container's generated files |
| `docker rm` on the stopped, unmounted container | Record is removed | Its writable-layer PNG is lost |
| Batch finishes with `--rm` and without a mount | Record is automatically removed | Its writable-layer PNG is lost |
| `docker cp` copies the PNG to a host file before removal | Container lifecycle is unchanged | The host copy survives container removal |
| Batch writes through a named-volume mount | Container may be removed | PNG remains in the volume until that storage is deleted |
| Batch writes through a bind mount | Container may be removed | PNG remains in the host directory |
| `docker compose down` after the gallery exercise | Project containers are removed | The project's named-volume PNGs remain |
| `docker compose down -v` for the disposable project | Containers and its non-external declared volumes are removed | PNGs in the removed volume are lost unless copied or backed up |

Expected evidence includes the producer's exit status, a filename and PNG signature, an unsuccessful lookup in a fresh unmounted container, and a successful lookup after attaching the original volume to a replacement. QR generation does not need an always-running process or a published port.

## Apache lab: processes, snapshots, and mounted files

| Checkpoint | Expected explanation |
| --- | --- |
| Attached foreground server occupies the terminal | Docker is attached to a long-running server's output |
| Detached server returns a container ID | The client detached; Apache still runs inside the container |
| Exiting a shell created by `docker exec -it` | Ends that extra shell; the main server continues |
| Edit the unmounted document root using `exec` | Changes that container's writable layer; the original image stays unchanged |
| Stop and start the edited container | The same writable layer and edited page remain |
| Remove it and run the original image again | The original default page returns |
| Commit the edited, unmounted container and run the snapshot | The edited page is present in the new image |
| Edit a document root supplied by a volume or bind mount, then commit | Mounted content is excluded; attach that storage or build the content into an image separately |
| Copy versioned HTML through a Dockerfile and rebuild | The page can be recreated from source and a reviewed recipe |

A correct snapshot demonstration identifies which file was outside a mount, which command created the image, and which image the replacement container used. A correct persistence demonstration shows the same stored file surviving container replacement. These are different mechanisms and should produce different evidence.

[Contents](../index.md) · [Official references](references.md)
