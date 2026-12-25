# ovos-docker-stt documentation
<!-- agent-hint
covers: The reading order of the documentation.
source: docker-compose.yml, docker-compose.cuda.yml, docker-compose.rocm.yml
generated: no
verify: cd docs && for f in $(grep -o '([^)]*\.md)' index.md | tr -d '()'); do test -f "$f" || exit 1; done
see: images.md
-->

Run an Open Voice OS speech-to-text server in a container, on the voice assistant or on another machine.
To install and start one server, follow the [README](../README.md).

| Page | What you get there |
|---|---|
| [Images](images.md) | Every service and Dockerfile, with its port, engine and limits |
| [Run the servers](run.md) | Compose files, `.env`, volumes, updates and logs |
| [Configuration](configuration.md) | The `mycroft.conf` of the servers and the model that each image loads |
| [Connect a voice assistant](client.md) | The client plugin settings and a test request |
| [Build the images](build.md) | Build order, commands and build arguments |
