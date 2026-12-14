# Assistente RAG para PDFs

Projeto em Python que permite consultar o conteúdo de PDFs usando linguagem natural. Os documentos são lidos, divididos em trechos com sobreposição e indexados em um banco vetorial local, permitindo encontrar os conteúdos mais relacionados a uma pergunta.

> Estado atual: o Marco 1 implementa a leitura e preparação dos PDFs. O Marco 2 implementa a indexação dos trechos e a busca semântica local. A geração de respostas em linguagem natural ainda não está implementada.

## Problema resolvido

Pesquisar manualmente em vários PDFs é lento e pouco eficiente, principalmente quando não se conhece a expressão exata usada no texto. Este projeto resolve esse problema ao transformar o conteúdo em embeddings e recuperar trechos pelo significado da consulta.

Cada resultado preserva o contexto necessário para localizar a informação original: nome do arquivo, número da página e distância entre a pergunta e o trecho.

## Marco dois: busca semântica

As novas funcionalidades do Marco 2 são:

- Indexação de todos os trechos em um banco vetorial persistente.
- Uso do modelo local padrão do ChromaDB para gerar embeddings.
- Armazenamento dos metadados de origem junto a cada trecho.
- Consulta por linguagem natural.
- Retorno dos três trechos mais próximos da pergunta por padrão.
- Exibição da distância calculada para avaliar a relevância dos resultados.
- Reconstrução segura da coleção durante uma nova indexação, evitando duplicação dos trechos.
- Mensagem orientativa quando o banco vetorial ainda não foi criado.

## Funcionalidades

- Lê todos os arquivos `.pdf` presentes na pasta `data/` em ordem alfabética.
- Extrai o texto de cada página com `pypdf`.
- Divide o conteúdo em trechos de até 500 caracteres.
- Mantém uma sobreposição de 100 caracteres entre trechos adjacentes.
- Informa quando uma página não possui texto extraível.
- Exibe a origem de cada trecho no formato `arquivo | página | trecho`.
- Conta o total de trechos processados.
- Gera embeddings dos trechos com o modelo local padrão do ChromaDB.
- Persiste a coleção em `banco_vetorial/`.
- Busca os trechos mais semelhantes a uma pergunta.
- Permite alterar a quantidade de resultados na função `buscar`.

## Tecnologias

- Python
- pypdf
- ChromaDB
- pytest

## Como executar

### Pré-requisitos

- Python 3 instalado
- Terminal PowerShell ou prompt de comando

### Instalação

Na raiz do projeto, crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

### Uso básico

Coloque os PDFs que deseja processar na pasta `data/` e execute:

```powershell
python src\ler_pdfs.py
```

O programa percorre os PDFs, mostra o número de páginas e imprime os trechos encontrados. Cada trecho possui o arquivo e a página de origem:

```text
======================================================================
Arquivo: documento.pdf - 12 pagina(s)
======================================================================

--- [documento.pdf | pagina 3 | trecho 1/4] ---
Texto extraído da página...
```

### Indexação e busca semântica

Depois de colocar os PDFs em `data/`, gere o banco vetorial:

```powershell
python src\indexar.py
```

O script recria a coleção `trechos_pdfs` e indexa todos os trechos encontrados. Os dados são persistidos em `banco_vetorial/`, portanto não é necessário manter o processo rodando.

Em seguida, execute a busca:

```powershell
python src\buscar.py
```

Digite uma pergunta no terminal:

```text
Pergunta: Como funciona o aprendizado de máquina?

3 trechos mais parecidos com a pergunta:

1. [documento.pdf] | pagina 8 | distancia 0.412
Conteúdo relacionado encontrado no PDF...
```

Quanto menor a distância exibida, maior é a proximidade semântica entre o trecho e a pergunta.

Também é possível usar a busca diretamente pelo código:

```python
from src.buscar import buscar

resultado = buscar("O que é inteligência artificial?", quantidade=5)
```

## Como o processamento funciona

1. O script busca arquivos `.pdf` diretamente em `data/`.
2. Para cada PDF, o `PdfReader` percorre suas páginas.
3. O texto de cada página é normalizado, substituindo quebras de linha e espaços repetidos por espaços únicos.
4. A função `dividir_em_trechos` gera blocos de até 500 caracteres.
5. A posição seguinte começa 100 caracteres antes do fim do bloco atual, criando sobreposição.
6. Cada bloco é exibido junto com o nome do arquivo e os índices da página e do trecho.

O comportamento padrão pode ser ajustado pelas constantes `TAMANHO_TRECHO` e `SOBREPOSICAO` em `src/ler_pdfs.py`.

### Como funciona a busca

1. `src/indexar.py` lê os PDFs e transforma seus trechos em documentos vetoriais.
2. O ChromaDB gera os embeddings com seu modelo local padrão.
3. Os documentos e metadados são armazenados em `banco_vetorial/`.
4. `src/buscar.py` recebe uma pergunta e gera o embedding pelo mesmo modelo.
5. A coleção consulta os trechos mais próximos e retorna, por padrão, os três melhores resultados.
6. Cada resposta informa o arquivo, a página e a distância em relação à pergunta.

## Testes

Execute a suíte de testes com:

```powershell
python -m pytest -q
```

A suíte atual verifica:

- A divisão em blocos e a sobreposição entre trechos.
- A normalização de espaços e quebras de linha.
- A ignorância de páginas vazias.
- O retorno dos metadados de arquivo e página.
- A busca padrão com três resultados.
- A busca com quantidade personalizada.
- A presença das distâncias nos resultados.

## Estrutura do projeto

```text
assistente-rag-pdfs/
├── data/                 # PDFs usados pelo programa
├── src/
│   ├── __init__.py
│   ├── ler_pdfs.py       # Leitura e divisão do conteúdo
│   ├── indexar.py        # Geração de embeddings e indexação no ChromaDB
│   └── buscar.py         # Busca semântica dos trechos
├── banco_vetorial/        # Banco persistente criado pela indexação
├── tests/
│   ├── __init__.py
│   ├── test_leitor_pdf.py
│   └── test_buscar.py
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Próximas etapas

- Gerar respostas com um modelo de linguagem.
- Utilizar os trechos recuperados como contexto para uma resposta baseada nos PDFs.
- Evoluir a interface de interação além do terminal.

## Licença

Este projeto está licenciado sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
