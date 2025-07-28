
import os

# config.py
import os

class Config:
    # Configurações gerais
    SECRET_KEY = os.getenv('SECRET_KEY', 'sua_chave_secreta')

    SQLALCHEMY_DATABASE_URI = 'postgresql+psycopg2://postgres:livre@10.40.2.90:5432/bd_antt_premio'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = os.urandom(24)  # Já existente
    SECURITY_PASSWORD_SALT = os.urandom(16)  # Novo: Sal para o token

    MAIL_SERVER = 'relay.antt.gov.br'
    MAIL_PORT = 25
    MAIL_USE_TLS = True  # ou True, se for suportado
    MAIL_USE_SSL = False
    MAIL_USERNAME = None  # Assumindo que o servidor não requer autenticação
    MAIL_PASSWORD = None
    MAIL_DEFAULT_SENDER = 'premiodestaque2024@antt.gov.br'
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'premiodestaque2024@antt.gov.br')

    



    

# Configuração específica para o ambiente de desenvolvimento
class DevelopmentConfig(Config):
    DEBUG = False

# Configuração específica para o ambiente de produção
class ProductionConfig(Config):
    DEBUG = False
    # Outras configurações específicas para produção

# Configuração específica para testes
#class TestingConfig(Config):
#    TESTING = True
#    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # Banco de dados em memória para testes

