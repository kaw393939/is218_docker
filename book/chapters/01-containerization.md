# 1. Why containerization exists

## Learning outcomes

After this chapter, you should be able to explain what a container contains, distinguish an image from a container, compare containers with virtual machines, and trace a Docker command from your terminal to the running application.

## The problem: software depends on its environment

Suppose two students download the same QR-code generator. One has Python 3.12 and the required packages; the other has a different Python installation and an older image library. The source code matches, but one student sees an error. Their program depends on more than the file `main.py`: it also needs a runtime, libraries, configuration, writable storage, and sometimes other services.

Containerization packages an application with its runtime and user-space dependencies into an **image**. A container runtime uses that image to start an isolated process. Instead of asking every teammate to recreate a long installation procedure, the team shares the image definition and a command that starts it.

This repository develops the QR-code project from [module7_is601](https://github.com/kaw393939/module7_is601) into a running example. A QR generator is a batch application: it receives a URL, writes an image file, and exits. That makes an important lesson visible immediately: a successful container does not need to stay running forever.

Containers reduce environmental differences. They do not remove every difference. CPU architecture, host kernel capabilities, available memory, network policy, configuration, and mounted files can still change an application's behavior.

## Images, containers, and registries

Think of an image as a prepared application package and a container as one execution of that package. A single image can produce many containers. Each container has its own identity, process state, network configuration, and writable filesystem layer.

An image's layers are read-only. When an application changes a file outside a mount, Docker stores that change in the container's writable layer. Removing that container removes that layer. Rebuilding an image does not update an existing container; you create a new container from the new image.

A **registry** stores and distributes images. Docker Hub is one registry. GitHub Container Registry is another. Your machine also has a local image store, so an image can exist locally without ever being uploaded anywhere.

![Build source code into an image, run it as a container, and share it through a registry.](../assets/image-workflow.svg)

A **Dockerfile** describes how to build an image. A **Compose file** describes how to run an application made of services, networks, and storage. Neither file is itself a container.

## Containers and virtual machines

A virtual machine runs a guest operating-system kernel on virtualized hardware. A Linux container normally shares the Linux kernel of the system hosting its runtime. Its filesystem can contain a Linux distribution's libraries and tools without booting a separate kernel.

| Question | Virtual machine | Linux container |
| --- | --- | --- |
| What starts? | A guest OS and its applications | One application process and its children |
| Kernel | Guest kernel | Shared runtime-host kernel |
| Package | Virtual disk and VM configuration | Layered application image |
| Typical isolation boundary | Virtualized hardware | OS process isolation |
| Common use | Different operating systems, strong workload separation | Repeatable application environments |

On macOS and Windows, Docker Desktop commonly provides a Linux VM or WSL-based Linux environment to run Linux containers. A Linux container on a Mac is therefore still using a Linux kernel. It does not run a Linux executable directly against the macOS kernel.

The examples in this book use **Linux containers**. Windows containers are a separate platform with different images and compatibility requirements.

## What provides the isolation?

Linux **namespaces** give a process a restricted view of resources such as process IDs, networking, and mount points. A process inside a container may see itself as PID 1 even though the runtime host assigns it another PID.

**Control groups**, usually shortened to **cgroups**, account for and limit resources such as memory and CPU. A container does not automatically receive a tiny fixed slice of your computer. You must choose limits when appropriate, and all workloads remain bounded by the host's real capacity.

Filesystem layers provide a separate application filesystem view. Permissions, capabilities, seccomp, and other security mechanisms further restrict what processes may do. These mechanisms work together; calling something a container does not by itself make untrusted code safe.

The Open Container Initiative, or **OCI**, defines specifications for image and runtime interoperability. Docker is a widely used toolset around containers, while containerization is the broader technique. Other tools can build or run OCI-compatible images.

## Docker's architecture

The `docker` command is a **client**. It sends API requests to a Docker **daemon**, which manages images, containers, networks, and volumes. The daemon uses lower-level components such as containerd and a runtime to manage container processes.

```text
Terminal → Docker CLI → Docker daemon → container runtime → application
                                  ↕
                         images, networks, volumes
```

The client and daemon do not have to be on the same machine. Docker contexts select which endpoint the CLI uses. This matters because a cleanup command affects the selected daemon's resources, and a bind mount refers to a path on the daemon's host.

## Guided observation: inspect the environment

After completing [setup](02-setup.md), run:

```bash
docker version
docker context show
docker info
```

`docker version` should report both client and server sections. The server is the daemon that actually runs containers. `docker context show` identifies your selected context. `docker info` reports details such as operating-system type and resource availability. Exact output varies by operating system and Docker version.

**Exercise:** Draw the path from your terminal to a Linux container on your own computer. Include the Linux VM or WSL environment if you use Docker Desktop. Label where the image is stored and which kernel the application uses. Compare your drawing with a classmate using another operating system.

**Expected observation:** Two students can use the same image while their host environments differ. The image packages user-space dependencies, while the runtime supplies kernel services.

**Cleanup:** These inspection commands create no containers or volumes.

## Review questions

1. Why can the same source code work differently on two laptops?
2. What changes when you run two containers from one image?
3. What data disappears when you remove a container without mounted storage?
4. Why does a Linux container on macOS still need a Linux kernel?
5. Which component receives requests from the Docker CLI?

## Further reading

See Docker's [container introduction](https://docs.docker.com/learn/content/what-is-a-container/), the [Docker Engine overview](https://docs.docker.com/engine/), and the [OCI specifications](https://opencontainers.org/).

[Contents](../index.md) · [Next: setup](02-setup.md)
