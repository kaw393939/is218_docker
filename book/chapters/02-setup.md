# 2. Set up a reliable learning environment

## Learning outcomes

You will choose an installation appropriate for your operating system, verify the Docker client and daemon separately, clone the course repository, and recognize shell differences before they cause confusing errors.

## What you need

Use a computer that supports your chosen Docker installation, an internet connection for initial image downloads, Git, a terminal, and a text editor. Follow the current official system requirements linked below; supported OS versions and hardware requirements change over time.

You do **not** need to install Python on the host to run the QR application in a container. The image supplies Python. A host Python installation is useful only for optional local development and book tooling.

The book's command blocks use a POSIX shell: Bash or Zsh on macOS/Linux, or Bash inside WSL on Windows. Run commands from the repository root unless a chapter states another directory. Do not copy a terminal prompt such as `$` into your command.

## macOS: Docker Desktop

Follow [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/). Choose the download matching Apple silicon or Intel hardware. Install the application, start Docker Desktop, and finish its initial setup. Merely copying the app to Applications does not start the daemon.

Docker Desktop supplies a Linux environment, Docker Engine, the CLI, and Compose integration. Keep Docker Desktop running during labs. Git can be installed through Apple's command-line tools or another trusted package manager; confirm it with `git --version`.

A shell that says `docker: command not found` cannot locate the client. A shell that reports it cannot connect to the daemon has found the client but cannot reach a working server. Those are different problems.

## Windows: Docker Desktop and WSL 2

Follow [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) and the linked WSL requirements. Install or update WSL as directed by Microsoft, use the supported Linux backend, and enable integration for your chosen WSL distribution in Docker Desktop.

For these labs, open a terminal **inside your WSL distribution** and use Linux containers. Check that `docker version` succeeds there. Avoid installing a second independent Docker daemon inside WSL while also using Docker Desktop unless you intentionally manage multiple engines.

For good Linux-tool performance, keep the checkout inside your WSL home directory, such as `~/courses/is218_docker`, rather than a Windows-mounted directory. Use your editor's WSL integration when available.

PowerShell can also invoke Docker, but it is a different shell. Bash environment assignments, command substitution, and line continuations are not interchangeable with PowerShell syntax. Use the POSIX examples inside WSL or translate them carefully.

## Linux: Engine or Desktop

Docker Engine runs directly on supported Linux distributions. Follow the [Engine installation guide](https://docs.docker.com/engine/install/) for your distribution, including its package repository and Compose plugin instructions. Distribution packages with similar names may differ from Docker's own packages.

Docker Desktop for Linux is another option, using its own VM and context. Choose one environment for class and know which one you are using. Images and containers in different daemons are separate even when their CLI commands look identical.

On a systemd-based Engine installation, these are useful diagnostics:

```bash
sudo systemctl status docker
sudo systemctl start docker
```

Use them only when your installation actually uses systemd. Docker Desktop users should start the Desktop application instead.

The [Linux post-installation guide](https://docs.docker.com/engine/install/linux-postinstall/) explains daemon access. Membership in the `docker` group grants powerful access to the host. On a managed computer, follow the administrator's policy. Rootless Docker is another option. Do not fix access problems by making the Docker socket writable by everyone.

## Verify the full installation

Open a fresh terminal and run:

```bash
git --version
docker --version
docker version
docker compose version
docker context ls
docker run --rm hello-world
```

The CLI version alone proves only that the client exists. `docker version` should include a **Server** section. `docker compose version` checks the modern `docker compose` subcommand; this book does not use the older standalone `docker-compose` command.

The first `hello-world` run may download an image. It should print a success message and exit. `--rm` removes that container after it finishes, while the downloaded image remains cached. If a school network blocks the registry, consult your network administrator about proxy or certificate configuration instead of disabling TLS verification.

## Get the book and examples

```bash
git clone https://github.com/kaw393939/is218_docker.git
cd is218_docker
git status
```

The HTTPS clone URL works for public reading without an SSH key. To submit changes, use your instructor's fork or classroom workflow. Configure your Git identity before your first commit:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Replace the sample values. Do not put passwords, tokens, or private SSH keys into the repository. An SSH key is an authentication option, not a prerequisite for learning Docker.

## Shell and path conventions

A trailing backslash continues a command in Bash/Zsh. It must be the final character on that line. PowerShell uses a backtick for continuation; a single-line command avoids that difference.

These examples demonstrate equivalent bind-mount path syntax after the QR image has been built in [Chapter 6](06-dockerfiles.md):

```bash
# Bash, Zsh, or WSL: an absolute host path
mkdir -p qr_codes
docker run --rm --mount "type=bind,src=$(pwd)/qr_codes,dst=/data" is218-qr:1.0
```

```powershell
# PowerShell: the same idea, using PowerShell's path expression
New-Item -ItemType Directory -Force qr_codes | Out-Null
docker run --rm --mount "type=bind,src=$($PWD.Path)/qr_codes,dst=/data" is218-qr:1.0
```

The quoted mount value keeps spaces in a path together. On native Linux, a bind-mounted directory's ownership must allow the container's user to write; [storage](08-storage.md) explains this. Prefer Compose named volumes for the initial QR quickstart.

## Setup exercise

Create a short environment note containing your operating system, terminal, selected Docker context, client version, server version, and Compose version. Run `hello-world`, then explain why it is absent from `docker ps`.

```bash
docker ps
docker ps -a
```

**Expected observation:** No running `hello-world` container remains. It exited, and `--rm` removed its container record. Its image may appear in `docker image ls`.

**Cleanup:** No container cleanup is required. If you choose to remove only the test image, use `docker image rm hello-world`; leave other images alone.

## Review questions

1. Why can `docker --version` succeed while `docker run` fails?
2. Which terminal should you use for this book's Bash examples on Windows?
3. Why does the current Docker context matter?
4. Do you need host Python to run the QR image?
5. Why is changing Docker socket permissions an inappropriate setup shortcut?

[Contents](../index.md) · [Previous: containerization](01-containerization.md) · [Next: first containers](03-first-containers.md)
