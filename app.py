import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, Usuario, Concessionaria, Categoria, Premio
from config import Config
from flask_mail import Mail, Message
from flask import send_from_directory
from functools import wraps
from utils import login_required


from PIL import Image, ImageDraw, ImageFont
import random
import string
from io import BytesIO
import base64
from itsdangerous import URLSafeTimedSerializer

from flask_cors import CORS

from werkzeug.exceptions import HTTPException
from app_dashboard import dashboard_bp  # Certifique-se de importar o dashboard_bp


def send_email(to, subject, template):
    msg = Message(
        subject,
        recipients=[to],
        html=template,
        sender=os.environ.get('MAIL_DEFAULT_SENDER')
    )
    mail.send(msg)

def send_reset_email(user):
    token = generate_reset_token(user.ds_email)
    reset_url = url_for('reset_password', token=token, _external=True)
    subject = "Redefinição de Senha"
    html = render_template('reset_password.html', reset_url=reset_url)
    send_email(user.ds_email, subject, html)

def generate_reset_token(email):
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    return serializer.dumps(email, salt=app.config['SECURITY_PASSWORD_SALT'])

def confirm_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt=app.config['SECURITY_PASSWORD_SALT'],
            max_age=expiration
        )
    except:
        return False
    return email

# Funções para gerar o CAPTCHA
def generate_captcha_text(length=6):
    characters = string.ascii_uppercase + string.digits
    captcha_text = ''.join(random.choice(characters) for _ in range(length))
    return captcha_text

