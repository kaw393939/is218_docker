# Guided lab sequence

Complete these labs in order. Use a lab journal with a prediction, command, observation, and explanation for each important step. Run cleanup after saving evidence. These times are estimates for beginners; installation and image downloads can add time.

| Lab | Reading | Time | Deliverable |
| --- | --- | --- | --- |
| 1. First container and lifecycle | Chapters 1–4 | 45–60 min | Verified engine, `hello-world`, interactive shell, running versus exited states |
| 2. [QR filesystem scenarios](qr-scenarios.md) | Chapters 5–8 | 60–90 min | Completed retention matrix, PNG files, named-volume evidence |
| 3. [Apache lifecycle and image creation](httpd-lifecycle.md) | Chapters 3–6, 9 | 60–90 min | Foreground/background server, live edit, commit snapshot, Dockerfile image |
| 4. Compose integration | Chapters 9–11 | 60 min | QR gallery, second generated file, data across `down`/`up` |
| 5. Security and diagnosis | Chapters 12, 14 | 60 min | Non-root read-only QR run, one intentional failure and its diagnosis |
| 6. [CI/CD and Docker Hub](cicd-pipeline.md) | Chapter 13 | 90–120 min | Green checks, explained security gate, published release or credential-free dry run |
| 7. Capstone | Chapter 15 | 2–4 hours | Reproducible repository and demonstration |

## Lab 1 acceptance criteria

Record `docker version`, `docker compose version`, and `docker context show`. Explain which output comes from the client and which requires the server. Run `hello-world`, then an Alpine shell. Show the difference between a running server container and a completed batch container using `ps -a`. Follow each chapter's scoped cleanup.

## Lab 4 acceptance criteria

Use the root Compose project. Show the finished `qr` service and running `gallery`, retrieve a PNG through HTTP, generate another with `docker compose run --rm qr`, and demonstrate persistence across `down` and `up`. Identify the actual volume name. Keep the named volume until you have saved your evidence; `down -v` deletes it.

As an extension, follow `examples/compose-counter/README.md` in the repository. Explain the web-to-Redis service name, why Redis has no host port, what readiness means, and why a healthcheck cannot guarantee Redis never fails later.

## Lab 5 acceptance criteria

Generate a PNG with a read-only container root filesystem and an explicitly writable `/data` mount. Confirm the UID, dropped capabilities, and output. Reproduce a chosen failure with a minimal command and diagnose it using state, logs, mounts, and ports as relevant. Remove the test resources; do not use a global prune.

## Submission standard

An observation such as “the page loaded” should name the URL, container, image, and relevant port. A persistence claim should identify what was removed and what remained. A pipeline claim should include the workflow run and explain which gate would block a release. Include command text with screenshots so others can reproduce your result.

[Contents](../index.md) · [Capstone rubric](../chapters/15-capstone.md)
