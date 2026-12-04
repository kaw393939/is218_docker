# IS218 Docker: From Containers to Complete Applications

Containers turn application setup into something a team can describe, build, and run consistently. Understanding that process lets you explain where a program runs, where its files live, how it communicates, and how to find a fault.

This book develops a Python QR-code generator into a containerized application. Alongside it, you will manage Apache HTTP Server: run it in the foreground and background, execute commands inside it, change its page, capture changes with `docker commit`, and reproduce them using a Dockerfile.

## Audience and approach

IS218 students and other beginning developers. You need basic terminal navigation, a text editor, internet access for downloads, and permission to install Docker. Host Python is optional for Docker labs. Read Chapters 1–3 before running the projects.

For each example, predict the result, run the command, and compare it with your prediction. Keep a lab journal. Screenshots show that something happened; explanations demonstrate why.

## Contents

| Chapter | Main question |
| --- | --- |
| [1. Containerization](chapters/01-containerization.md) | What problem do containers solve? |
| [2. Setup](chapters/02-setup.md) | How do I prepare and verify my computer? |
| [3. First containers](chapters/03-first-containers.md) | What happens when I run an image? |
| [4. Container lifecycle](chapters/04-container-lifecycle.md) | How do I inspect and control a process? |
| [5. Images and registries](chapters/05-images-registries.md) | What am I building and distributing? |
| [6. Dockerfiles](chapters/06-dockerfiles.md) | How do I describe a repeatable build? |
| [7. Configuration](chapters/07-configuration.md) | How can one image use different settings? |
| [8. Storage](chapters/08-storage.md) | Which files survive container removal? |
| [9. Networking](chapters/09-networking.md) | How do containers communicate? |
| [10. Compose](chapters/10-compose.md) | How do I describe an entire application? |
| [11. Development and testing](chapters/11-development-testing.md) | How do I change and verify an application? |
| [12. Security and performance](chapters/12-security-performance.md) | How do I reduce privileges and waste? |
| [13. CI and delivery](chapters/13-ci-delivery.md) | How does an image reach another environment? |
| [14. Troubleshooting](chapters/14-troubleshooting.md) | How do I diagnose a failure? |
| [15. Capstone](chapters/15-capstone.md) | Can I deliver and explain a complete solution? |

## Practice and reference

- [Guided lab sequence](labs/index.md), including acceptance criteria and cleanup.
- [QR filesystem scenarios](labs/qr-scenarios.md): stop, restart, remove, replace, copy, bind mount, named volume.
- [Apache lifecycle lab](labs/httpd-lifecycle.md): foreground, background, `exec`, modification, `commit`, and rebuild.
- [Docker Hub publishing how-to](labs/publishing-howto.md), including the actual commit-to-image example.
- [Command reference](appendices/command-reference.md), [publishing cheat sheet](appendices/publishing-cheat-sheet.md), and [glossary](appendices/glossary.md).
- [Review answers](appendices/review-answers.md), [official sources](appendices/references.md), and [instructor guide](instructor-guide.md).

## Conventions

Commands use Bash, Zsh, or WSL from the repository root unless stated otherwise. Do not type Markdown fences or terminal prompts. Uppercase tokens such as `YOUR_DOCKERHUB_USER` are placeholders; lowercase resource names are literal. YAML uses spaces, not tabs. Data-deletion commands are identified where used.

Check `docker context show` before managing resources: a context can point to another computer. Most published ports use loopback so only your computer can access the demo. Examples use Linux containers; macOS and typical Windows Docker Desktop installations run them in a Linux VM.

## The running project

The QR generator writes a PNG and exits. A separate Apache service displays its files. A named volume connects these services, which have different jobs and images. A web/Redis example adds service DNS and readiness.

Based on [module7_is601](https://github.com/kaw393939/module7_is601), with its history retained. Start with [Chapter 1](chapters/01-containerization.md).
