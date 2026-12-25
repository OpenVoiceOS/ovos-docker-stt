# Connect a voice assistant
<!-- agent-hint
covers: The settings of ovos-stt-plugin-server on the voice assistant, and a test request to a server.
source: docker-compose.yml, vosk/Dockerfile
generated: no
verify: grep -q '^curl .*localhost:8081/stt?lang=' docs/client.md && grep -q '"8081:8080"' docker-compose.yml
see: images.md, run.md
-->

This page connects a voice assistant to your servers.
The assistant uses [`ovos-stt-plugin-server`](https://github.com/OpenVoiceOS/ovos-stt-server-plugin) to send audio to them.

## Configure the assistant

Add this section to the `mycroft.conf` of the voice assistant, usually `~/.config/mycroft/mycroft.conf`.
Replace the address with the address of your server.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": [
        "http://192.168.1.227:8080/stt",
        "http://192.168.1.227:8081/stt"
      ]
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `urls` | none | The servers. The plugin tries them in order. |
| `timeout` | `5` | Seconds that the plugin waits for each server. |
| `verify_ssl` | `true` | Check the certificate of an `https` server. |

With no `urls`, the plugin sends the audio to public servers.
A key named `url` has priority over `urls`.
A large model on a CPU can need more time than the default `timeout`.

If all the servers fail, the plugin gives no transcript.
The `fallback_module` engine of the listener does not start in this case.
The [technical manual](https://openvoiceos.github.io/beta-technical-manual/stt-server/) explains why.

## Send a test request

An image that you build with `ALPHA=true`, and the ONNX ASR images, read raw PCM audio from the body of the request.
The defaults are a `sample_rate` of 16000 Hz and a `sample_width` of 2 bytes. Send one channel.
The ROCm images of Whisper, MyNorthAI and Catalan Whisper are different: they read a WAV file instead, with each value of `ALPHA`.
A server of another engine built with `ALPHA=false` also reads a WAV file.
The other images in the registry hold an older server, which reads a WAV file.

For a server that reads raw PCM:

```bash
curl --data-binary @speech.raw "http://localhost:8081/stt?lang=en-US"
```

For a server that reads a WAV file, for example the Vosk image in the registry:

```bash
curl --data-binary @speech.wav "http://localhost:8081/stt?lang=en-US"
```

The answer is the transcript as plain text.
The Vosk, Faster Whisper CPU, Deepgram and MyNorthAI images in the registry send it as a JSON string, in double quotes.
The interactive API page of the server is at `/docs` on the same port.
The NeMo server built with `ALPHA=false` has no such page.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](build.md)
