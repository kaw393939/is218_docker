# IS218 Docker: From Containers to Complete Applications

A complete introductory student book with QR-code experiments and an Apache HTTP Server you can run, modify, inspect, and turn into an image.

**[Read the published book](https://kaw393939.github.io/is218_docker/)**

**[Read the book →](book/index.md)** · **[QR filesystem scenarios](book/labs/qr-scenarios.md)** · **[Apache httpd lab](book/labs/httpd-lifecycle.md)** · **[Command reference](book/appendices/command-reference.md)**

Learn containerization, images, registries, Dockerfiles, configuration, storage, networking, Compose, security, testing, and troubleshooting. Practice `run`, `exec`, `commit`, foreground/background execution, and the basic commands to create and manage images and containers.

## Try the QR project

Install Docker using [Chapter 2](book/chapters/02-setup.md). These commands use Bash, Zsh, or WSL.

```bash
git clone https://github.com/kaw393939/is218_docker.git
cd is218_docker
docker build -t is218-qr:1.0 .
docker run --name is218-first-qr is218-qr:1.0 --url https://www.njit.edu --output /data/njit.png
docker cp is218-first-qr:/data/njit.png ./njit.png
docker rm is218-first-qr
```

Open `njit.png`. The container exits successfully after creating the image. Explore stopped containers, replacement containers, automatic removal, bind mounts, and named volumes in the [QR scenarios](book/labs/qr-scenarios.md).

## Try Apache in the background

```bash
docker run -d --name is218-httpd -p 127.0.0.1:8082:80 httpd:2.4-alpine
docker exec is218-httpd sh -c 'printf "<h1>Hello IS218</h1>\n" > /usr/local/apache2/htdocs/index.html'
docker logs is218-httpd
```

Open [Apache locally](http://localhost:8082), then `docker stop is218-httpd` and `docker rm is218-httpd`. The [Apache lab](book/labs/httpd-lifecycle.md) includes foreground execution, interactive shells, `docker commit`, image tags, and a reproducible Dockerfile.

## Run QR + Apache together

```bash
docker compose up --build -d
docker compose ps -a
```

Open [the QR gallery](http://localhost:8080). `qr` should exit with code 0; `gallery` should stay running. If port 8080 is occupied, use `GALLERY_PORT=18080 docker compose up --build -d` and open port 18080 instead. Stop with `docker compose down`, which retains generated files. **`docker compose down -v` deletes the project's QR volume and files.**

## Book and teaching materials

The [15-chapter table of contents](book/index.md) moves from installation and first containers through image building, storage, networking, Compose, testing, security, delivery, troubleshooting, and a capstone. Also included:

- [Guided labs and deliverables](book/labs/index.md).
- [Command reference](book/appendices/command-reference.md), [glossary](book/appendices/glossary.md), and [review answers](book/appendices/review-answers.md).
- [Instructor guide](book/instructor-guide.md) with pacing and assessment.
- A working [web + Redis example](examples/compose-counter/README.md).

## Check, preview, and export

Students can read everything on GitHub without installing documentation tools. Contributors can run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-docs.txt
python -m unittest discover -s tests -v
python scripts/check_book.py
python -m mkdocs build --strict
python scripts/export_book.py
python -m mkdocs serve
```

The export creates `dist/is218-docker-book.md`, a single-document edition. CI also produces the searchable HTML book and a downloadable artifact. For native PowerShell, activate with `.venv\Scripts\Activate.ps1`; Chapter 2 covers shell differences.

## GitHub Actions and Docker Hub

The verified classroom image is [kaw393939/is218_docker:v1.0.0](https://hub.docker.com/r/kaw393939/is218_docker/tags). The [successful publishing run](https://github.com/kaw393939/is218_docker/actions/runs/47406665517) traces source commit `81ea171` through every quality gate to a published Linux AMD64 image. The how-to records the exact digest and a successful pull-and-run check.

Follow the [worked publishing how-to](book/labs/publishing-howto.md) for this repository, or use the [publishing command cheat sheet](book/appendices/publishing-cheat-sheet.md) during class.

The [CI/CD chapter](book/chapters/13-ci-delivery.md) and [pipeline lab](book/labs/cicd-pipeline.md) show the complete setup: create a Docker Hub repository and access token, configure GitHub variables and secrets, inspect quality gates, publish a version, and pull the resulting image by digest.

Validation runs on pushes and pull requests. Python lint, application tests, documentation checks, real Docker demonstrations, and image vulnerability/secret scans form the quality gates. A Docker Hub release must pass validation and a scan of the exact image it pushes. HIGH and CRITICAL findings, including unfixed vulnerabilities, block publication. The workflow retains scan reports and a software bill of materials. Dependency updates are proposed through Dependabot.

For image publication, set repository variables `DOCKERHUB_USERNAME` and optionally `DOCKERHUB_REPOSITORY` (default `is218_docker`), plus the Actions secret `DOCKERHUB_TOKEN`. Then use a `v1.0.0`-style release tag or run the publishing workflow manually from `main`. Credentials are not needed to read the book, run the labs, or validate a pull request.

Run real container demonstrations with `bash scripts/smoke_test.sh` after starting Docker. It uses isolated temporary resources.

Based on [module7_is601](https://github.com/kaw393939/module7_is601), with original Git history preserved; see [ATTRIBUTION.md](ATTRIBUTION.md). Example image tags can receive updates; the book explains digests for release reproducibility.
