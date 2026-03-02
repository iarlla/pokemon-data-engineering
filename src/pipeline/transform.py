import os
import pandas as pd
from datetime import datetime
from src.utils.logger import logger

class DataTransformer:
    def __init__(self):
        self.bronze_path = "data/bronze"
        self.silver_path = "data/silver"

    def transform_pokemons(self):
        """Lê da Bronze, limpa os dados e salva na Silver."""
        date_str = datetime.now().strftime("%Y-%m-%d")
        bronze_file = os.path.join(self.bronze_path, date_str, "pokemon_details.json")

        if not os.path.exists(bronze_file):
            logger.error(f"❌ Arquivo bruto não encontrado: {bronze_file}")
            return None

        logger.info("🧹 Iniciando limpeza dos dados (Silver Layer)...")
        
        # 1. Carrega os dados para um DataFrame do Pandas
        df = pd.read_json(bronze_file).copy()  

        # 2. Transformações
        # Remove espaços em branco extras dos nomes (ex: " Farfetch'd " -> "Farfetch'd")
        df['name'] = df['name'].str.strip()
        
        # Extrair número da geração (Gen1 → 1)
        df["generation"] = (
            df["generation"]
            .astype(str)
            .str.extract(r'(\d+)')  # pega apenas números
            .astype(int)
        )
        # Converte a coluna 'legendary' de string ("False"/"True") para Booleano (False/True)
        df['legendary'] = df['legendary'].astype(str).str.lower() == 'true'
        
        # Separar tipos e juntar com vírgula para compatibilidade com CSV/SQL
        df["types"] = df["types"].str.split("/")
        df["types"] = df["types"].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)
        
        # Garante que os atributos de combate sejam numéricos
        num_cols = ['hp', 'attack', 'defense', 'sp_attack', 'sp_defense', 'speed']
        for col in num_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        # Criar métrica derivada (total_stats)
        df["total_stats"] = (
            df["hp"] + df["attack"] + df["defense"] + 
            df["sp_attack"] + df["sp_defense"] + df["speed"]
        )
        
        # 3. Salva o resultado na camada Silver em formato CSV
        target_dir = os.path.join(self.silver_path, date_str)
        os.makedirs(target_dir, exist_ok=True)
        silver_file = os.path.join(target_dir, "pokemons_cleaned.csv")
        df.to_csv(silver_file, index=False, encoding="utf-8")

        # --- Salvamento em PARQUET ---
        target_dir = os.path.join(self.silver_path, date_str)
        os.makedirs(target_dir, exist_ok=True)
        silver_file = os.path.join(target_dir, "pokemons_cleaned.parquet")
        df.to_parquet(silver_file, engine='pyarrow', index=False)
        
        logger.info(f"💾 Dados limpos salvos em: {silver_file}")
        return df

    def transform_combats(self, raw_data):
        """Limpa os dados de combates."""
        logger.info("🧹 Transformando dados de Combates...")
        df = pd.DataFrame(raw_data)
        
        # Garante que os IDs sejam inteiros numéricos
        cols = ['first_pokemon', 'second_pokemon', 'winner']
        for col in cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df = df.dropna().astype(int) # Remove valores nulos, se houver

        # --- Tratamento Silver: Salvamento do CSV ---
        date_str = datetime.now().strftime("%Y-%m-%d")
        target_dir = os.path.join(self.silver_path, date_str)
        os.makedirs(target_dir, exist_ok=True)
        silver_file = os.path.join(target_dir, "combats_cleaned.csv")
        df.to_csv(silver_file, index=False, encoding="utf-8")
        logger.info(f"💾 Dados de combates limpos e salvos em: {silver_file}")

        # --- Salvamento em PARQUET ---
        date_str = datetime.now().strftime("%Y-%m-%d")
        target_dir = os.path.join(self.silver_path, date_str)
        os.makedirs(target_dir, exist_ok=True)
        silver_file = os.path.join(target_dir, "combats_cleaned.parquet")
        df.to_parquet(silver_file, engine='pyarrow', index=False)
        logger.info(f"💾 Combates salvos em Parquet: {silver_file}")

        return df

transformer = DataTransformer()