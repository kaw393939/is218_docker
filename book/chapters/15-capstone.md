# 15. Capstone: deliver and explain a containerized project

## Learning goals

Combine the book's skills into a reproducible submission, prove persistence with evidence, and explain how commands relate to processes, images, networks, and storage.

## Project brief

Create a small course information gallery. Generate QR codes for three public educational URLs with the provided Python application. Serve them through Apache. Customize a separate Apache welcome page that explains what the links are for. A teammate should be able to clone your submission, follow your README, and reproduce both demonstrations.

Keep the QR job and HTTP server as separate services. Use a named volume for QR output, mount it read-only in the gallery, and publish only the HTTP port on loopback. The QR job should run as a non-root user. Do not encode private data, commit credentials, or expose a database to the host merely to make service-to-service communication work.

## Required demonstrations

1. **Lifecycle:** run Apache attached in the foreground, then detached in the background; show `ps`, `logs`, `exec`, `stop`, `start`, and `rm` and explain each result.
2. **Live changes and images:** use `exec` to edit a page in an unmounted container path, inspect it with `diff`, `commit` it into a new image, and recreate the page from that image. Then implement the same change using a Dockerfile.
3. **Ephemeral storage:** create a QR file in a container layer, stop and inspect it, remove the container, and show a replacement has no such file.
4. **Persistence:** generate files on a named volume, remove the writing container, attach another container, and verify the same files still exist. Explain which cleanup would delete them.
5. **Compose:** start the QR/gallery project, generate another file with a one-off job, and show the browser can retrieve it after container recreation.
6. **Verification:** provide successful application tests, a negative test with an appropriate nonzero status, and a diagram of processes, mounts, and ports.

## Deliverables

- Your GitHub repository URL and a README with prerequisites and copyable commands.
- Source code, dependency versions, Dockerfiles, Compose configuration, and a non-secret environment example.
- A short lab journal with predictions and observed results. Include the actual container, image, and volume names.
- A two-minute demonstration or equivalent annotated screenshots, including one failure and diagnosis.
- A cleanup section that distinguishes removing containers from deleting project data.

Use a clean working directory to test your instructions. The strongest demonstration is another student successfully following them. Screenshots alone are incomplete if they omit the commands or hide a manual change needed to make the program work.

## Assessment rubric

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Container and image lifecycle | 20 | Correct commands, foreground/background explanation, `exec` and `commit` demonstration |
| Ephemeral and persistent files | 25 | Before/after replacement evidence, correct mounts, accurate deletion explanation |
| Repeatable builds | 15 | Working Dockerfiles, explicit dependencies, customized Apache image |
| Compose integration | 15 | QR job completes, gallery serves files, data survives recreation |
| Testing and diagnosis | 15 | Success/failure tests, useful logs/statuses, reasoned fix |
| Communication and cleanup | 10 | Teammate-ready README, diagram, accurate scoped cleanup |
| **Total** | **100** | |

## Extension choices

Choose one after meeting the core requirements: back up and restore the named volume; adapt the web/Redis counter with a new route; build and inspect a multi-platform image; or use a registry to distribute an image under both a version tag and recorded digest. Explain what new uncertainty the extension introduces and how you tested it.

Publishing a real image is a deliberate distribution step. Remove private files from the build context, review image history and metadata, and authenticate using your own registry account. Keep credentials out of your submission.

## Review

1. What evidence proves persistence across container replacement?
2. How do you recreate a live Apache edit reproducibly?
3. Why is the same tag insufficient to establish release identity?

[Contents](../index.md) · [Lab sequence](../labs/index.md) · [Review answers](../appendices/review-answers.md)
