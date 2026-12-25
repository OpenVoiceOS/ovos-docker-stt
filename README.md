# Open Voice OS speech-to-text containers
<!-- agent-hint
covers: What the images are, how to start one with docker compose or podman-compose, and where each topic is.
source: docker-compose.yml, .env, vosk/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This repository holds the Dockerfiles and compose files for [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) servers.
Each engine image runs [`ovos-stt-http-server`](https://github.com/OpenVoiceOS/ovos-stt-http-server) with one STT plugin.
The server answers over HTTP, so it can run on a different machine from the voice assistant.

## Install

You need Docker or rootless Podman, with `docker compose` or `podman-compose`.

```bash
git clone https://github.com/OpenVoiceOS/ovos-docker-stt.git
mkdir -p ~/ovos-tts-stt/config
cd ovos-docker-stt
```

## Quickstart

Start the Vosk server. It needs no configuration file.

```bash
docker compose up -d ovos_stt_vosk
  # Or:
podman-compose up -d ovos_stt_vosk
```

Ask the server for its status.
The server downloads a model on its first start or on its first request, so the first transcript can take longer.

```bash
curl http://localhost:8081/status
```

```json
{"status":"ok","plugin":"ovos-stt-plugin-vosk","gradio":false}
```

## Images in `docker-compose.yml`

| Service | Host port | STT engine | Where the audio is transcribed |
|---|---|---|---|
| `ovos_stt_fasterwhisper` | 8080 | `ovos-stt-plugin-fasterwhisper` | On your server |
| `ovos_stt_vosk` | 8081 | `ovos-stt-plugin-vosk` | On your server |
| `ovos_stt_chromium` | 8082 | `ovos-stt-plugin-chromium` | Google servers |
| `ovos_stt_deepgram` | 8083 | `ovos-stt-plugin-deepgram` | Deepgram servers, with your API key |
| `ovos_stt_citrinet` | 8084 | `ovos-stt-plugin-citrinet` | On your server |
| `ovos_stt_onnx_asr` | 8085 | `ovos-stt-plugin-onnx-asr` | On your server, `linux/amd64` only |

`docker-compose.cuda.yml` is for NVIDIA GPUs and `docker-compose.rocm.yml` is for AMD GPUs.

The Faster Whisper images in the registry use the default model of the plugin.
An image that you build names a model that `faster-whisper` rejects, so set a `model` before you start it.
[Configuration](docs/configuration.md#faster-whisper-model-name) shows the setting.

A Deepgram server needs your API key in `mycroft.conf`.
[Images](docs/images.md#engine-limits) names the key.

The compose files publish each port on all network interfaces.
The server asks for no credentials, so use these ports only on a network that you trust.

## Documentation

| Page | What you get there |
|---|---|
| [Images](docs/images.md) | Every service and Dockerfile, with its port, engine and limits |
| [Run the servers](docs/run.md) | Compose files, `.env`, volumes, updates and logs |
| [Configuration](docs/configuration.md) | The `mycroft.conf` of the servers and the model that each image loads |
| [Connect a voice assistant](docs/client.md) | The client plugin settings and a test request |
| [Build the images](docs/build.md) | Build order, commands and build arguments |
| [OVOS technical manual: STT server](https://openvoiceos.github.io/beta-technical-manual/stt-server/) | The server that runs in each image, and its HTTP API |

## Related projects

- [OpenVoiceOS/ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts): container images for text-to-speech servers.

## Support

- [Matrix channel](https://matrix.to/#/#openvoiceos:matrix.org)
- [Open Voice OS technical manual](https://openvoiceos.github.io/beta-technical-manual/)
- [Contribute to Open Voice OS](https://openvoiceos.github.io/beta-technical-manual/contributing/)
- [Report a bug in these images](https://github.com/OpenVoiceOS/ovos-docker-stt/issues)
