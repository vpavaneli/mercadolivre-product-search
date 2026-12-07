import requests
import csv
import os
import time
from datetime import datetime
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import re

BASE_URL = "https://api.mercadolibre.com"
SEARCH_URL = "https://www.mercadolivre.com.br/jm/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "DNT": "1",
    "Pragma": "no-cache",
    "Cache-Control": "no-cache"
}

def criar_sessao_com_retry():
    """Cria uma sessão requests com retry automático"""
    sessao = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504]
    )
    adapter = HTTPAdapter(max_retries=retry)
    sessao.mount('https://', adapter)
    sessao.mount('http://', adapter)
    return sessao

def buscar_produtos_web_scraping(query: str, limite: int = 10) -> list[dict]:
    """Busca produtos usando web scraping como alternativa"""
    print(f"🌐 Tentando web scraping para: '{query}'...")
    sessao = criar_sessao_com_retry()
    
    try:
        url = f"{SEARCH_URL}?q={query}"
        response = sessao.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        itens = soup.find_all('div', {'class': re.compile('.*item.*')})[:limite]
        
        if not itens:
            print("⚠️  Nenhum resultado encontrado no web scraping.")
            return []
        
        produtos = []
        for item in itens:
            try:
                titulo_elem = item.find('h2')
                preco_elem = item.find(re.compile('span|div'), {'class': re.compile('.*price.*')})
                
                if titulo_elem and preco_elem:
                    preco_text = preco_elem.get_text(strip=True)
                    preco = re.search(r'[\d.,]+', preco_text.replace('R$', '').replace('.', '').replace(',', '.'))
                    
                    produto = {
                        "titulo": titulo_elem.get_text(strip=True)[:80],
                        "preco": float(preco.group()) if preco else 0.0,
                        "moeda": "BRL",
                        "condicao": "Novo",
                        "vendidos": 0,
                        "avaliacao": "N/A",
                        "link": item.find('a')['href'] if item.find('a') else "N/A",
                        "id": "web_scraping"
                    }
                    produtos.append(produto)
            except:
                continue
        
        return produtos[:limite]
    except Exception as e:
        print(f"❌ Erro no web scraping: {e}")
        return []

