from flask import Flask
from models import db, MedidaDestaque, Julgamento, Arquivo  # Ajuste aqui

app = Flask(__name__)

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://postgres:livre@localhost:5432/BD_ANTT_PREMIO'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar a aplicação com o banco de dados
db.init_app(app)

def limpar_tabelas():
    with app.app_context():
        try:
            # Apagar registros nas tabelas dependentes primeiro (para respeitar as chaves estrangeiras)
            db.session.query(Julgamento).delete()
            db.session.query(Arquivo).delete()  # Ajuste aqui
            
            # Apagar registros na tabela principal
            db.session.query(MedidaDestaque).delete()

            # Confirmar as mudanças no banco de dados
            db.session.commit()
            print("Tabelas limpas com sucesso.")
        except Exception as e:
            db.session.rollback()
            print(f"Erro ao limpar as tabelas: {e}")

if __name__ == "__main__":
    limpar_tabelas()
