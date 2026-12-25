# Images
<!-- agent-hint
covers: Each compose service and Dockerfile, with its image name, host port, STT engine and limits.
source: docker-compose.yml, docker-compose.cuda.yml, docker-compose.rocm.yml, onnx-asr/Dockerfile, deepgram/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: run.md, configuration.md
-->

This page helps you select a server.
It lists each compose service, the Dockerfiles that have no service, and the limits of each engine.

The compose files name images under [`docker.io/smartgic`](https://hub.docker.com/u/smartgic).
The tag is the `VERSION` value in `.env`.
Inside the container, each server listens on port 8080.

## CPU services

These services are in `docker-compose.yml`.

| Service | Image | Host port | Engine | Dockerfile |
|---|---|---|---|---|
| `ovos_stt_fasterwhisper` | `ovos-stt-server-fasterwhisper` | 8080 | `ovos-stt-plugin-fasterwhisper` | `fasterwhisper/Dockerfile` |
| `ovos_stt_vosk` | `ovos-stt-server-vosk` | 8081 | `ovos-stt-plugin-vosk` | `vosk/Dockerfile` |
| `ovos_stt_chromium` | `ovos-stt-server-chromium` | 8082 | `ovos-stt-plugin-chromium` | `chromium/Dockerfile` |
| `ovos_stt_deepgram` | `ovos-stt-server-deepgram` | 8083 | `ovos-stt-plugin-deepgram` | `deepgram/Dockerfile` |
| `ovos_stt_citrinet` | `ovos-stt-server-citrinet` | 8084 | `ovos-stt-plugin-citrinet` | `citrinet/Dockerfile` |
| `ovos_stt_onnx_asr` | `ovos-stt-server-onnx-asr` | 8085 | `ovos-stt-plugin-onnx-asr` | `onnx-asr/Dockerfile` |

The `ovos_stt_deepgram` service has no `build` key, so `docker compose build` does not build it.

## NVIDIA CUDA services

These services are in `docker-compose.cuda.yml`.
Configure your container engine for NVIDIA GPUs before you start them.
The Faster Whisper and MyNorthAI images in the registry contain no configuration file, so they use the CPU until your `mycroft.conf` sets `use_cuda` to `true` in the section that `stt.module` names.
The MyNorthAI image in the registry runs the engine `ovos-stt-plugin-MyNorthAI`. The table shows the engine of the Dockerfile.

| Service | Image | Host port | Engine | Dockerfile |
|---|---|---|---|---|
| `ovos_stt_mynorthai` | `ovos-stt-server-mynorthai-cuda` | 8084 | `ovos-stt-plugin-whisper` | `mynorthai/Dockerfile.cuda` |
| `ovos_stt_fasterwhisper` | `ovos-stt-server-fasterwhisper-cuda` | 8080 | `ovos-stt-plugin-fasterwhisper` | `fasterwhisper/Dockerfile.cuda` |
| `ovos_stt_onnx_asr` | `ovos-stt-server-onnx-asr-cuda` | 8085 | `ovos-stt-plugin-onnx-asr` | `onnx-asr/Dockerfile.cuda` |

`ovos_stt_fasterwhisper` and `ovos_stt_onnx_asr` have the same service name, container name and port as the CPU services.
Run the CPU variant or the CUDA variant of each, not the two together.
`ovos_stt_mynorthai` uses the same host port as the CPU service `ovos_stt_citrinet`.

## AMD ROCm services

These services are in `docker-compose.rocm.yml`.
They pass `/dev/kfd` and `/dev/dri` to the container.

| Service | Image | Host port | Engine | Dockerfile |
|---|---|---|---|---|
| `ovos_stt_mynorthai_rocm` | `ovos-stt-server-mynorthai-rocm` | 9081 | `ovos-stt-plugin-whisper` | `mynorthai/Dockerfile.rocm` |
| `ovos_stt_aina_whisper_rocm` | `ovos-stt-server-aina-whisper-rocm` | 9082 | `ovos-stt-plugin-whisper` | `project-aina-whisper/Dockerfile.rocm` |
| `ovos_stt_hitz_rocm` | `ovos-stt-server-hitz-rocm` | 9083 | `ovos-stt-plugin-nemo` | `hitz/Dockerfile.rocm` |
| `ovos_stt_whisper_rocm` | `ovos-stt-server-whisper-rocm` | 9080 | `ovos-stt-plugin-whisper` | `whisper/Dockerfile.rocm` |

The compose file sets `HSA_OVERRIDE_GFX_VERSION` to `11.0.0`, a value for an AMD Radeon RX 7600 XT.
Change it to fit your GPU.

## Dockerfiles with no compose service

No compose file starts these images. Start one with `docker run`, after you [build it](build.md).

| Dockerfile | Engine | Hardware |
|---|---|---|
| `mynorthai/Dockerfile` | `ovos-stt-plugin-whisper` | CPU |
| `whisper/Dockerfile` | `ovos-stt-plugin-whisper` | CPU |
| `project-aina-whisper/Dockerfile.cuda` | `ovos-stt-plugin-whisper` | NVIDIA CUDA |
| `whisper/Dockerfile.cuda` | `ovos-stt-plugin-whisper` | NVIDIA CUDA |
| `nemo/Dockerfile.rocm` | `ovos-stt-plugin-nemo` | AMD ROCm |
| `fasterwhisper/Dockerfile.rocm` | `ovos-stt-plugin-fasterwhisper` | AMD ROCm |

The `mynorthai` images load a Portuguese model, `project-aina-whisper` a Catalan model and `hitz` a Basque model.

## Engine limits

| Engine | Limit |
|---|---|
| Faster Whisper | The model name in each image that you build is one that `faster-whisper` rejects. The images in the registry contain no model name and use the default model of the plugin. See [Configuration](configuration.md#faster-whisper-model-name). |
| Chromium | The plugin sends the audio to the Google speech API with a built-in key. You can set your own `key`. |
| Deepgram | The plugin needs your API key. Without `stt.ovos-stt-plugin-deepgram.key`, it stops with `Api key for deepgram not set in mycroft.conf`. With the image in the registry, also [set `stt.module`](configuration.md#keys-outside-the-engine-section) to `ovos-stt-plugin-deepgram`. |
| MyNorthAI on a CPU | `mynorthai/cpu.conf` sets `use_cuda` to `true`. Without a GPU, the plugin logs an error and uses the CPU. |

## Build and architecture limits

- **Deepgram build.** PyPI has no `ovos-stt-plugin-deepgram` package. Build this image with `ALPHA=true`, which installs the plugin from its repository.
- **HiTZ and NeMo builds.** The HiTZ image does not build, and the NeMo image does not build with `ALPHA=true`. See [Build the images](build.md#use-the-prerelease-packages).
- **ONNX ASR.** The two images are for `linux/amd64` only. The build stops on another architecture.
- **Faster Whisper on arm64.** [Issue #16](https://github.com/OpenVoiceOS/ovos-docker-stt/issues/16) asks for a `linux/arm64` image.

---
[← Prev](index.md) · [Home](index.md) · [Next →](run.md)