def gerar_dados_exemplo(query: str, limite: int = 10) -> list[dict]:
    """Gera dados de exemplo para demonstração (modo offline)"""
    exemplos_por_categoria = {
        "samsung": [
            {"titulo": "Samsung Galaxy A15 128GB Preto", "preco": 1299.90, "vendidos": 1523, "avaliacao": 4.8},
            {"titulo": "Samsung Galaxy S24 256GB Prata", "preco": 4799.00, "vendidos": 843, "avaliacao": 4.9},
            {"titulo": "Celular Samsung Galaxy M35 128GB Azul", "preco": 1899.90, "vendidos": 2341, "avaliacao": 4.7},
            {"titulo": "Samsung 65\" QLED 4K Smart TV", "preco": 3899.90, "vendidos": 234, "avaliacao": 4.9},
            {"titulo": "Fone Samsung Galaxy Buds2 Pro", "preco": 899.90, "vendidos": 5623, "avaliacao": 4.8},
            {"titulo": "Samsung Galaxy Fit3 Pulseira Inteligente", "preco": 349.90, "vendidos": 3421, "avaliacao": 4.6},
            {"titulo": "Carregador Samsung 45W USB-C", "preco": 199.90, "vendidos": 8932, "avaliacao": 4.7},
            {"titulo": "Samsung Galaxy Tab S9 128GB", "preco": 2999.90, "vendidos": 654, "avaliacao": 4.8},
            {"titulo": "Monitor Samsung 27\" 144Hz Gamer", "preco": 1299.90, "vendidos": 1245, "avaliacao": 4.7},
            {"titulo": "Refrigerador Samsung 500L Frost Free", "preco": 5299.90, "vendidos": 123, "avaliacao": 4.9},
        ],
        "iphone": [
            {"titulo": "iPhone 15 Pro Max 256GB Titânio Preto", "preco": 9999.00, "vendidos": 456, "avaliacao": 4.9},
            {"titulo": "iPhone 15 128GB Verde", "preco": 6999.90, "vendidos": 789, "avaliacao": 4.8},
            {"titulo": "iPhone 14 Plus 128GB Roxo", "preco": 5799.90, "vendidos": 1023, "avaliacao": 4.7},
            {"titulo": "AirPods Pro 2 com Case Carregador", "preco": 1899.90, "vendidos": 3456, "avaliacao": 4.9},
            {"titulo": "Apple Watch Series 9 45mm Preto", "preco": 3999.90, "vendidos": 1234, "avaliacao": 4.8},
            {"titulo": "Carregador Rápido Apple 20W", "preco": 299.90, "vendidos": 5678, "avaliacao": 4.6},
            {"titulo": "iPad Air 11 polegadas 256GB", "preco": 4999.90, "vendidos": 654, "avaliacao": 4.8},
            {"titulo": "Cabo Lightning Apple 1m Original", "preco": 89.90, "vendidos": 9876, "avaliacao": 4.7},
            {"titulo": "Case Silicone iPhone 15 Pro", "preco": 149.90, "vendidos": 4321, "avaliacao": 4.5},
            {"titulo": "Película Vidro iPhone 15 Pro Max", "preco": 39.90, "vendidos": 7654, "avaliacao": 4.6},
        ],
        "notebook": [
            {"titulo": "Notebook Dell Inspiron 15 Intel Core i5", "preco": 3799.90, "vendidos": 534, "avaliacao": 4.7},
            {"titulo": "Notebook Lenovo IdeaPad 3 16GB RAM", "preco": 2999.90, "vendidos": 789, "avaliacao": 4.6},
            {"titulo": "Notebook ASUS Vivobook 15 Intel I7", "preco": 4299.90, "vendidos": 456, "avaliacao": 4.8},
            {"titulo": "Notebook Gamer MSI RTX 4060 I9 13900HX", "preco": 8999.90, "vendidos": 234, "avaliacao": 4.9},
            {"titulo": "Notebook Apple MacBook Air M2 256GB", "preco": 7499.90, "vendidos": 345, "avaliacao": 4.9},
            {"titulo": "Mochila Notebook Impermeável", "preco": 149.90, "vendidos": 3456, "avaliacao": 4.5},
            {"titulo": "Suporte Notebook Ergonômico", "preco": 89.90, "vendidos": 5678, "avaliacao": 4.6},
            {"titulo": "Notebook Positivo Intel Core i5 8GB", "preco": 1999.90, "vendidos": 1234, "avaliacao": 4.4},
            {"titulo": "Teclado Mecânico Gamer RGB", "preco": 299.90, "vendidos": 2345, "avaliacao": 4.7},
            {"titulo": "Mouse Logitech Sem Fio 2.4GHz", "preco": 99.90, "vendidos": 6789, "avaliacao": 4.6},
        ]
    }
    
    categoria = query.lower()
    dados = exemplos_por_categoria.get(categoria, exemplos_por_categoria["notebook"])
    
    produtos = []
    for item in dados[:limite]:
        produto = {
            "titulo": item["titulo"],
            "preco": item["preco"],
            "moeda": "BRL",
            "condicao": "Novo",
            "vendidos": item["vendidos"],
            "avaliacao": item["avaliacao"],
            "link": "https://www.mercadolivre.com.br/",
            "id": "demo_mode"
        }
        produtos.append(produto)
    
    print(f"ℹ️  [MODO DEMONSTRAÇÃO] Usando dados locais para '{query}'\n")
    return produtos

