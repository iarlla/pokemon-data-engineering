import requests
from src.config.settings import settings
from src.utils.logger import logger

class APIClient:
    def __init__(self):
        self.base_url = settings.API_BASE_URL
        self.username = settings.API_USERNAME
        self.password = settings.API_PASSWORD
        self.token = None

    def get_token(self):
        """Realiza o login e armazena o token JWT."""
        url = f"{self.base_url}/login"  # Ajuste conforme a documentação da API
        payload = {
            "username": self.username,
            "password": self.password
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status() 
            
            data = response.json()
            self.token = data.get("access_token")
            logger.info("🔑 Token JWT obtido com sucesso!")
            return self.token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao autenticar na API: {e}")
            return None

    def fetch_data(self, endpoint: str):
        """Busca dados de um endpoint específico usando o token JWT."""
        if not self.token:
            self.get_token()

        url = f"{self.base_url}/{endpoint}"
        headers = {"Authorization": f"Bearer {self.token}"}

        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            logger.info(f"📡 Dados extraídos do endpoint: {endpoint}")
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao buscar dados no endpoint {endpoint}: {e}")
            return None

# Instância para uso no pipeline
api_client = APIClient()

# Teste Unitários rápido ao rodar este módulo diretamente
"""
if __name__ == "__main__":
    # 1. Tenta obter o token
    print("\n--- Testando Autenticação ---")
    token = api_client.get_token()
    
    if token:
        print(f"Token recebido: {token[:10]}... (sucesso)")
        
        # 2. Tenta buscar dados de um endpoint (exemplo: 'pokemons')
        # Verifique na documentação da API qual o nome correto do endpoint
        print("\n--- Testando Busca de Dados ---")
        dados = api_client.fetch_data("pokemons") 
        
        if dados:
            print(f"Sucesso! Recebidos {len(dados)} registros.")
            # Mostra o primeiro registro apenas para conferir a estrutura
            if isinstance(dados, list) and len(dados) > 0:
                print(f"Exemplo de dado: {dados[0]}")
        else:
            print("❌ Falha ao buscar dados ou endpoint incorreto.")
    else:
        print("❌ Falha na autenticação. Verifique seu .env e se a API está online.")
"""