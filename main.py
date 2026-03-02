import sys
from src.utils.logger import logger
from src.infrastructure.database import db_connector
from src.infrastructure.api_client import api_client
from src.pipeline.extract import extractor 
from src.pipeline.transform import transformer
from src.pipeline.load import loader
from src.pipeline.gold import gold_processor

def main():
    logger.info("🚀 Iniciando Pipeline de Dados Pokémon")

    # ==========================================
    # ETAPA 1: VALIDAÇÃO DE INFRAESTRUTURA
    # ==========================================    
    logger.info("--- ETAPA 1: Validando Conexão com PostgreSQL ---")
    if not db_connector.test_connection():
        logger.critical("❌ Falha crítica: Não foi possível conectar ao banco. Abortando.")
        sys.exit(1)
    
    # ==========================================
    # ETAPA 2: AUTENTICAÇÃO
    # ==========================================
    logger.info("--- ETAPA 2: Autenticação na API ---")
    token = api_client.get_token()
    if not token:
        # A API é pública, então apenas registramos o erro sem parar o código
        logger.warning("⚠️ Falha na autenticação (Token não obtido). Seguindo sem JWT...")

    # ==========================================
    # ETAPA 3: EXTRAÇÃO (BRONZE LAYER)
    # ==========================================
    logger.info("--- ETAPA 3: Extração de Dados Brutos ---")
    raw_data = extractor.extract_all(
        endpoint="pokemon",     # endpoint da API
        key_name="pokemons"     # chave que contém a lista no JSON
    )
    if not raw_data:
        logger.warning("⚠️ Nenhum Pokémon retornado na extração básica.")
        sys.exit(1)
    logger.success(f"✅ Lista básica extraída: {len(raw_data)} registros salvos na Bronze.")

    logger.info("--- ETAPA 3.1: Extração de Detalhes dos Pokémons ---")
    detailed_data = extractor.extract_pokemon_details(raw_data)
    if detailed_data:
        logger.success(f"✅ Extração de detalhes concluída.")
    else:
        logger.warning("⚠️ Nenhum dado retornado na extração de detalhes.")

    # ==========================================
    # ETAPA 4: TRANSFORMAÇÃO DE POKÉMONS (SILVER LAYER)
    # ==========================================
    logger.info("--- ETAPA 4: Transformação e Limpeza ---")
    df_pokemons = transformer.transform_pokemons()
    
    if df_pokemons is not None:
        logger.success(f"✅ Transformação concluída: Tabela com {df_pokemons.shape[0]} linhas e {df_pokemons.shape[1]} colunas.")
    else:
        logger.warning("⚠️ Falha na transformação.")

    # ==========================================
    # ETAPA 5: PROCESSAMENTO DE COMBATES
    # ==========================================
    logger.info("--- ETAPA 5: Extração, Transformação e Carga de Combates ---")
    raw_combats = extractor.get_existing_data("combats")
    
    if not raw_combats:
        raw_combats = extractor.extract_all(endpoint="combats", key_name="combats")
        
    if raw_combats:
        df_combats = transformer.transform_combats(raw_combats)
        loader.load_combats_to_db(df_combats)
    else:
        logger.warning("⚠️ Nenhum combate para processar.")

    # ==========================================
    # ETAPA 6: CARGA DE POKÉMONS NO BANCO
    # ==========================================
    logger.info("--- ETAPA 6: Carga de Pokémons no Banco de Dados ---")
    if df_pokemons is not None:
        loader.load_pokemons_to_db(df_pokemons)
    else:
        logger.warning("⚠️ Não há dados transformados para carregar no banco.")

    # ==========================================
    # ETAPA 7: CAMADA ANALÍTICA (GOLD LAYER)
    # ==========================================
    # Importante: A Camada Gold só pode rodar APÓS as tabelas estarem no banco
    logger.info("--- ETAPA 7: Processamento Analítico (Gold Layer) ---")
    gold_processor.process_gold_layer()

    # ==========================================
    # FINALIZAÇÃO
    # ==========================================
    logger.success("✨ Pipeline Completo finalizado com sucesso!")

if __name__ == "__main__":
    # O "Melhor dos Mundos": Execução protegida por tratamento de erros global
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("🛑 Execução interrompida manualmente pelo usuário (Ctrl+C).")
    except Exception as e:
        # O logger.exception grava o erro E a linha exata onde ele ocorreu (Traceback)
        logger.exception(f"💥 Ocorreu um erro inesperado durante o pipeline: {e}")
        sys.exit(1)