# 8. Storage: keep the data, replace the container

## Learning outcomes

By the end of this chapter, you should be able to choose a storage mechanism, preserve QR images after a container exits, diagnose a permissions problem, and back up and restore a named volume.

## A container's files have different lifetimes

An image supplies read-only filesystem layers. A container adds a writable layer above them. When an application changes an image file, the storage system records the change in the container's layer. Other containers created from that image do not receive the change.

Stopping a container keeps its writable layer. Starting that same container again can therefore reveal its earlier files. Removing the container removes that layer. A new container from the same image begins with the image's files again. This is why a database stored only in a container's writable layer can appear to work during development and then disappear after replacement.

Choose storage according to who manages the data and how long it must survive:

| Mechanism | Where the data lives | Typical use | Survives container removal? |
| --- | --- | --- | --- |
| Writable layer | Container storage managed by Docker | Disposable temporary changes | No |
| Named volume | A separate Docker-managed storage object | Generated files, database data | Yes, until the volume is removed |
| Bind mount | A specific host file or directory | Editing source, exporting files | Yes, as host files |
| tmpfs mount | Memory-backed filesystem in the Linux environment | Temporary sensitive or scratch data | No |

A volume's lifetime and a backup policy are different things. A volume can still be deleted, corrupted, or lost with its machine. Neither a named volume nor an image is automatically a backup.

## Preserve the QR generator's output

Run these commands from the repository root after building `is218-qr:1.0` in Chapter 6. The application writes a PNG and then exits successfully. It does not need to remain running to preserve its work.

```sh
docker volume create is218-qr-storage
docker run --rm --mount type=volume,src=is218-qr-storage,dst=/data is218-qr:1.0 --url https://www.njit.edu --output /data/njit.png
docker run --rm --mount type=volume,src=is218-qr-storage,dst=/data,readonly alpine:3.22 ls -ln /data
```

You should see `njit.png` even though `--rm` already removed the QR container. The helper container reads the same volume. Its image does not need the Python application installed.

The first time Docker mounts an empty named volume over a populated image directory, it normally copies that directory's existing content and metadata into the volume. The course image prepares `/data` for its non-root application user, UID 10001. This makes the initial named-volume workflow usable without granting the application root access. Existing volumes retain their existing ownership; rebuilding an image does not repair them automatically.

## Export directly into your working directory

A bind mount makes host files available inside a container. In Bash, Zsh, or WSL, prepare a directory and mount its absolute path:

```sh
mkdir -p qr_codes
docker run --rm --mount "type=bind,src=$(pwd)/qr_codes,dst=/data" is218-qr:1.0 --url https://www.njit.edu --output /data/host-copy.png
```

The file should appear in `qr_codes` on the host. The double quotes keep paths with spaces together. In PowerShell, use `${PWD}` in place of `$(pwd)` in this mount expression. Docker Desktop must have access to that host path.

Linux bind mounts preserve host ownership rules. A host directory owned by your UID may reject writes from UID 10001. One option for this particular application is to run it as your host UID and GID:

```sh
docker run --rm --user "$(id -u):$(id -g)" --mount "type=bind,src=$(pwd)/qr_codes,dst=/data" is218-qr:1.0 --url https://www.njit.edu --output /data/linux-user.png
```

Use this variant in a Linux/WSL shell when the host directory belongs to that user. Do not solve every permissions problem with `chmod 777` or by making the application root. First identify the container user, directory owner, and required write access.

Mounts also hide what was previously visible at their destination. Binding an empty host directory over `/app` hides application files copied there during the build. Removing the mount reveals the image files again; it does not merge the two directories.

## Back up and restore a disposable lab volume

For a database, use its supported backup tool or stop writes before taking a filesystem copy. Copying files from an active database can produce an inconsistent backup. The QR generator has already exited, so these PNG files are stable.

```sh
mkdir -p backups
docker run --rm --mount type=volume,src=is218-qr-storage,dst=/source,readonly --mount "type=bind,src=$(pwd)/backups,dst=/backup" alpine:3.22 tar -czf /backup/qr-storage.tar.gz -C /source .
docker volume create is218-qr-restored
docker run --rm --mount type=volume,src=is218-qr-restored,dst=/restore --mount "type=bind,src=$(pwd)/backups,dst=/backup,readonly" alpine:3.22 tar -xzf /backup/qr-storage.tar.gz -C /restore
docker run --rm --mount type=volume,src=is218-qr-restored,dst=/data,readonly alpine:3.22 ls -ln /data
```

You should find the same PNG in the restored volume. The archive also carries ownership information; verify that restored files remain accessible to the intended user. The helper runs as root inside its container to restore ownership. This grants access to the explicitly mounted lab directories, so use a trusted helper image and narrow mount paths.

The root Compose application also uses a named volume. Its logical name is `qr_data`; Docker usually prefixes it with the Compose project name. Inspect the actual mount with `docker compose ps -a` and `docker inspect CONTAINER_NAME`. `docker compose down` removes application containers and networks but preserves named volumes. **`docker compose down -v` additionally deletes the project's declared named volumes and attached anonymous volumes.** Use it only when you intend to discard that project's data.

## Practice and review

Generate a second QR image in `is218-qr-storage`, remove the application container, and prove both images remain. Restore a backup into a fresh volume and compare the filenames and sizes. Explain what would happen if you used only the writable layer instead.

After keeping any files you want, remove only these disposable lab volumes:

```sh
docker volume rm is218-qr-storage is218-qr-restored
```

Docker refuses to remove a volume still referenced by a container. Inspect that container before removing it.

1. Why does stopping a container preserve files that removing it loses?
2. When would a bind mount be easier to use than a named volume?
3. Why can rebuilding an image fail to fix an existing volume's ownership?
4. What evidence would demonstrate that a backup is restorable?

Further reading: [Docker storage](https://docs.docker.com/engine/storage/), [volumes](https://docs.docker.com/engine/storage/volumes/), and [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).

[Contents](../index.md)
