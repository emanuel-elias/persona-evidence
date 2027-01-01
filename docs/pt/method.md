# Como as fichas são feitas

Cada estudo tem um arquivo em `studies/`, com:

| Campo | Conteúdo |
|---|---|
| `finding`, `numbers` | O que o estudo relata |
| `recommendation` | Só quando os autores recomendam algo |
| `challenges` | Problemas em aberto ou limites que o estudo aponta |
| `read`, `also_read` | O que foi lido: resumo, artigo ou os dois |
| `reviewed_by` | A pessoa que revisou, quando houver |

## O resultado

`worked` (funcionou), `partly` (em parte) ou `failed` (não funcionou) é uma classificação feita a partir dos resultados que os autores relatam. Na página, cada uso mostra quantos estudos estão em cada grupo. Ela conta os estudos e não diz qual pesa mais.

## O que o estudo verificou

1. As respostas foram comparadas com pessoas reais?
2. Havia uma alternativa mais simples, como a mesma IA sem a persona?
3. Olhou além da média?
4. Verificou a variedade das respostas?
5. Testou mais de um modelo?
6. Usou dados que a IA não podia conhecer?

"Sim" e "não" precisam de um motivo encontrado na fonte. Sem isso, a resposta é "desconhecido", o que não quer dizer que o estudo deixou de fazer.

## Conferir os números

```bash
pev verify
```

O comando baixa os resumos do arXiv e lista os números de cada ficha que não estão lá. Esses vêm do corpo do artigo e precisam ser conferidos nele.

## Limites

- Abra o original antes de citar.
- Os estudos foram selecionados, então esta não é uma revisão sistemática.
