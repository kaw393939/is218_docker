# 11. Developing and testing containerized applications

## Learning goals

Choose between rebuilding and mounting source, test meaningful application behavior, verify a built image, and separate application failures from container configuration failures.

## Development has two feedback loops

The inner loop changes application code and checks its behavior. The outer loop packages that application and checks the runtime environment. A unit test can establish that invalid URLs are rejected; it cannot prove that your Dockerfile copied the right script or that the image user can write `/data`.

For local Python development, use a virtual environment rather than modifying the computer's system Python:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py --url https://www.njit.edu --output qr_codes/local.png
```

For Windows native PowerShell, activation is `.venv\Scripts\Activate.ps1`. See Chapter 2 if your policy or Python command differs. Python is optional on the host when working only with the Docker image.

The application tests exercise valid PNG output, invalid URLs, explicit paths, environment settings, and failures. Notice what makes these tests useful: they check observable results and statuses, rather than merely asserting that a function has the same name as its implementation.

## Rebuild deliberately

```bash
docker build -t is218-qr:dev .
docker run --rm is218-qr:dev --url https://www.njit.edu
```

After editing `main.py`, rebuild to include the new source. Existing containers still refer to the image they were created from. Assigning a tag to a new image does not replace those containers. Use a new `docker run` or reconcile a Compose service with `up --build`; a simple `docker restart` starts the original container again.

For a faster experiment, mount a single source file read-only over the image's copy:

```bash
docker run --rm --mount "type=bind,src=$(pwd)/main.py,dst=/app/main.py,readonly" is218-qr:dev --url https://www.python.org
```

This runs your local script with the image's installed packages. It does not install new requirements. A broad directory mount can hide other files that were present in the image, so a narrow mount is easier to reason about. Host permissions still matter.

## Test success and failure through the image

```bash
docker run --name is218-test-png is218-qr:dev --output /data/test.png
docker cp is218-test-png:/data/test.png ./test.png
docker inspect is218-test-png --format '{{.State.ExitCode}}'
docker rm is218-test-png
docker run --name is218-test-bad is218-qr:dev --url invalid
docker inspect is218-test-bad --format '{{.State.ExitCode}}'
docker rm is218-test-bad
```

Expected: a valid PNG and status 0, followed by status 2 for invalid input. Test an unwritable output directory as well. A log that says the program started is insufficient if no usable file was produced.

Run a diagnostic command independently of the application:

```bash
docker run --rm --entrypoint id is218-qr:dev
docker run --rm --entrypoint python is218-qr:dev -c 'import qrcode; print("dependency available")'
```

The first confirms the runtime user, and the second confirms a dependency is present. You are using another process in a new container, not modifying the image.

## Run the repository's integration checks

```bash
bash scripts/smoke_test.sh
```

The smoke test builds an isolated image and exercises real container behavior. It checks filesystem retention and removal, named volumes, Apache editing and snapshots, and the QR gallery. It cleans up its own temporary resources and never runs a global prune. Review scripts before running them on an engine with important workloads.

Testing on your current machine covers its current platform. A successful ARM64 image build on an Apple Silicon laptop does not by itself prove AMD64 compatibility. Record the platform, base image, and relevant dependency versions when reporting a failure.

## Exercise: a useful bug report

Choose a reversible failure: an invalid URL, an occupied host port, or a read-only output path. Write the exact command, expected result, observed result, exit code, and the smallest change that fixes it. Include `docker version` and the relevant image tag. Avoid posting credentials or unrelated machine details.

Cleanup only the named test containers above. Delete copied PNGs if no longer needed, and remove the `is218-qr:dev` image when finished with development.

## Review

1. Does rebuilding an image replace running containers?
2. What should an invalid-URL test verify?
3. Why test both native Python and the built image?

References: [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), [Python unittest](https://docs.python.org/3/library/unittest.html), [image build](https://docs.docker.com/reference/cli/docker/buildx/build/).

[Contents](../index.md) · [Next: Security and performance](12-security-performance.md)
