# AGENTS.md

This repository builds container images for Open Voice OS speech-to-text servers.
Each engine image runs `ovos-stt-http-server` with one STT plugin. The repository holds no Python package.

## Map

| Path | Content |
|---|---|
| `base/` | Base images: `Dockerfile` (CPU), `Dockerfile.cuda`, `Dockerfile.rocm` |
| `<engine>/Dockerfile*` | One image for each engine and hardware type |
| `<engine>/*.conf` | `mycroft.conf` that the image copies to `/etc/mycroft/` |
| `docker-compose.yml` | CPU services, host ports 8080 to 8085 |
| `docker-compose.cuda.yml` | NVIDIA CUDA services |
| `docker-compose.rocm.yml` | AMD ROCm services, host ports 9080 to 9083 |
| `.env` | `CONFIG_FOLDER`, `OVOS_USER`, `TZ`, `VERSION` |
| `docs/` | Documentation, with `check_examples.py` |

Engines: `chromium`, `citrinet`, `deepgram`, `fasterwhisper`, `hitz`, `mynorthai`, `nemo`, `onnx-asr`, `project-aina-whisper`, `vosk`, `whisper`.

## Test and lint

The repository has no test. The workflow `.github/workflows/docs.yml` runs `docs/check_examples.py` on pushes and pull requests to `dev`.
`docs/check_examples.py` compares the tables in the README and `docs/` with the compose files, the Dockerfiles, the `.conf` files and `.env`.
It needs only the Python standard library.

```bash
python3 docs/check_examples.py
```

Run it after each change to one of those files.

## Rules

- `onnx-asr/Dockerfile` and `onnx-asr/Dockerfile.cuda` stop on an architecture other than `x86_64`.
- `onnx-asr/Dockerfile.cuda` stops if `onnxruntime-gpu` does not fit the CUDA libraries of the base image.
- The CPU and CUDA ONNX ASR images must keep different `model_dir` values: they load different model files.
- The `model_dir` values name `/home/ovos`. Change them if the image user changes.
- An engine image starts `FROM` the base image of its hardware type. The `TAG` build argument selects the tag, and its default is `alpha`.
