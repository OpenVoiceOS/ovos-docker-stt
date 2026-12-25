# Run the servers
<!-- agent-hint
covers: The compose files, the .env variables, the volumes, updates, logs and the removal of a broken ONNX model.
source: .env, docker-compose.yml, docker-compose.cuda.yml, docker-compose.rocm.yml, onnx-asr/cpu.conf, onnx-asr/gpu.conf
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, images.md
-->

This page shows how to start, update and examine the servers.

## Start a stack

There is one compose file for each hardware type. Select the file for your hardware.
The registry has no ROCm images, so compose builds them.
Before you use `docker-compose.rocm.yml`, [build the ROCm base image](build.md#build-commands).
The HiTZ image does not build, so give the names of the other ROCm services to `up`, for example `ovos_stt_whisper_rocm`.

```bash
docker compose up -d
docker compose -f docker-compose.cuda.yml up -d
docker compose -f docker-compose.rocm.yml up -d ovos_stt_whisper_rocm
  # Or:
podman-compose up -d
```

To start one server, add its service name.

```bash
docker compose up -d ovos_stt_vosk
```

To limit the number of images that are pulled at the same time, use `--parallel`.

```bash
docker compose --parallel 3 up -d
```

## The `.env` file

| Variable | Value in the repository | Use |
|---|---|---|
| `CONFIG_FOLDER` | `~/ovos-tts-stt/config` | Host folder with the `mycroft.conf` of the servers, mounted read-only |
| `OVOS_USER` | `ovos` | User name in the container paths |
| `TZ` | `America/Montreal` | Time zone of the containers |
| `VERSION` | `alpha` | Image tag, and the `TAG` build argument of the ONNX ASR services |

Set `TZ` to your time zone.
Change `OVOS_USER` only for images that you build with another user.

## Volumes

Named volumes keep files when a container is made again.
Paths are below `/home/ovos` in the container.

| Compose file | Service | Volume | Path |
|---|---|---|---|
| `docker-compose.yml` | `ovos_stt_fasterwhisper` | `ovos_stt_fasterwhisper_cache` | `.cache` |
| `docker-compose.yml` | `ovos_stt_vosk` | `ovos_stt_vosk_cache` | `.local/share/vosk` |
| `docker-compose.yml` | `ovos_stt_citrinet` | `ovos_stt_citrinet_cache` | `.cache` |
| `docker-compose.yml` | `ovos_stt_onnx_asr` | `ovos_stt_onnx_asr_cache` | `.cache` |
| `docker-compose.cuda.yml` | `ovos_stt_mynorthai` | `ovos_stt_mynorthai_cache` | `.local/share` |
| `docker-compose.cuda.yml` | `ovos_stt_fasterwhisper` | `ovos_stt_fasterwhisper_cache` | `.cache` |
| `docker-compose.cuda.yml` | `ovos_stt_onnx_asr` | `ovos_stt_onnx_asr_cache` | `.cache` |
| `docker-compose.rocm.yml` | `ovos_stt_mynorthai_rocm` | `ovos_stt_aina_whisper_cache` | `.cache` |
| `docker-compose.rocm.yml` | `ovos_stt_aina_whisper_rocm` | `ovos_stt_aina_whisper_cache` | `.cache` |
| `docker-compose.rocm.yml` | `ovos_stt_hitz_rocm` | `ovos_stt_hitz_cache` | `.cache` |
| `docker-compose.rocm.yml` | `ovos_stt_whisper_rocm` | `ovos_stt_whisper_cache` | `.cache` |

The compose files also mount a `gradio_cached_examples` volume for each service.

Two services do not keep their model in a volume, so a new container downloads it again:

- `ovos_stt_mynorthai` (CUDA): the volume is at `.local/share`, and the Whisper plugin downloads through `transformers` into `.cache`.
- `ovos_stt_hitz_rocm`: the NeMo plugin downloads the model into `.local/share`, and the volume is at `.cache`.

## Update a stack

The services in `docker-compose.yml` and `docker-compose.cuda.yml` set `pull_policy: always`.
Run `up` again to pull the image of the same tag and make the container again.

```bash
docker compose up -d
  # Or:
podman-compose up -d
```

To run another tag, change `VERSION` in `.env`.
The ROCm services set no `pull_policy`.

## Logs and checks

Ask a server for its status. Use the host port of the service.

```bash
curl -s http://localhost:8080/status
```

Read the logs of all services, or of one container.

```bash
docker compose logs -f --tail 200
docker logs -f --tail 200 ovos_stt_fasterwhisper
  # Or:
podman-compose logs -n -f --tail 200
podman logs -f --tail 200 ovos_stt_fasterwhisper
```

Open a shell in a container, or read its CPU and memory use.

```bash
docker exec -ti ovos_stt_fasterwhisper bash
docker stats -a --no-trunc
```

For more detail in the logs, set the `OVOS_DEFAULT_LOG_LEVEL` environment variable of the service.
The server does not read the `log_level` key of `mycroft.conf`.
The variable works on an image that you build with `ALPHA=true`, and on an ONNX ASR image that you build.
It has no effect on the Vosk, Faster Whisper, Chromium, Citrinet and MyNorthAI images in the registry, which hold an older server.
The ROCm images of Whisper, MyNorthAI and Catalan Whisper are different: the variable has no effect on them.
It also has no effect on a server of another engine built with `ALPHA=false`, except the NeMo server.
These servers set their own log level, `ERROR`.

Put this text in `docker-compose.override.yml`, next to `docker-compose.yml`. Use the service name of your server.

```yaml
services:
  ovos_stt_vosk:
    environment:
      OVOS_DEFAULT_LOG_LEVEL: DEBUG
```

Then make the container again.

```bash
docker compose up -d ovos_stt_vosk
```

With `-f docker-compose.cuda.yml` or `-f docker-compose.rocm.yml`, add a second `-f` with the name of your override file.

Check that your `mycroft.conf` is valid JSON.

```bash
jq . ~/ovos-tts-stt/config/mycroft.conf
```

## Remove an incomplete ONNX ASR model

An ONNX ASR image that you build installs the plugin from its repository.
When a model does not load, that code downloads the files that a download started and did not finish.
It can do this only when the download left its records in the model directory.
If the server still stops with `ModelFileNotFoundError` at each start, remove the model directory.

The directory is in the `ovos_stt_onnx_asr_cache` volume.
The CUDA image uses `ovos_stt_plugin_onnxasr_gpu`, and the CPU image uses `ovos_stt_plugin_onnxasr`.
Stop the service, remove the directory with a temporary container, then start the service.

```bash
docker compose stop ovos_stt_onnx_asr
docker run --rm -v ovos_stt_onnx_asr_cache:/cache docker.io/library/alpine rm -rf /cache/ovos_stt_plugin_onnxasr/nemo-parakeet-tdt-0.6b-v3
docker compose up -d ovos_stt_onnx_asr
```

For the CUDA service, add `-f docker-compose.cuda.yml` to the two compose commands and use the `_gpu` directory.

```bash
docker compose -f docker-compose.cuda.yml stop ovos_stt_onnx_asr
docker run --rm -v ovos_stt_onnx_asr_cache:/cache docker.io/library/alpine rm -rf /cache/ovos_stt_plugin_onnxasr_gpu/nemo-parakeet-tdt-0.6b-v3
docker compose -f docker-compose.cuda.yml up -d ovos_stt_onnx_asr
```

With Podman, use `podman-compose` and `podman run` with the same arguments.

---
[← Prev](images.md) · [Home](index.md) · [Next →](configuration.md)
