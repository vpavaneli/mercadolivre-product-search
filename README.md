# 🛒 Mercado Livre Product Search · Busca de Produtos no Mercado Livre

A Python command-line tool that searches products on **Mercado Livre** (Latin America's largest marketplace) through its **official API** and exports the results to **CSV**.

> 🇧🇷 Versão em português mais abaixo.

## Features

- Product search through the **Mercado Livre public API**
- **Automatic retries with exponential backoff** for temporary errors (429, 5xx) and request timeouts
- **Demo mode fallback**: if the API is unavailable (for example, a 403 response), the tool switches to local sample data so it can still be demonstrated
- **CSV export** with a timestamp in the file name, so earlier results are never overwritten
- Prices formatted in Brazilian reais (R$), plus rating, units sold and condition

## Tech stack

- **Python 3**
- `requests` (HTTP session with `HTTPAdapter` + `urllib3` `Retry`)
- `csv` (standard library) for the export

## Run locally

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python scraper.py
```

Then type the product you want to search (e.g. `notebook`), how many results (default 10, max 50) and whether to save a CSV.

## Example output

```
=================================================================
       🛒  MERCADO LIVRE SCRAPER  |  API Oficial
=================================================================

  Digite o produto que deseja buscar: iphone
  Quantos resultados? (padrão: 10, máx: 50): 10

  1. iPhone 15 Pro Max 256GB Titânio Preto
     💰 R$ 9.999,00  |  ⭐ 4.9  |  🛒 456 vendido(s)

  ✅ Dados salvos em: output/iphone_2026-06-04_18-42.csv
```

## What I learned

- Consuming a REST API and handling its errors
- Making HTTP requests more resilient with retries and backoff
- Designing a fallback so the tool still works when an external service fails
- Exporting structured data to CSV

---

## 🇧🇷 Em português

Script em Python que busca produtos no **Mercado Livre** pela **API oficial** e exporta os resultados para **CSV**.

**Funcionalidades:**
- Busca de produtos pela API do Mercado Livre
- **Retry automático com backoff exponencial** em erros temporários e timeouts
- **Modo demonstração**: se a API não responder (por exemplo, erro 403), o script usa dados locais de exemplo
- **Exportação para CSV** com data e hora no nome do arquivo, sem sobrescrever buscas anteriores
- Preços em reais (R$), avaliação, quantidade vendida e condição do produto

**Como usar:** instale as dependências (`pip install -r requirements.txt`), rode `python scraper.py` e informe o produto, a quantidade de resultados (padrão 10, máximo 50) e se quer salvar em CSV.

**Estrutura:**
```
├── scraper.py         # script principal
├── requirements.txt   # dependências
├── output/            # CSVs gerados (fora do Git)
└── README.md
```

## Author · Autor

Made by **Vitor Pavaneli** · [GitHub](https://github.com/vpavaneli)
