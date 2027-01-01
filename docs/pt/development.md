# Desenvolvimento

```bash
./install.sh --dev
source .venv/bin/activate
ruff check .
pytest -q
python docs/build.py
```

Os testes não precisam de internet nem de modelo.

| Arquivo em `src/persona_evidence` | Responsabilidade |
|---|---|
| `catalog.py` | Valida as fichas e conta os resultados |
| `insights.py` | Cruza os estudos, responde perguntas e testa o verificador |
| `guide.py` | Carrega a explicação das personas |
| `excerpts.py` | Busca as frases originais das fontes |
| `sources.py` | Busca no arXiv e no OpenAlex |
| `extract.py` | Rascunha fichas e confere as citações |
| `evaluate.py` | Mede o modelo |
| `site.py`, `page.html` | Cria a página |
| `cli.py` | Comandos |

## Publicar

1. Envie o projeto para um repositório público no GitHub.
2. **Settings → Pages → Source**: escolha **GitHub Actions**.
3. **Actions → Pages → Run workflow**.

O workflow busca os trechos originais, cria a página e a documentação e publica as duas. Se ele rodou antes do passo 2, a parte de publicação falha: rode de novo.

A página vai para o endereço principal, e esta documentação para `/docs/`.

Toda segunda-feira, o workflow **News** lista no resumo os trabalhos e as versões novas. Ele não muda nada.
