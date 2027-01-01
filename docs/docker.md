# Docker

Docker runs the platform on your computer without installing Python. It is optional: the version on GitHub Pages keeps working without it.

## Page and search

```bash
docker compose up --build
```

Open <http://localhost:8020>. To stop, press **Ctrl+C**.

## With the AI

```bash
docker compose --profile ai up --build
```

The first time downloads Ollama and the `qwen3.5:4b` model. After that, the model stays saved in a volume. While it downloads, the page only searches. When the `model` service finishes, reload the page.

To use another model:

```bash
PEV_MODEL=llama3.2:3b docker compose --profile ai up --build
```

## With an NVIDIA graphics card

Without this, the model runs on the processor and is slower. First install the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

```bash
docker compose -f compose.yaml -f compose.gpu.yaml --profile ai up --build
```

## The services

| Service | What it does |
|---|---|
| `app` | The page, the search and the questions to the model |
| `ollama` | Runs the model. Only with `--profile ai` |
| `model` | Downloads the model and stops. Only with `--profile ai` |

Only your computer can open the page, and the server does not run as root.

## Other commands

```bash
docker compose run --rm app show          # lists the studies
docker compose --profile ai down          # removes the containers
docker compose --profile ai down -v       # also removes the downloaded model
```

If you changed a record, use `--build` again, because the studies are inside the image.

## If it does not work

| What appears | What to do |
|---|---|
| `port is already allocated` or `address already in use` | Close the other `pev serve`, which uses the same port |
| `permission denied` when talking to Docker | Use `sudo`, or add your user to the `docker` group |
| The button for the AI in the browser still appears | The model is still downloading. Wait for the `model` service to finish and reload the page |
