# Controle de Qualidade, Homogeneização e Análise de Séries Meteorológicas do CEPAGRI/UNICAMP

Projeto de Iniciação Científica Voluntária (PICV 2026–2027), desenvolvido no Centro de Pesquisas Meteorológicas e Climáticas Aplicadas à Agricultura (CEPAGRI) da Universidade Estadual de Campinas (UNICAMP).

## Identificação

| Informação | Descrição |
|---|---|
| Pesquisador | Andrew Filipe Moreira Lemos |
| Orientadora | Profa. Dra. Ana Maria Heuminski de Ávila |
| Coorientador | Me. Bruno Kabke Bainy |
| Instituição | CEPAGRI/UNICAMP |
| Localização | Campinas, São Paulo, Brasil |
| Período histórico | 1989–2025 |
| Situação | Fase 05 encerrada computacionalmente; preparação da Fase 06 |

## Sobre a pesquisa

O projeto investiga a qualidade, a consistência física, a continuidade temporal e a homogeneidade das séries meteorológicas históricas da estação do CEPAGRI/UNICAMP.

A abordagem integra meteorologia, climatologia, ciência de dados, estatística aplicada, engenharia de software e aprendizado de máquina.

## Objetivos

- Realizar controle de qualidade físico e climatológico.
- Investigar falhas observacionais, instrumentais e metodológicas.
- Avaliar a comparabilidade entre observações convencionais e automáticas.
- Identificar possíveis descontinuidades não climáticas.
- Investigar métodos de homogeneização.
- Recuperar lacunas mediante procedimentos cientificamente justificáveis.
- Caracterizar sazonalidade e variabilidade interanual.
- Investigar tendências climáticas e eventos extremos.
- Comparar séries originais, tratadas e homogeneizadas.
- Disponibilizar produtos científicos rastreáveis, respeitando as condições institucionais aplicáveis.

## Arquitetura metodológica

```mermaid
flowchart TD
    A["Dados originais"] --> B["Inventário e auditoria temporal"]
    B --> C["Investigação de metadados"]
    C --> D["Padronização"]
    D --> E["Controle de qualidade"]
    E --> F["Integração e recuperação histórica"]
    F --> G["Produtos climatológicos"]
    G --> H["Análise exploratória"]
    H --> I["Comparação instrumental"]
    I --> J["Homogeneização e sensibilidade"]
    J --> K["Tendências e extremos"]
    K --> L["Consolidação científica"]
```

A metodologia prioriza a preservação das observações válidas e a recuperação na resolução temporal original quando cientificamente sustentada.

## Planejamento

| Fase | Descrição | Situação |
|---|---|---|
| 01 | Inventário e organização | Encerrada computacionalmente |
| 02 | Auditoria temporal | Encerrada computacionalmente |
| 03 | Investigação de metadados | Encerrada computacionalmente |
| 04 | Padronização dos dados | Encerrada computacionalmente |
| 05 | Controle de qualidade e integração histórica | Encerrada computacionalmente |
| 06 | Análise exploratória climatológica | Próxima etapa |
| 07 | Comparação convencional e automática | Planejada |
| 08 | Homogeneização | Parcialmente antecipada na Fase 05 |
| 09 | Preenchimento de lacunas | Amplamente antecipada na Fase 05 |
| 10 | Análise de tendências | Planejada |
| 11 | Análise de eventos extremos | Planejada |
| 12 | Consolidação científica | Planejada |

## Resultados consolidados da Fase 05

Encerramento computacional registrado em 11/12/2026 pela célula C226.

| Indicador | Resultado |
|---|---:|
| Período histórico | 1989–2025 |
| Anos | 37 |
| Meses | 444 |
| Dias | 13.514 |
| Variáveis principais | 6 |
| Valores diários por produto | 81.084 |
| Recuperações complementares | 499 |
| Lacunas diárias remanescentes | 0 |
| Cobertura dos produtos diários | 100% |
| Validações C225–C226 | 263/263 |
| Arquivos íntegros no manifesto C226 | 39/39 |
| Produtos climatológicos | 3 |

### Recuperações complementares

