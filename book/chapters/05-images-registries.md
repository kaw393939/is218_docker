# 5. Understand, manage, and share images

## Learning outcomes

You will identify an image by repository, tag, or digest; inspect layers and local references; save and load an image; make an experimental container snapshot with `docker commit`; and distinguish a local image operation from publishing to a registry.

## An image is a layered package

An image contains filesystem layers and configuration such as a default command, working directory, environment, and user. Layers let images share unchanged content. If two images reuse the same base layers, Docker can store those layers once.

A container adds a writable layer on top. Editing a file in one running container changes that container, while the source image remains unchanged. Another container started from the image receives the original filesystem. This explains why “I fixed it inside the container” is an incomplete deployment procedure.

Use explicit image references in teaching and teamwork:

```text
docker.io/library/httpd:2.4-alpine
registry / namespace / repository : tag
```

Docker Hub is the default registry when no registry hostname is supplied. Its official images commonly use the `library` namespace, so `httpd:2.4-alpine` is a shorter reference to the image above.

A **tag** is a movable name. `latest` is a conventional tag, not a promise that an image is newest, safest, or compatible with your application. A version-looking tag can also be updated by its publisher.

A **digest** identifies content. Record the actual digest from inspection instead of copying an invented value:

```bash
docker pull httpd:2.4-alpine
docker image ls
docker image inspect --format '{{json .RepoDigests}}' httpd:2.4-alpine
docker image history httpd:2.4-alpine
```

You should see the downloaded image, one or more repository digests when available, and its recorded layer history. A digest-pinned reference has the form `repository@sha256:...`. An image's local ID, a registry manifest digest, and a multi-platform index digest identify different objects; do not treat them as interchangeable strings.

## Local tags and removal

Create a second local name:

```bash
docker tag httpd:2.4-alpine is218-apache:base
docker image ls --filter reference='is218-apache:*'
```

Tagging does not rebuild the image, start a container, or upload anything. Both names point to the same local image content.

```bash
docker image rm is218-apache:base
```

This removes that local reference. Shared content may remain because another tag or container still uses it. Removing an image does not automatically remove running containers. Inspect dependencies instead of immediately adding `--force`.

## A controlled snapshot with `docker commit`

`docker commit` creates a new image from a container's filesystem changes and supported configuration. It is useful for understanding image behavior or capturing an experiment. A Dockerfile remains the preferred way to document a repeatable build.

Use an Apache container **without a document-root mount**:

```bash
docker run -d --name is218-apache-edit -p 127.0.0.1:8083:80 httpd:2.4-alpine
docker exec is218-apache-edit sh -c 'printf "<h1>IS218 snapshot</h1>\n" > /usr/local/apache2/htdocs/index.html'
```

`docker exec` executes a command in an already running container. Here the shell performs the redirection inside that container. Open `http://localhost:8083` to observe the changed page.

```bash
docker commit is218-apache-edit is218-apache:snapshot
docker image inspect is218-apache:snapshot
docker stop is218-apache-edit
docker rm is218-apache-edit
docker run -d --name is218-apache-snapshot -p 127.0.0.1:8083:80 is218-apache:snapshot
```

Reload the page. The changed HTML should survive because the new container starts from the snapshot image. The original `httpd:2.4-alpine` image remains unchanged.

You can commit a running **or stopped** container. Docker normally pauses a running container during the snapshot to reduce inconsistency, but this is not a substitute for an application-consistent database backup. Mounted volume or bind-mount contents are **excluded** from the committed image. A commit also does not save running process memory, host port mappings, or an entire machine.

A snapshot may accidentally contain credentials, downloaded files, or undocumented manual changes. Before sharing one, inspect what you changed. For maintainable work, translate the result into a Dockerfile such as a `COPY` instruction for your HTML source and rebuild it.

## Save and load images without a registry

```bash
docker image save --output is218-apache-snapshot.tar is218-apache:snapshot
docker image load --input is218-apache-snapshot.tar
```

`save` creates an archive of image content and metadata. `load` restores such an archive. Loading it on the same machine is harmless but does not prove cross-platform compatibility. The archive still contains images for particular operating systems and CPU architectures.

`docker export` instead exports a container filesystem. `docker import` creates an image from a filesystem archive. That pair loses the original image's layer structure and much of its configuration, and export excludes mounted-volume contents. Use **save/load** to transfer images, and a separate, verified procedure to back up application data.

## Push and pull through a registry

The following is an optional publishing exercise. Create a repository under your own Docker Hub account, replace `YOUR_DOCKERHUB_USER`, and follow your course's sharing policy. Publishing can make your image available to others.

```bash
docker login
docker tag is218-apache:snapshot YOUR_DOCKERHUB_USER/is218-apache:1.0
docker push YOUR_DOCKERHUB_USER/is218-apache:1.0
docker pull YOUR_DOCKERHUB_USER/is218-apache:1.0
docker logout
```

Use the interactive login flow or a suitably scoped access token. Do not place a password directly in a command, Dockerfile, commit, or screenshot. `docker login` authenticates a registry session; it does not publish the image. `docker push` performs the upload. `docker pull` retrieves a reference from a registry.

## Exercise: explain what survived

Perform the snapshot exercise, then run a fresh container from `httpd:2.4-alpine` on another unused loopback port. Compare its page with the snapshot page. Write down which command changed a container, which command created an image, and which command started a new process.

**Expected observation:** The original image serves its default page. The snapshot serves your edited page. The file survived replacement only because it became part of the new image, not because all containers share writable files.

**Cleanup:**

```bash
docker stop is218-apache-snapshot
docker rm is218-apache-snapshot
docker image rm is218-apache:snapshot
rm is218-apache-snapshot.tar
```

Also stop and remove the comparison container using the name you assigned it. If you completed the registry exercise, remove its local tag separately when no longer needed. Local removal does not delete the remote registry copy.

## Review questions

1. How does a tag differ from a digest?
2. Why does tagging an image not upload it?
3. Which files does `docker commit` exclude when they are mounted?
4. Why should a Dockerfile replace a manual snapshot for a team project?
5. When should you choose `save/load` instead of `export/import`?

## Further reading

See Docker's references for [pulling images](https://docs.docker.com/reference/cli/docker/image/pull/), [`commit`](https://docs.docker.com/reference/cli/docker/container/commit/), [`save`](https://docs.docker.com/reference/cli/docker/image/save/), and [registry login](https://docs.docker.com/reference/cli/docker/login/).

[Contents](../index.md) · [Previous: lifecycle](04-container-lifecycle.md) · [Next: Dockerfiles](06-dockerfiles.md)
