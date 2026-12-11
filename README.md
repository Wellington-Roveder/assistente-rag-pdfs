# Assistente RAG para PDFs

Projeto em Python para localizar PDFs, extrair seu conteúdo por página e dividir o texto em trechos com sobreposição. A identificação de origem inclui o nome do arquivo, o número da página e o índice do trecho, preparando os dados para as próximas etapas de busca e resposta com citações.

> Estado atual: este repositório implementa a etapa de leitura e preparação dos PDFs. A pesquisa semântica, o armazenamento em vetor e a geração de respostas ainda não estão implementados.

## Funcionalidades

- Lê todos os arquivos `.pdf` presentes na pasta `data/` em ordem alfabética.
- Extrai o texto de cada página com `pypdf`.
- Divide o conteúdo em trechos de até 500 caracteres.
- Mantém uma sobreposição de 100 caracteres entre trechos adjacentes.
- Informa quando uma página não possui texto extraível.
- Exibe a origem de cada trecho no formato `arquivo | página | trecho`.
- Conta o total de trechos processados.

## Tecnologias

- Python
- pypdf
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

### Uso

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

## Como o processamento funciona

1. O script busca arquivos `.pdf` diretamente em `data/`.
2. Para cada PDF, o `PdfReader` percorre suas páginas.
3. O texto de cada página é normalizado, substituindo quebras de linha e espaços repetidos por espaços únicos.
4. A função `dividir_em_trechos` gera blocos de até 500 caracteres.
5. A posição seguinte começa 100 caracteres antes do fim do bloco atual, criando sobreposição.
6. Cada bloco é exibido junto com o nome do arquivo e os índices da página e do trecho.

O comportamento padrão pode ser ajustado pelas constantes `TAMANHO_TRECHO` e `SOBREPOSICAO` em `src/ler_pdfs.py`.

## Testes

Execute a suíte de testes com:

```powershell
python -m pytest -q
```

O teste atual verifica que a divisão produz uma lista de blocos, que nenhum bloco excede o tamanho configurado e que existe sobreposição entre trechos consecutivos.

## Estrutura do projeto

```text
assistente-rag-pdfs/
├── data/                 # PDFs usados pelo programa
├── src/
│   ├── __init__.py
│   └── ler_pdfs.py       # Leitura e divisão do conteúdo
├── tests/
│   ├── __init__.py
│   └── test_leitor_pdf.py
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Próximas etapas

- Indexar os trechos em um banco vetorial.
- Implementar busca semântica e recuperação de contexto.
- Gerar respostas com um modelo de linguagem.
- Retornar referências objetivas com nome do PDF e página utilizada.

## Licença

Este projeto está licenciado sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