| Variável | Valores recuperados |
|---|---:|
| Temperatura mínima | 34 |
| Temperatura média | 46 |
| Temperatura máxima | 32 |
| Umidade relativa mínima | 186 |
| Umidade relativa máxima | 168 |
| Precipitação | 33 |
| Total | 499 |

Esses resultados incluem observações recuperadas e estimativas. A cobertura integral dos produtos diários não significa que toda a série seja instrumentalmente observada, nem demonstra cobertura integral da série subdiária ou homogeneidade climatológica absoluta.

## Produtos climatológicos

| Produto | Classificação | Finalidade |
|---|---|---|
| Integrado | Primário | Referência principal das análises climatológicas |
| Homogeneizado conservador | Complementar | Análise de sensibilidade aos ajustes conservadores |
| Homogeneizado experimental | Experimental | Análise de sensibilidade às transformações adicionais de umidade relativa |

Os três produtos possuem representações diária, mensal e anual, em CSV e Parquet, preservadas no ambiente científico local.

## Estrutura do repositório

```text
PICV_AndrewLemos/
├── config/
├── data/
├── metadata/
├── notebooks/
│   ├── 01_data_inventory.ipynb
│   ├── 02_temporal_audit.ipynb
│   ├── 03_metadata_analysis.ipynb
│   ├── 04_data_standardization.ipynb
│   ├── 05_quality_control.ipynb
│   └── 1_Aquisicao_CIIAGRO.ipynb
├── scripts/
│   ├── exportacao/
│   └── presentations/
├── src/
├── templates/
├── .gitignore
├── .gitattributes
├── CHANGELOG.md
├── CITATION.cff
├── requirements.txt
└── README.md
```

## Ambiente computacional

O projeto utiliza Python, Jupyter, bibliotecas de manipulação de dados, estatística, visualização científica e aprendizado de máquina.

### Preparação do ambiente

```powershell
git clone https://github.com/andrewlemos/PICV_AndrewLemos.git
cd PICV_AndrewLemos

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m jupyter lab
```

A execução integral depende dos dados institucionais, metadados, modelos e produtos intermediários mantidos no ambiente local.

Os notebooks publicados foram preparados sem suas saídas de execução originais.

## Rastreabilidade científica

A pesquisa utiliza manifestos, registros de proveniência, hashes SHA-256, validações automatizadas e documentação metodológica para assegurar a rastreabilidade das intervenções.

Referências locais da Fase 05:

- `metadata/quality_control/revisao_complementar/encerramento/`
- `data/01_intermediate/fase05_quality_control/revisao_complementar/produtos_finais/`

Os registros originais de execução e os produtos científicos integrais não são automaticamente distribuídos pelo GitHub.

## Limitações

- A homogeneidade climatológica integral ainda não foi demonstrada.
- Persistem incertezas sobre a origem instrumental de parte dos registros históricos.
- Alterações metodológicas e instrumentais podem influenciar a interpretação das séries.
- As reconstruções devem ser consideradas na avaliação de tendências e extremos.
- O modelo subdiário avaliado na C171 não satisfez o protocolo original de aprovação.
- Os resultados permanecem sujeitos à revisão acadêmica.

## Próxima etapa

A Fase 06 será dedicada à análise exploratória climatológica da série histórica de 1989–2025, contemplando estatística descritiva, sazonalidade, variabilidade interanual, anomalias e análises de sensibilidade.

## Acesso aos dados e licenciamento

A disponibilização do código não implica autorização automática para redistribuição dos dados meteorológicos institucionais, produtos derivados ou documentos acadêmicos.

O acesso aos dados deve observar as condições estabelecidas pelo CEPAGRI/UNICAMP e pelos responsáveis pelo projeto.

Não se presume licença aberta para o conteúdo deste repositório.

## Citação

LEMOS, Andrew Filipe Moreira. Controle de Qualidade, Homogeneização e Análise de Séries Meteorológicas do CEPAGRI/UNICAMP (Campinas-SP). Projeto de Iniciação Científica Voluntária, Universidade Estadual de Campinas, 2026–2027. Trabalho em desenvolvimento.

## Instituição

Centro de Pesquisas Meteorológicas e Climáticas Aplicadas à Agricultura — CEPAGRI

Universidade Estadual de Campinas — UNICAMP

Campinas — São Paulo — Brasil.