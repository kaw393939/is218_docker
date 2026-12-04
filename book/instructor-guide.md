# Instructor guide

This book uses two complementary workloads. QR generation is a batch job whose process exits successfully; Apache is a server whose foreground process remains alive. Teaching both prevents the misconception that every exited container failed or that `-d` makes an application into a service.

## Suggested pacing

| Week | Reading | Classroom demonstration | Assessment |
| --- | --- | --- | --- |
| 1 | Chapters 1–4 | Client/daemon, first run, foreground/background, exited versus removed | Lab 1 and vocabulary |
| 2 | Chapters 5–8 | QR retention matrix, `exec`, `commit`, Dockerfile rebuild | QR and Apache labs |
| 3 | Chapters 9–11 | DNS, ports, QR/Apache Compose, optional Redis | Compose lab and bug report |
| 4 | Chapters 12–14 | Non-root/read-only containers, Actions gates, registry setup, vulnerability finding | Security and CI/CD labs |
| 5 | Chapter 15 | Student demonstrations and peer reproduction | Capstone rubric |

For a compressed module, assign installation before class, demonstrate the QR matrix and Apache lab together, and use the capstone as the final assessment. Registry accounts can require verification and may be subject to institutional rules; allow the credential-free pipeline option in Lab 6 when accounts are unavailable.

## Preparation checklist

Confirm that students can install a Linux-container engine and have enough disk space for downloads. Check current Docker Desktop terms against institutional arrangements. Windows machines need a working supported WSL2/Desktop configuration. Provide a Linux lab alternative when students cannot enable virtualization or install software.

Run application tests, strict book build, and `bash scripts/smoke_test.sh` before teaching. The script uses isolated temporary resources. Check that lab ports are free or demonstrate changing host-side ports. Do not ask students to delete unrelated Docker data to make a lab work.

The root project runs as UID 10001. Explain Linux bind-mount ownership before students encounter a permission error. A named volume initialized from the prepared `/data` directory is a simpler first success; then use a host bind mount to expose the different ownership model.

## Questions that reveal understanding

- A QR container exited 0. What should you inspect before deciding whether it worked?
- A PNG survives `stop` but disappears after `rm`. Where was it stored?
- A committed Apache image lacks mounted HTML. Why?
- Restarting a container does not show your rebuilt source. Which artifact did it start from?
- A database container is running but requests fail. What evidence distinguishes startup from readiness?
- Tests pass, but the vulnerability gate fails. Why is the release blocked, and what should be repaired?

Ask for predictions before commands. A student who can describe a result before running it has a stronger model than one who only repeats the observed output.

## Feedback and assessment

Use the [capstone rubric](chapters/15-capstone.md). Award persistence points only when the student replaces or removes a container and identifies the surviving storage. Award reproducibility points when source plus Dockerfiles and configuration recreate the result. A working `commit` demonstration is required, followed by an explanation of why maintained projects need a recorded build process.

Students should explain pipeline gates rather than just showing a green badge. A blocked release can be a useful security lesson if the report, remediation plan, and policy are correct. Do not normalize bypassing scanners, silencing failures, or committing credentials to complete an assignment.

The [review answers](appendices/review-answers.md) are public self-study material. For graded assessment, vary the URL, output path, port, mount type, or failure condition and ask for fresh reasoning.

[Contents](index.md) · [Labs](labs/index.md)
