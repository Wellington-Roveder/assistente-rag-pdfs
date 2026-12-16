# Assistente RAG para PDFs

Projeto em Python que permite consultar o conteúdo de PDFs usando linguagem natural. Os documentos são lidos, divididos em trechos com sobreposição e indexados em um banco vetorial local, permitindo encontrar os conteúdos mais relacionados a uma pergunta.

> Estado atual: o projeto lê PDFs, indexa seus trechos em um banco vetorial local, recupera os mais relevantes para uma pergunta e gera uma resposta com um modelo local via Ollama, citando os documentos consultados.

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

## Respostas com modelo local

O script `src/responder.py` completa o fluxo de consulta: usa a busca semântica para recuperar trechos e envia esses trechos como contexto a um modelo servido pelo Ollama. As instruções do prompt restringem a resposta ao conteúdo recuperado e pedem citações no formato `[arquivo, pagina N]`. As fontes e as distâncias também são exibidas separadamente, montadas pelo próprio programa.

Por padrão, o projeto usa o modelo `qwen2.5:3b` e a API compatível com OpenAI do Ollama em `http://localhost:11434/v1`. Para usar outros valores, configure `LLM_MODEL` e `LLM_BASE_URL`.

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
- Gera respostas em português usando os trechos recuperados como contexto.
- Exibe as fontes consultadas com arquivo, página e distância semântica.
- Informa quando não encontra a resposta nos trechos fornecidos.

## Tecnologias

- Python
- pypdf
- ChromaDB
- Cliente OpenAI-compatible e Ollama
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

### Perguntar aos documentos

Instale e inicie o [Ollama](https://ollama.com/) e baixe o modelo configurado:

```powershell
ollama pull qwen2.5:3b
```

Com o Ollama em execução e os PDFs indexados, faça uma pergunta:

```powershell
python src\responder.py
```

O terminal solicitará a pergunta e exibirá a resposta e as fontes usadas. Se necessário, defina `LLM_MODEL` ou `LLM_BASE_URL` antes de executar para selecionar outro modelo ou endpoint compatível com a API da OpenAI.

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

### Como funciona a geração da resposta

1. `src/responder.py` chama `buscar` para recuperar os trechos mais relevantes.
2. O conteúdo e os metadados de cada trecho são incluídos no contexto enviado ao modelo local pelo cliente `openai`.
3. O modelo recebe instruções para responder somente com base nos trechos e citar arquivo e página.
4. O programa imprime a resposta e lista as fontes consultadas com suas distâncias.

## Testes

Execute a suíte de testes com:

```powershell
python -m pytest -q
```

A suíte atual verifica:

- Leitura de PDFs, divisão em blocos, sobreposição e normalização de espaços.
- Ignorar páginas sem texto e pastas sem PDFs, além de preservar arquivo, página e índice dos trechos.
- Busca semântica padrão e com quantidade personalizada, incluindo metadados e distâncias.
- Montagem do prompt com as instruções, os trechos recuperados e a pergunta.
- Formatação das fontes consultadas com arquivo, página e distância.

Os testes de `responder.py` validam o prompt e a formatação das fontes sem chamar o Ollama. Os testes de busca consultam a coleção persistida em `banco_vetorial/`; indexe os PDFs antes de executá-los caso a coleção ainda não exista:

```powershell
python src\indexar.py
python -m pytest -q
```

## Estrutura do projeto

```text
assistente-rag-pdfs/
├── data/                 # PDFs usados pelo programa
├── src/
│   ├── __init__.py
│   ├── ler_pdfs.py       # Leitura e divisão do conteúdo
│   ├── indexar.py        # Geração de embeddings e indexação no ChromaDB
│   ├── buscar.py         # Busca semântica dos trechos
│   └── responder.py      # Resposta com modelo local e fontes
├── banco_vetorial/        # Banco persistente criado pela indexação
├── tests/
│   ├── __init__.py
│   ├── test_leitor_pdf.py
│   ├── test_buscar.py
│   └── test_responder.py
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Próximas etapas

- Evoluir a interface de interação além do terminal.

## Licença

Este projeto está licenciado sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
