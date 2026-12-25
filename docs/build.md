# Build the images
<!-- agent-hint
covers: The build order, the build commands for CPU, CUDA and ROCm images, and the build arguments.
source: base/Dockerfile, base/Dockerfile.cuda, base/Dockerfile.rocm, vosk/Dockerfile, fasterwhisper/Dockerfile.cuda, onnx-asr/Dockerfile.cuda
generated: no
verify: python3 docs/check_examples.py
see: images.md
-->

This page shows how to build an image from this repository.

## Build order

Each engine image starts from the base image whose tag is the `TAG` build argument.
The default is `alpha`. For another tag, pass `--build-arg TAG=<tag>`.
Build the base image first: `base/Dockerfile`, `base/Dockerfile.cuda` or `base/Dockerfile.rocm`.

## Use the prerelease packages

Pass `--build-arg ALPHA=true` to the engine images.
Most Dockerfiles have `ALPHA=false` as the default, which calls pip without `--pre`.
The ONNX ASR images install the `dev` branch of the server with each value of `ALPHA`.
`ovos-stt-http-server` 0.1.4 on PyPI requires `ovos-plugin-manager` below 1.0.0.
`ovos-stt-plugin-fasterwhisper` 0.4.0 requires `ovos-plugin-manager` 2.1.0 or later.
pip cannot install these two releases together.

The ROCm images of Whisper, MyNorthAI and Catalan Whisper pin `combo-lock` to 0.2.6.
With this pin, pip installs a server that needs `ovos-plugin-manager` below 1.0.0, with each value of `ALPHA`.
The HiTZ image does not build, because the NeMo plugin needs a later `combo-lock` than the pin.
The NeMo image does not build with `ALPHA=true` for the same reason.
With `ALPHA=false`, pip can install only release 0.0.1 of the server in the NeMo image.
The NeMo plugin needs `ovos-plugin-manager` 2.1.1 or later, and the later stable releases of the server need a version below 1.0.0.
Release 0.0.1 has no `/status` page, reads no setting of the engine, and does not declare the `flask` package that it imports.

## Build commands

Run the commands in the root of the repository. `podman buildx build` takes the same arguments.

CPU:

```bash
docker buildx build base/ -t smartgic/ovos-stt-server-base:alpha
docker buildx build vosk/ -t smartgic/ovos-stt-server-vosk:alpha --build-arg ALPHA=true --build-arg BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
```

NVIDIA CUDA:

```bash
docker buildx build base/ -f base/Dockerfile.cuda -t smartgic/ovos-stt-server-base-cuda:alpha
docker buildx build fasterwhisper/ -f fasterwhisper/Dockerfile.cuda -t smartgic/ovos-stt-server-fasterwhisper-cuda:alpha --build-arg ALPHA=true
```

AMD ROCm:

```bash
docker buildx build base/ -f base/Dockerfile.rocm -t smartgic/ovos-stt-server-base-rocm:alpha
docker buildx build whisper/ -f whisper/Dockerfile.rocm -t smartgic/ovos-stt-server-whisper-rocm:alpha --build-arg ALPHA=true
```

The ONNX ASR images are for `linux/amd64` only.

```bash
docker buildx build --platform linux/amd64 base/ -t smartgic/ovos-stt-server-base:alpha
docker buildx build --platform linux/amd64 onnx-asr/ -t smartgic/ovos-stt-server-onnx-asr:alpha --build-arg ALPHA=true
docker buildx build --platform linux/amd64 base/ -f base/Dockerfile.cuda -t smartgic/ovos-stt-server-base-cuda:alpha
docker buildx build --platform linux/amd64 onnx-asr/ -f onnx-asr/Dockerfile.cuda -t smartgic/ovos-stt-server-onnx-asr-cuda:alpha --build-arg ALPHA=true
```

## Run your build

The CPU and CUDA compose files set `pull_policy: always`, so `up` pulls the image from the registry.
Start your own build with `docker run`. Change the host port and the image name as necessary.

```bash
docker run -d -p 8081:8080 smartgic/ovos-stt-server-vosk:alpha
```

## Build arguments

| Argument | Default | Effect |
|---|---|---|
| `ALPHA` | `false` | `true` lets pip install prereleases, and takes some plugins from their repositories. |
| `TAG` | `alpha` | Tag of the base image of an engine image. |
| `BUILD_DATE` | `unknown` | Image label with the build date. |
| `VERSION` | `unknown` | Image label with the version. |
| `USER` | `ovos` | User in the image. |
| `ONNXRUNTIME_GPU_REF` | `1.29.0` | Version of `onnxruntime-gpu` in the ONNX ASR CUDA image. |
| `ONNXRUNTIME_GPU_INDEX` | `https://aiinfra.pkgs.visualstudio.com/PublicPackages/_packaging/onnxruntime-cuda-12/pypi/simple/` | Package index that has this version. |

These Dockerfiles have `ALPHA=true` as the default: `whisper/Dockerfile`, `whisper/Dockerfile.rocm`, `project-aina-whisper/Dockerfile.cuda` and `project-aina-whisper/Dockerfile.rocm`.

The ONNX ASR, Whisper, MyNorthAI, Catalan Whisper, HiTZ and NeMo images always install at least one package from a git repository.

## ONNX Runtime for CUDA

ONNX Runtime 1.27 and later on PyPI are built for CUDA 13.
The CUDA base image has CUDA 12, and the CUDA 12 builds are in the package feed of the ONNX Runtime project.
This feed has versions up to 1.29.0.

Version 1.29.0 loads with the CUDA 12.9.2 of `base/Dockerfile.cuda`. It does not load with CUDA 12.6.3.
The build stops if the CUDA provider of ONNX Runtime does not fit the CUDA libraries of the base image.
Without this check, ONNX Runtime uses the CPU and only writes a warning.

For a CUDA 13 base image, set `ONNXRUNTIME_GPU_INDEX` to `https://pypi.org/simple/` and `ONNXRUNTIME_GPU_REF` to a release from PyPI.

---
[← Prev](client.md) · [Home](index.md)
