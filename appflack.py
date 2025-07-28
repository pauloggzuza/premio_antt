from flask import Flask, render_template
from models import db
from app_cadastro import cadastro_bp
from app_julgamento import julgamento_bp
from app_relatorio import relatorio_bp
from app_relatorio_grafico import relatorio_grafico_bp
from app_relatorio_pdf import relatorio_pdf_bp

def create_app():
    app = Flask(__name__)
    
    # Configurações da aplicação
    app.config.from_object('config.Config')
    
    # Inicialização da extensão do banco de dados
    db.init_app(app)

    # Configuração da pasta de uploads
    app.config['UPLOAD_FOLDER'] = 'home/paulo.zuza@srvm1165/Premio_ANTT/arquivos/'

    # Registro dos blueprints
    app.register_blueprint(cadastro_bp, url_prefix='/cadastro')
    app.register_blueprint(julgamento_bp, url_prefix='/julgamento')
    app.register_blueprint(relatorio_bp, url_prefix='/relatorio')
    app.register_blueprint(relatorio_grafico_bp, url_prefix='/relatorio/grafico')
    app.register_blueprint(relatorio_pdf_bp, url_prefix='/relatorio/pdf')

    # Rota principal
    @app.route('/')
    def index():
        return render_template('index.html')

    return app
if __name__ == '__main__':
    app = create_app()
    app.run(host='10.40.2.90', port=5000, debug=True)
