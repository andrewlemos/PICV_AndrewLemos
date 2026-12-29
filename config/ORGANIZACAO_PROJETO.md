# Organizacao oficial do PICV CEPAGRI

## Principios

- Preservar os dados meteorologicos originais.
- Manter uma versao oficial de cada notebook.
- Manter uma apresentacao oficial por fase.
- Manter um relatorio oficial por fase e formato.
- Preservar caminhos historicos dos produtos cientificos.
- Identificar produtos por fase e numero.
- Nao renumerar produtos historicos.

## Caminhos oficiais

A configuracao central encontra-se em project_paths.json.

O modulo src/project_paths.py disponibiliza funcoes
para resolver os caminhos de armazenamento.

## Exportacoes

Pacotes destinados a transferencia devem ser armazenados
fora do repositorio, em Exportacoes_Auditoria/faseNN.

## Figuras

As figuras historicas permanecem em seus caminhos originais.

As novas figuras de relatorios devem ser armazenadas
em reports/figures, organizadas por fase.

## Apresentacoes

A identidade visual deve ser consistente, mas a composicao
de cada slide deve obedecer a natureza das informacoes.

A apresentacao da Fase 02 constitui referencia estetica,
nao um modelo rigido de diagramacao.

## Versionamento

As revisoes devem substituir os documentos oficiais.

O historico relevante deve ser preservado por controle
de versao, sem multiplicacao desnecessaria de documentos.

## Reprodutibilidade

Os notebooks anteriores nao devem ser reexecutados
apenas em decorrencia de reorganizacao administrativa.

Alteracoes cientificas exigem validacao propria.
