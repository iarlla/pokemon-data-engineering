import sys
from loguru import logger

# Configuração básica do logger
# Ele vai mostrar mensagens no terminal e também pode salvar em um arquivo
logger.remove()  # Remove a configuração padrão para customizarmos
logger.add(
    sys.stderr, 
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)

# Se quiser salvar logs em um arquivo na pasta do projeto:
logger.add("logs/app.log", rotation="500 MB", level="INFO")

# Exportamos o logger para ser usado em outros arquivos
__all__ = ["logger"]