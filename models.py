from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String

# Instância do SQLAlchemy
db = SQLAlchemy()

class Usuario(db.Model):
    __tablename__ = 'rl_usuarios'
    
    cd_seq_rl_usuarios = db.Column(db.Integer, primary_key=True)
    no_usuario = db.Column(db.String(80), nullable=False)
    ds_email = db.Column(db.String(50), unique=True, nullable=False)
    ds_senha = db.Column(db.String(255), nullable=False)
    ds_perfil = db.Column(db.String(50), nullable=False)  # Ex: 'Master', 'Cadastrador', 'Julgador', 'Diretor', 'Gerente'
    ds_perfil_original = db.Column(db.String(50))  # Novo campo para armazenar o perfil original
    dt_criacao = db.Column(db.DateTime, default=db.func.current_timestamp())

    def set_password(self, password):
        self.ds_senha = generate_password_hash(password)

# Modelo para a tabela 'tb_premio'
class Premio(db.Model):
    __tablename__ = 'tb_premio'
    cd_seq_tb_premio = db.Column(db.Integer, primary_key=True)
    no_premio = db.Column(db.String(255), nullable=False)

# Modelo para a tabela 'tb_categoria'
class Categoria(db.Model):
    __tablename__ = 'tb_categoria'
    cd_seq_tb_categoria = db.Column(db.Integer, primary_key=True)
    ds_categoria = db.Column(db.String(80), nullable=False)

# Modelo para a tabela 'tb_concessionaria'
class Concessionaria(db.Model):
    __tablename__ = 'tb_concessionaria'  # Nome da tabela no banco de dados

    cd_seq_tb_concessionaria = db.Column(db.Integer, primary_key=True)
    no_razao_social = db.Column(db.String(100), nullable=False)
    nu_cnpj = db.Column(db.String(20), nullable=False)
    no_nome_fantasia = db.Column(db.String(255), nullable=False)
    cd_seq_tb_premio = db.Column(db.Integer, db.ForeignKey('tb_premio.cd_seq_tb_premio'))  # Verifique se a referência está correta

    premio = db.relationship('Premio', backref='concessionarias')



# Modelo para a tabela 'rl_medida_destaque'
class MedidaDestaque(db.Model):
    __tablename__ = 'rl_medida_destaque'
    cd_seq_rl_medida_destaque = db.Column(db.Integer, primary_key=True)
    cd_seq_tb_premio = db.Column(db.Integer, db.ForeignKey('tb_premio.cd_seq_tb_premio'))
    cd_seq_tb_categoria = db.Column(db.Integer, db.ForeignKey('tb_categoria.cd_seq_tb_categoria'))
    cd_seq_tb_concessionaria = db.Column(db.Integer, db.ForeignKey('tb_concessionaria.cd_seq_tb_concessionaria'))
    cd_seq_rl_usuarios = db.Column(db.Integer, db.ForeignKey('rl_usuarios.cd_seq_rl_usuarios'), nullable=False)
    no_responsavel = db.Column(db.String(80), nullable=False)
    nu_cpf = db.Column(db.String(14), nullable=False)
    ds_email = db.Column(db.String(50), nullable=False)
    nu_telefone = db.Column(db.String(15))
    ds_equipe_principal = db.Column(db.Text)
    ds_titulo_medida = db.Column(db.String(255), nullable=False)
    ds_descricao_medida = db.Column(db.Text)
    dt_inicio = db.Column(db.Date)
    dt_implementacao = db.Column(db.Date)
    ds_justificativa = db.Column(db.Text)
    ds_relevancia = db.Column(db.Text)
    ds_inovacao = db.Column(db.Text)
    ds_eficiencia = db.Column(db.Text)
    ds_replicabilidade = db.Column(db.Text)
    ds_barreiras_encontradas = db.Column(db.Text)
    ds_barreiras_vencidas = db.Column(db.Text)
    ds_fatores_sucesso = db.Column(db.Text)
    ds_video_url = db.Column(db.String(255))
    ds_possui_arquivos = db.Column(db.Boolean, default=False)  # Esta é a coluna problemática
    
    # Relacionamentos
    premio = db.relationship('Premio', backref='medidas')
    categoria = db.relationship('Categoria', backref='medidas')
    concessionaria = db.relationship('Concessionaria', backref='medidas')
    arquivos = db.relationship('Arquivo', backref='medida', lazy=True)
    julgamentos = db.relationship('Julgamento', backref='medida', lazy=True)

# Modelo para a tabela 'rl_julgamento'
class Julgamento(db.Model):
    __tablename__ = 'rl_julgamento'
    cd_seq_rl_julgamento = db.Column(db.Integer, primary_key=True)
    cd_seq_rl_medida_destaque = db.Column(db.Integer, db.ForeignKey('rl_medida_destaque.cd_seq_rl_medida_destaque'), nullable=False)
    cd_seq_rl_usuarios = db.Column(db.Integer, db.ForeignKey('rl_usuarios.cd_seq_rl_usuarios'), nullable=False)
  
    nu_resultado_obtido = db.Column(db.Float, nullable=False)
    nu_grau_replicabilidade = db.Column(db.Float, nullable=False)
    nu_eficiencia_recursos = db.Column(db.Float, nullable=False)
    nu_grau_inovacao = db.Column(db.Float, nullable=False)
    nu_nota_final = db.Column(db.Float, nullable=False)
    ds_comentarios = db.Column(db.Text)

# Modelo para a tabela 'rl_arquivo'
class Arquivo(db.Model):
    __tablename__ = 'rl_arquivo'
    cd_seq_rl_arquivo = db.Column(db.Integer, primary_key=True)
    cd_seq_rl_medida_destaque = db.Column(db.Integer, db.ForeignKey('rl_medida_destaque.cd_seq_rl_medida_destaque'), nullable=False)
    cd_seq_rl_usuarios = db.Column(db.Integer, db.ForeignKey('rl_usuarios.cd_seq_rl_usuarios'), nullable=False)
  
    ds_arquivo = db.Column(db.String(255), nullable=False)
    ds_tipo_arquivo = db.Column(db.String(50), nullable=False)
    ds_caminho_arquivo = db.Column(db.String(255), nullable=False)
    dt_upload = db.Column(db.DateTime, default=db.func.current_timestamp())

