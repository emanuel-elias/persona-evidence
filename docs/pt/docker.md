# Docker

O Docker roda a plataforma no seu computador sem instalar o Python. Ele é opcional: a versão no GitHub Pages continua funcionando sem ele.

## Página e busca

```bash
docker compose up --build
```

Abra <http://localhost:8020>. Para parar, aperte **Ctrl+C**.

## Com a IA

```bash
docker compose --profile ai up --build
```

Na primeira vez, são baixados o Ollama e o modelo `qwen3.5:4b`. Depois, o modelo fica guardado em um volume. Enquanto ele baixa, a página só busca. Quando o serviço `model` terminar, recarregue a página.

Para usar outro modelo:

```bash
PEV_MODEL=llama3.2:3b docker compose --profile ai up --build
```

## Com placa de vídeo NVIDIA

Sem isso, o modelo roda no processador e fica mais lento. Instale antes o [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

```bash
docker compose -f compose.yaml -f compose.gpu.yaml --profile ai up --build
```

## Os serviços

| Serviço | O que faz |
|---|---|
| `app` | A página, a busca e as perguntas ao modelo |
| `ollama` | Roda o modelo. Só com `--profile ai` |
| `model` | Baixa o modelo e para. Só com `--profile ai` |

Só o seu computador abre a página, e o servidor não roda como administrador.

## Outros comandos

```bash
docker compose run --rm app show          # lista os estudos
docker compose --profile ai down          # remove os contêineres
docker compose --profile ai down -v       # remove também o modelo baixado
```

Se você mudou uma ficha, use `--build` de novo, porque os estudos ficam dentro da imagem.

## Se não funcionar

| O que aparece | O que fazer |
|---|---|
| `port is already allocated` ou `address already in use` | Feche o outro `pev serve`, que usa a mesma porta |
| `permission denied` ao falar com o Docker | Use `sudo`, ou inclua o seu usuário no grupo `docker` |
| O botão da IA no navegador continua aparecendo | O modelo ainda está baixando. Espere o serviço `model` terminar e recarregue a página |
