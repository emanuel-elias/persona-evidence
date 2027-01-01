# Objetivo e aplicações

O objetivo é **democratizar o uso de soluções de IA na simulação de pessoas e organizações**: explicar em linguagem simples o que já foi testado, o que funcionou e o que não funcionou, para que qualquer pessoa ou equipe possa decidir quando usar.

Pesquisar com pessoas custa tempo e dinheiro. A simulação pode ajudar a fazer uma primeira seleção. Mas os estudos mostram resultados diferentes em cada uso, e é isso que este projeto organiza.

## Onde pode ajudar

| Potencial | Como |
|---|---|
| Melhorar serviços de saúde | Encontrar textos difíceis antes de chegarem ao paciente |
| Formar médicos e equipes | Treinar a conversa e o raciocínio sem expor pacientes reais |
| Evitar gastos | Descartar ideias fracas antes de produzir, anunciar ou recrutar participantes |
| Testar mais cedo | Comparar versões de produto, embalagem, página ou mensagem no início do projeto |
| Dar acesso a equipes pequenas | Usar modelos abertos, no próprio computador, sem servidor pago |

São possibilidades, não garantias. A tabela abaixo mostra o que já foi observado em cada área, inclusive quando não funcionou.

## Aplicações e resultados

| Área | O que dá para testar antes | O que já foi observado |
|---|---|---|
| **Formação de médicos** | O estudante entrevista um paciente simulado e treina o diagnóstico | Com retorno da IA, a nota de raciocínio clínico foi de 3,28 para 3,60, de 5. Sem retorno, não melhorou. Foram 21 estudantes. [Brügge et al. (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11605890) |
| **Serviços de saúde** | Se pacientes diferentes entendem um resumo de alta ou uma orientação | Os autores recomendam como triagem, junto com a avaliação de pessoas. [Ma et al. (2026)](https://www.jmir.org/2026/1/e89003) |
| **Saúde pública** | Como cada mensagem muda a hesitação em vacinar | Erro médio de 2,82% na melhor simulação. Dois modelos começaram a mais de 20% da taxa real. [Hou et al. (2025)](https://arxiv.org/pdf/2503.09639) |
| **Farmácia e medicamentos** | Clareza da bula, motivos para parar o tratamento e lembretes | Uma rede de farmácias estudou o tema com dados de 400.000 pessoas. A reportagem não diz o resultado. [Muppidi (The New York Times, 2026)](https://www.thestar.com.my/tech/tech-news/2026/07/31/to-know-what-your-customers-think-just-ask-their-ai-twins) |
| **Embalagem** | Quais versões levar para a pesquisa com pessoas | Comparação de notas da IA e de pessoas em 80 embalagens. Indicada para a primeira seleção. [Zhong et al. (2026)](https://dl.acm.org/doi/full/10.1145/3844212.3844265) |
| **Produtos** | Quais ideias merecem uma pesquisa real | Chegou a 90% da confiabilidade de repetir a pesquisa com pessoas. [Maier, Aslak, Fiaschi et al. (2025)](https://arxiv.org/abs/2510.08338) |
| **Testes A/B** | Qual versão de uma página deve vencer | Acertou o lado vencedor em 78% de 40 testes reais. [Benomar, Perelli, Łajewska e Mansour (2026)](https://arxiv.org/pdf/2609.01038) |
| **UX** | Roteiros, hipóteses e primeiras entrevistas | Concordou com as pessoas no termo mais comum, mas variou muito menos. [Banawa (Nielsen Norman Group, 2026)](https://www.nngroup.com/articles/synthetic-users-vs-human-respondents/) |
| **Anúncios e marca** | Quais anúncios e imagens recebem a verba | Erro de 27,9% nos cliques de um produto já testado, e de 461% em um produto novo. [Choi, Lee, Seo, Lee e Choi (2026)](https://arxiv.org/pdf/2612.27857) |
| **Organizações** | Como funcionários podem responder a uma pesquisa interna | Acertou a direção das relações, mas métodos estatísticos sem IA foram iguais ou melhores. [Lukauskas e Šarkauskaitė (2026)](https://arxiv.org/abs/2608.14606) |
| **Finanças** | Pesquisas grandes com investidores | Uma pesquisa com 3.600 pessoas, que leva seis meses, foi recriada em um dia. Relato da empresa. [Babcic, Hamaloglu e Munshi (EY, 2025)](https://www.ey.com/en_cv/insights/wealth-asset-management/how-ai-simulation-accelerates-growth-in-wealth-and-asset-management) |
| **Opinião pública** | O que grupos da população podem pensar | Com adultos do Brasil, do Chile e da França, nenhuma condição reproduziu bem as respostas. [Fuentes-Jofre e Candia (2026)](https://arxiv.org/abs/2611.28383) |

## Saúde e farmacologia

As personas simulam **respostas e opiniões, não o efeito de um remédio no corpo**. Elas não substituem ensaio clínico, diagnóstico nem testes farmacológicos. Podem ajudar no que está em volta: clareza dos textos, dúvidas dos pacientes e treino das equipes.

- **Pode apoiar:** leitura de bulas e termos de consentimento, treino de atendimento, perguntas que um paciente faria e planejamento de lembretes. Termo de consentimento e treino no balcão são ideias deste projeto, sem estudo citado aqui.
- **Não pode decidir:** dose, diagnóstico, tratamento, segurança ou eficácia de um medicamento.
- **Cuidado:** em um teste, a IA superestimou o quanto as pessoas entendem textos longos. [Ma et al. (2025)](https://arxiv.org/pdf/2501.06964)
- **Dados:** não use dados reais de pacientes sem autorização e anonimização.

## Outras ideias

| Ideia | Exemplo | Estudo |
|---|---|---|
| Filtro de conceitos | Reduzir dez ideias às duas melhores | Um caso foi de cinco conceitos a dois, com 1.498 consumidores simulados. Relato da empresa. [Artificial Societies](https://societies.ai/knowledge/how-ai-persona-simulation-works) |
| Preço | Estimar quanto as pessoas pagariam | Às vezes comparável a estudos com humanos, muitas vezes impreciso. [Brand, Israeli e Ngwe (2023)](https://papers.ssrn.com/abstract=4395751) |
| Logotipo e imagens | Ver a reação a formas e cores | Sem ajustes, reproduziu no máximo 2 de 6 efeitos. [Tsai e Lai (2026)](https://arxiv.org/html/2609.25677v1) |
| Busca de objeções | Agrupar os motivos para não comprar | Ideia deste projeto, sem estudo citado |
| Atendimento no balcão | O atendente pratica com um cliente simulado | Ideia deste projeto, sem estudo citado |

## Como usar com responsabilidade

1. Use a simulação para **escolher o que testar**, não para concluir.
2. Compare com uma pesquisa real que você já tem, sem mostrar o resultado à IA.
3. Confira grupos pequenos à parte: eles são os mais distorcidos em vários estudos.
4. Valide com pessoas reais antes de decidir.
5. Conte que as respostas foram simuladas.

Essas recomendações são deste projeto, com base nos [estudos](studies.md).