def generate_captcha_image(captcha_text):
    width, height = 150, 50
    image = Image.new('RGB', (width, height), color=(255, 255, 255))
    font = ImageFont.truetype('/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf', 36)
    draw = ImageDraw.Draw(image)

    # Usar textbbox para obter a largura e altura do texto
    bbox = draw.textbbox((0, 0), captcha_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    text_x = (width - text_width) // 2
    text_y = (height - text_height) // 2
    draw.text((text_x, text_y), captcha_text, font=font, fill=(0, 0, 0))

    for _ in range(random.randint(1, 10)):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line(((x1, y1), (x2, y2)), fill=(0, 0, 0), width=1)

    return image

def image_to_base64(image):
    buffered = BytesIO()
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# Inicialização das extensões fora da função create_app
mail = Mail()

def create_app():
    app = Flask(__name__)
    CORS(app)

    # Configurações da aplicação
    app.config.from_object(Config)
    app.secret_key = os.urandom(24)  # Chave secreta para as sessões

    # Inicialização das extensões com a aplicação
    db.init_app(app)
    mail.init_app(app)

    # Configuração da pasta de uploads
    app.config['UPLOAD_FOLDER'] = '/home/paulo.zuza/Premio_ANTT/arquivos/'

    # Função para verificar se o usuário está logado
    def login_required(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'usuario_id' not in session:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    
    # Aqui adicionamos o manipulador de exceções global
    @app.errorhandler(Exception)
    def handle_exception(e):
        # Se for uma exceção HTTP, use o código de status HTTP da exceção
        code = 500
        if isinstance(e, HTTPException):
            code = e.code
        return jsonify(success=False, message=str(e)), code


    # Proteção das rotas contra acessos não autorizados
    @app.before_request
    def proteger_rotas():
        rotas_protegidas = [
            '/relatorio/grafico/relatorio/grafico/relatorio', 
            '/julgamento/julgamento/gerar_pdf/173', 
            '/relatorio/pdf/relatorio/pdf/relatorio', 
            '/relatorio/grafico/relatorio/grafico/relatorio', 
            '/julgamento/listagem_medidas', 
            '/julgamento/detalhes/', 
            '/cadastro/'
        ]

        if 'usuario_id' not in session and request.endpoint not in ['login', 'register', 'forgot_password', 'static']:
            return redirect(url_for('login'))

        # Verifica se a rota acessada está na lista de rotas protegidas
        if request.path in rotas_protegidas and 'usuario_id' not in session:
            return redirect(url_for('login'))

    # Registro dos blueprints
    with app.app_context():
        from app_cadastro import cadastro_bp
        from app_julgamento import julgamento_bp
        from app_relatorio import relatorio_bp
        from app_relatorio_grafico import relatorio_grafico_bp
        from app_relatorio_pdf import relatorio_pdf_bp

        # Registrar os Blueprints com os respectivos prefixos de URL
        app.register_blueprint(cadastro_bp, url_prefix='/cadastro')
        app.register_blueprint(julgamento_bp, url_prefix='/julgamento')
        app.register_blueprint(relatorio_bp, url_prefix='/relatorio')
        app.register_blueprint(relatorio_grafico_bp, url_prefix='/relatorio/grafico')
        app.register_blueprint(relatorio_pdf_bp, url_prefix='/relatorio/pdf')
        
        #app.register_blueprint(cadastro_bp)
        app.register_blueprint(dashboard_bp)  # Registrar o dashboard_bp

    # Rota de login
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            captcha_user_input = request.form.get('captcha')
            captcha_text = request.form.get('captcha_text')

            # Verificar o CAPTCHA
            if captcha_user_input != captcha_text:
                flash('CAPTCHA incorreto. Por favor, tente novamente.', 'error')
                return redirect(url_for('login'))

            # Buscar usuário no banco de dados
            usuario = Usuario.query.filter_by(ds_email=email).first()

            # Verificar se o usuário existe e se a senha está correta
            if usuario and check_password_hash(usuario.ds_senha, password):
                session['usuario_id'] = usuario.cd_seq_rl_usuarios
                session['perfil'] = usuario.ds_perfil
                session['nome_usuario'] = usuario.no_usuario

                return redirect(url_for('dashboard'))
            else:
                flash('Credenciais inválidas, por favor tente novamente.', 'error')
                return redirect(url_for('login'))

        # Geração do CAPTCHA para o formulário de login
        captcha_text = generate_captcha_text()
        captcha_image = generate_captcha_image(captcha_text)
        captcha_base64 = image_to_base64(captcha_image)

        return render_template('login.html', captcha_image=captcha_base64, captcha_text=captcha_text)

    # Rota de registro (register.html) 
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            try:
                nome = request.form.get('nome')
                email = request.form.get('email')
                senha = request.form.get('senha')
                captcha_user_input = request.form.get('captcha')
                captcha_text = request.form.get('captcha_text')

                # Verificar o CAPTCHA
                if captcha_user_input != captcha_text:
                    flash('CAPTCHA incorreto. Por favor, tente novamente.', 'error')
                    return redirect(url_for('register'))

                # Validações básicas
                if not nome or not email or not senha:
                    flash('Por favor, preencha todos os campos.', 'error')
                    return redirect(url_for('register'))

                # Verificar se o email já está cadastrado
                usuario_existente = Usuario.query.filter_by(ds_email=email).first()
                if usuario_existente:
                    flash('E-mail já cadastrado. Por favor, faça login.', 'error')
                    return redirect(url_for('login'))

                # Hash da senha usando pbkdf2:sha256
                hashed_password = generate_password_hash(senha, method='pbkdf2:sha256')

                # Criar novo usuário com o perfil 'Cadastrador'
                novo_usuario = Usuario(
                    no_usuario=nome,
                    ds_email=email,
                    ds_senha=hashed_password,
                    ds_perfil='Cadastrador'
                )

                # Adicionar e comitar o novo usuário no banco de dados
                db.session.add(novo_usuario)
                db.session.commit()
                flash('Cadastro realizado com sucesso! Você já pode fazer login.', 'success')
                return redirect(url_for('login'))

            except Exception as e:
                db.session.rollback()
                print(f"Erro ao salvar o usuário: {e}")
                return jsonify(success=False, message=f"Ocorreu um erro ao tentar salvar o usuário: {str(e)}")

        # Geração do CAPTCHA para o formulário de registro
        captcha_text = generate_captcha_text()
        captcha_image = generate_captcha_image(captcha_text)
        captcha_base64 = image_to_base64(captcha_image)

        return render_template('register.html', captcha_image=captcha_base64, captcha_text=captcha_text)

    # Rota de esqueci a senha
    @app.route('/forgot_password', methods=['GET', 'POST'])
    def forgot_password():
        if request.method == 'POST':
            email = request.form.get('email')
            captcha_user_input = request.form.get('captcha')
            captcha_text = request.form.get('captcha_text')
        
            # Verificar o CAPTCHA
            if captcha_user_input != captcha_text:
                flash('CAPTCHA incorreto. Por favor, tente novamente.', 'error')
                return redirect(url_for('forgot_password'))

            user = Usuario.query.filter_by(ds_email=email).first()
            if user:
                send_reset_email(user)
                flash('Um email com instruções para redefinir sua senha foi enviado.', 'success')
                return redirect(url_for('login'))
            else:
                flash('E-mail não encontrado.', 'error')
                return redirect(url_for('forgot_password'))

        # Geração do CAPTCHA para o formulário
        captcha_text = generate_captcha_text()
        captcha_image = generate_captcha_image(captcha_text)
        captcha_base64 = image_to_base64(captcha_image)

        return render_template('forgot_password.html', captcha_image=captcha_base64, captcha_text=captcha_text)


    # Rota de redefinição de senha
    @app.route('/reset_password/<token>', methods=['GET', 'POST'])
    def reset_password(token):
        try:
            email = confirm_token(token)
        except:
            flash('O link de redefinição de senha é inválido ou expirou.', 'error')
            return redirect(url_for('login'))
        
        user = Usuario.query.filter_by(ds_email=email).first()
        if not user:
            flash('E-mail não encontrado.', 'error')
            return redirect(url_for('login'))

        if request.method == 'POST':
            senha = request.form.get('senha')
            hashed_password = generate_password_hash(senha, method='pbkdf2:sha256')
            user.ds_senha = hashed_password
            db.session.commit()
            flash('Sua senha foi atualizada!', 'success')
            return redirect(url_for('login'))

        return render_template('reset_password.html', token=token)

    # Rota do dashboard principal, protegida por autenticação
    @app.route('/dashboard')
    @login_required
    def dashboard():
        perfil = session.get('perfil')
        
        if perfil == 'Master':
            return render_template('index.html')  # Usando index.html como a página principal do Master
        elif perfil == 'Cadastrador':
            return render_template('index.html')
        elif perfil == 'Julgador':
            return render_template('index.html')
        elif perfil == 'Diretor':
            return render_template('index.html')
        elif perfil == 'Gerente':
            return render_template('index.html')
        else:
            flash('Perfil de usuário não autorizado.', 'error')
            return redirect(url_for('login'))

    # Rota para cadastro de usuários, restrita a Master
    @app.route('/cadastro_usuario', methods=['GET', 'POST'])
    @login_required
    def cadastro_usuario():
        if session.get('perfil') != 'Master':
            return jsonify(success=False, message='Acesso negado.')
        
        if request.method == 'POST':
            try:
                # Receber os dados do formulário
                nome = request.form.get('nome')
                email = request.form.get('email')
                senha = request.form.get('senha')
                perfil = request.form.get('perfil')
                
                # Validações básicas
                if not nome or not email or not senha or not perfil:
                    return jsonify(success=False, message='Por favor, preencha todos os campos.')
                
                # Verificar se o email já está cadastrado
                usuario_existente = Usuario.query.filter_by(ds_email=email).first()
                if usuario_existente:
                    return jsonify(success=False, message='E-mail já cadastrado.')
                
                # Hash da senha usando pbkdf2:sha256
                hashed_password = generate_password_hash(senha, method='pbkdf2:sha256')
                
                # Criar novo usuário com o perfil selecionado
                novo_usuario = Usuario(
                    no_usuario=nome,
                    ds_email=email,
                    ds_senha=hashed_password,
                    ds_perfil=perfil
                )
                
                # Adicionar e comitar o novo usuário no banco de dados
                db.session.add(novo_usuario)
                db.session.commit()
                return jsonify(success=True, message='Usuário cadastrado com sucesso!')
            
            except Exception as e:
                db.session.rollback()
                print(f"Erro ao salvar o usuário: {e}")
                return jsonify(success=False, message=f"Ocorreu um erro ao tentar salvar o usuário: {str(e)}")
        
        # Listar todos os usuários para exibição abaixo do formulário
        usuarios = Usuario.query.order_by(Usuario.no_usuario.asc()).all()
        
        return render_template('cadastro_usuario.html', usuarios=usuarios)

    # Rota para desabilitar usuários
    @app.route('/disable_users', methods=['POST'])
    @login_required
    def disable_users():
        if session.get('perfil') != 'Master':
            return jsonify(success=False, message='Acesso negado.')

        # Pega os IDs dos usuários que foram selecionados no formulário
        user_ids = request.form.getlist('disable_users')

        if not user_ids:
            flash('Nenhum usuário selecionado para desabilitar.', 'error')
            return redirect(url_for('cadastro_usuario'))

        try:
            # Desabilita os usuários selecionados
            usuarios_para_desabilitar = Usuario.query.filter(Usuario.cd_seq_rl_usuarios.in_(user_ids)).all()

            for usuario in usuarios_para_desabilitar:
                # Armazena o perfil atual no campo `ds_perfil_original` antes de desabilitar
                if usuario.ds_perfil_original is None:
                    usuario.ds_perfil_original = usuario.ds_perfil
                usuario.ds_perfil = 'Desabilitado'  # Define o perfil como "Desabilitado"

            # Salva as alterações no banco de dados
            db.session.commit()
            flash(f'{len(usuarios_para_desabilitar)} usuário(s) desabilitado(s) com sucesso!', 'success')
        except Exception as e:
            db.session.rollback()
            print(f"Erro ao desabilitar usuários: {e}")
            flash('Ocorreu um erro ao desabilitar os usuários.', 'error')

        return redirect(url_for('cadastro_usuario'))


    @app.route('/enable_users', methods=['POST'])
    @login_required
    def enable_users():
        if session.get('perfil') != 'Master':
            return jsonify(success=False, message='Acesso negado.')

        # Pega os IDs dos usuários que foram selecionados no formulário
        user_ids = request.form.getlist('disable_users')

        if not user_ids:
            flash('Nenhum usuário selecionado para reabilitar.', 'error')
            return redirect(url_for('cadastro_usuario'))

        try:
            # Recupera os usuários que precisam ser reabilitados
            usuarios_para_habilitar = Usuario.query.filter(Usuario.cd_seq_rl_usuarios.in_(user_ids)).all()

            for usuario in usuarios_para_habilitar:
                if usuario.ds_perfil == 'Desabilitado':
                    # Restaura o perfil original e limpa o campo `ds_perfil_original`
                    if usuario.ds_perfil_original:
                        usuario.ds_perfil = usuario.ds_perfil_original
                        usuario.ds_perfil_original = None  # Limpa o campo de perfil original
                    else:
                        flash(f'O usuário {usuario.no_usuario} não tem um perfil original salvo.', 'warning')

            # Salva as alterações no banco de dados
            db.session.commit()
            flash(f'{len(usuarios_para_habilitar)} usuário(s) reabilitado(s) com sucesso!', 'success')
        except Exception as e:
            db.session.rollback()
            print(f"Erro ao reabilitar usuários: {e}")
            flash('Ocorreu um erro ao reabilitar os usuários.', 'error')

        return redirect(url_for('cadastro_usuario'))


    # Rota de logout
    @app.route('/logout')
    @login_required
    def logout():
        session.pop('usuario_id', None)
        session.pop('perfil', None)
        session.pop('nome_usuario', None)
        return redirect(url_for('login'))

    @app.route('/')
    def index():
        return redirect(url_for('login'))

    @app.route('/arquivos/<path:filename>')
    @login_required
    def download_file(filename):
        return send_from_directory(os.path.join(app.root_path, 'arquivos'), filename)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