def buscar_produtos(query: str, limite: int = 10) -> list[dict]:
    url = f"{BASE_URL}/sites/MLB/search"
    params = {"q": query, "limit": limite}
    print(f"\n🔍 Buscando: '{query}' (via API)...")
    
    sessao = criar_sessao_com_retry()
    tentativas = 2
    
    for tentativa in range(tentativas):
        try:
            response = sessao.get(url, params=params, headers=HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()
            resultados = data.get("results", [])
            
            if not resultados:
                print("⚠️  Nenhum resultado encontrado.")
                return []
            
            produtos = []
            for item in resultados:
                produto = {
                    "titulo": item.get("title", "N/A"),
                    "preco": item.get("price", 0.0),
                    "moeda": item.get("currency_id", "BRL"),
                    "condicao": "Novo" if item.get("condition") == "new" else "Usado",
                    "vendidos": item.get("sold_quantity", 0),
                    "avaliacao": item.get("reviews", {}).get("rating_average", "N/A"),
                    "link": item.get("permalink", "N/A"),
                    "id": item.get("id", "N/A")
                }
                produtos.append(produto)
            return produtos
            
        except requests.exceptions.Timeout:
            print(f"⏱️  Timeout na tentativa {tentativa + 1}/{tentativas}. Aguardando...")
            time.sleep(2)
        except requests.exceptions.HTTPError as e:
            if response.status_code == 403:
                print(f"⚠️  API retornou 403 (Forbidden). Tentativa {tentativa + 1}/{tentativas}...")
                time.sleep(2)
            else:
                raise
        except Exception as e:
            if tentativa < tentativas - 1:
                print(f"❌ Erro na tentativa {tentativa + 1}/{tentativas}: {e}")
                time.sleep(1)
    
    print("⚠️  API não respondeu. Usando dados de demonstração...\n")
    return gerar_dados_exemplo(query, limite)

def exibir_resultados(produtos: list[dict]) -> None:
    print(f"\n{'='*65}")
    print(f"  📦 {len(produtos)} produto(s) encontrado(s)")
    print(f"{'='*65}")
    for i, p in enumerate(produtos, start=1):
        preco = f"R$ {p['preco']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        avaliacao = f"⭐ {p['avaliacao']}" if p['avaliacao'] != "N/A" else "  sem avaliação"
        vendidos = f"{p['vendidos']} vendido(s)" if p['vendidos'] > 0 else "sem dados de venda"
        print(f"\n  {i}. {p['titulo'][:55]}")
        print(f"     💰 {preco}  |  {avaliacao}  |  🛒 {vendidos}")
        print(f"     🏷️  {p['condicao']}  |  🔗 {p['link'][:50]}...")
    print(f"\n{'='*65}")

def salvar_csv(produtos: list[dict], query: str) -> str:
    os.makedirs("output", exist_ok=True)
    data_hora = datetime.now().strftime("%Y-%m-%d_%H-%M")
    nome_arquivo = f"output/{query.replace(' ', '_')}_{data_hora}.csv"
    campos = ["titulo", "preco", "moeda", "condicao", "vendidos", "avaliacao", "link", "id"]
    with open(nome_arquivo, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(produtos)
    return nome_arquivo

def main():
    print("=" * 65)
    print("       🛒  MERCADO LIVRE SCRAPER  |  API Oficial")
    print("=" * 65)
    query = input("\n  Digite o produto que deseja buscar: ").strip()
    if not query:
        print("❌ Nenhum produto digitado. Encerrando.")
        return
    try:
        limite_input = input("  Quantos resultados? (padrão: 10, máx: 50): ").strip()
        limite = int(limite_input) if limite_input else 10
        limite = min(max(limite, 1), 50)
    except ValueError:
        limite = 10
    try:
        produtos = buscar_produtos(query, limite)
        if not produtos:
            return
        exibir_resultados(produtos)
        salvar = input("\n  💾 Deseja salvar os resultados em CSV? (s/n): ").strip().lower()
        if salvar == "s":
            arquivo = salvar_csv(produtos, query)
            print(f"\n  ✅ Dados salvos em: {arquivo}\n")
        else:
            print("\n  👋 Até mais!\n")
    except requests.exceptions.ConnectionError:
        print("\n  ❌ Erro de conexão. Verifique sua internet.")
    except requests.exceptions.HTTPError as e:
        print(f"\n  ❌ Erro na API: {e}")
    except Exception as e:
        print(f"\n  ❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()
