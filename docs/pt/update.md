# Como incluir estudos novos

1. **Buscar.** O `pev update` procura no arXiv e no OpenAlex e ignora o que já está na lista ou foi recusado.
2. **Rascunhar.** Um modelo local preenche a ficha a partir do resumo.
3. **Conferir.** O código descarta toda afirmação cuja citação não está no resumo.
4. **Aprovar.** Você lê o artigo, corrige o rascunho e aceita.

```bash
pev update --since 2026-12-01
pev accept <id> --by "Seu nome"
pev reject <id>           # não será sugerido de novo
```

Os rascunhos ficam em `inbox/`. As linhas que começam com `# CHECK` mostram o que precisa de atenção.

:::{warning}
A conferência encontra citações inventadas. Ela não encontra uma citação real que foi mal interpretada, então ler o artigo continua necessário.
:::

## Os artigos também mudam

O `pev check` compara a versão que foi lida com a atual. Isso importa: um estudo daqui (Park et al.) mudou o título e os números depois da primeira versão.

## O modelo é bom?

```bash
pev eval
```

O comando preenche as fichas de novo e compara com o catálogo. O relatório mostra a taxa de acerto com intervalo de 95%, o kappa e o resultado de sempre dar a resposta mais comum. Um campo só é útil quando vence isso.

:::{note}
O catálogo é o gabarito, e também foi escrito por uma IA. Revise algumas fichas antes, ou a avaliação só mede se duas IAs concordam.
:::

## Outro modelo

```bash
export PEV_MODEL=llama3.2:3b
export PEV_URL=http://localhost:11434/v1
```

Qualquer servidor com API no estilo da OpenAI funciona. Para um pago, defina também `PEV_API_KEY`.
