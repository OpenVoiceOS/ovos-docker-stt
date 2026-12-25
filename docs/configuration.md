# Configuration
<!-- agent-hint
covers: How the image configuration and the mounted mycroft.conf combine, and the model that each image sets.
source: fasterwhisper/cpu.conf, fasterwhisper/gpu.conf, onnx-asr/cpu.conf, onnx-asr/gpu.conf, whisper/gpu.conf, hitz/gpu.conf, .env
generated: no
verify: python3 docs/check_examples.py
see: run.md, images.md
-->

This page shows how to change the model or an engine setting of a server.

## Where the settings come from

An image that you build with `ALPHA=true` reads the section of its engine, `stt.<plugin name>`.
The images in the registry, except the ONNX ASR images, hold an older server: they read the section that `stt.module` names.
An ONNX ASR image that you build reads the section of its engine with each value of `ALPHA`.
The ROCm images of Whisper, MyNorthAI and Catalan Whisper are different: they read the section that `stt.module` names, with each value of `ALPHA`.
Two files set the section of an engine:

1. `/etc/mycroft/mycroft.conf`, which some images contain.
2. `~/.config/mycroft/mycroft.conf`, which is the `mycroft.conf` in your `CONFIG_FOLDER`.

Your file has priority, key by key. A key that you do not set keeps the value of the image.
The compose files mount one folder into all services.
Thus one section applies to every service that uses that engine.
For example, `stt.ovos-stt-plugin-whisper.model` changes the Whisper, MyNorthAI and Catalan Whisper servers.

### Keys outside the engine section

Each image names its engine on the command line.
On a server that reads the section of its engine, the `stt.module` key selects nothing.
A server of another engine built with `ALPHA=false`, the ROCm images of Whisper, MyNorthAI and Catalan Whisper, and the images in the registry except ONNX ASR, read the section that `stt.module` names.
For such a server, set `stt.module` to the engine of the image.
One `stt.module` value in your file applies to all services.
The NeMo server built with `ALPHA=false` is different: it reads no engine section.
The global `lang` key is the language of a request that has no `lang` parameter.
The Vosk, Faster Whisper CPU, Deepgram and MyNorthAI images in the registry ignore this key for a request: they use `en-us`. Send `lang` in each request to them.

### Apply a change

Edit `~/ovos-tts-stt/config/mycroft.conf`, then restart the service.

```bash
docker compose restart ovos_stt_fasterwhisper
```

## Faster Whisper model name

`faster-whisper` accepts its own model names, for example `medium` or `large-v3-turbo`.
It also accepts a Hugging Face repository identifier or a local path.
An image that you build sets `whisper-medium` or `whisper-large-v3-turbo`, and `faster-whisper` rejects these two names with `Invalid model size`.
The Faster Whisper images in the registry contain no configuration file. They use the default model of the plugin until your file sets `stt.module` and a `model`.
The CPU image in the registry accepts only the names from `tiny` to `large-v3`. It rejects `large-v3-turbo`, a repository identifier and a local path.
With `stt.module` set, the other servers in the registry that share the folder, except ONNX ASR, read this section too. Give them another `CONFIG_FOLDER`.
Set a valid name in your `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-fasterwhisper",
    "ovos-stt-plugin-fasterwhisper": {
      "model": "medium"
    }
  }
}
```

Without an NVIDIA GPU, keep the CPU image and its default `compute_type`, `int8`.

## What each image sets

| File | Used by | `model` | Other keys |
|---|---|---|---|
| `fasterwhisper/cpu.conf` | `fasterwhisper` CPU | `whisper-medium` | `beam_size`: `5`, `cpu_threads`: `4` |
| `fasterwhisper/gpu.conf` | `fasterwhisper` CUDA and ROCm | `whisper-large-v3-turbo` | `use_cuda`: `true`, `compute_type`: `"float16"`, `beam_size`: `5`, `cpu_threads`: `4` |
| `onnx-asr/cpu.conf` | `onnx-asr` CPU | `nemo-parakeet-tdt-0.6b-v3` | `model_dir`: `"/home/ovos/.cache/ovos_stt_plugin_onnxasr"`, `quantization`: `"int8"` |
| `onnx-asr/gpu.conf` | `onnx-asr` CUDA | `nemo-parakeet-tdt-0.6b-v3` | `model_dir`: `"/home/ovos/.cache/ovos_stt_plugin_onnxasr_gpu"`, `providers`: `["CUDAExecutionProvider", "CPUExecutionProvider"]` |
| `whisper/cpu.conf` | `whisper` CPU | `openai/whisper-large-v3-turbo` | `use_cuda`: `false` |
| `whisper/gpu.conf` | `whisper` CUDA and ROCm | `openai/whisper-large-v3-turbo` | `use_cuda`: `true` |
| `mynorthai/cpu.conf` | `mynorthai` CPU | `my-north-ai/whisper-small-v3-pt` | `use_cuda`: `true` |
| `mynorthai/gpu.conf` | `mynorthai` CUDA and ROCm | `my-north-ai/whisper-large-v3-pt` | `use_cuda`: `true` |
| `project-aina-whisper/gpu.conf` | `project-aina-whisper` CUDA and ROCm | `projecte-aina/whisper-large-v3-ca-3catparla` | `use_cuda`: `true` |
| `hitz/gpu.conf` | `hitz` ROCm | `stt_eu_conformer_ctc_large` | `use_cuda`: `true` |
| `nemo/gpu.conf` | `nemo` ROCm | not set | `use_cuda`: `true` |

The table describes the images that you build. The Faster Whisper and MyNorthAI images in the registry contain no configuration file.
The Chromium, Citrinet, Deepgram and Vosk images contain no configuration file.
The NeMo, Citrinet and Vosk plugins select a model from the language when `model` is not set.

For all keys of an engine, read the documentation of its plugin.

| Engine | Plugin repository |
|---|---|
| Faster Whisper | [ovos-stt-plugin-fasterwhisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-fasterwhisper) |
| ONNX ASR | [ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr) |
| Whisper | [ovos-stt-plugin-whisper](https://github.com/TigreGotico/ovos-stt-plugin-whisper) |
| Vosk | [ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk) |
| Citrinet | [ovos-stt-plugin-citrinet](https://github.com/OpenVoiceOS/ovos-stt-plugin-citrinet) |
| NeMo | [ovos-stt-plugin-nemo](https://github.com/OpenVoiceOS/ovos-stt-plugin-nemo) |
| Chromium | [ovos-stt-plugin-chromium](https://github.com/OpenVoiceOS/ovos-stt-plugin-chromium) |
| Deepgram | [ovos-stt-plugin-deepgram](https://github.com/OpenVoiceOS/ovos-stt-plugin-deepgram) |

## ONNX ASR model directories

The plugin keeps each model in a folder below `model_dir`.
The CPU image and the CUDA image have different directories, because they load different files.
The CPU image loads the `int8` files, and the CUDA image loads the full-precision files.

If you change `quantization`, give that configuration its own `model_dir`.
If you build the images with a user other than `ovos`, change `model_dir` in the two `.conf` files.
Do not set `model_dir` in your `mycroft.conf`, because that value applies to the two images.

---
[← Prev](run.md) · [Home](index.md) · [Next →](client.md)
