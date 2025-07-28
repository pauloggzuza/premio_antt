import os
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, send_from_directory, current_app,  flash
from werkzeug.utils import secure_filename
from models import Premio, Categoria, Concessionaria, MedidaDestaque, Arquivo
from flask_mail import Message
from app import db, mail  # Certifique-se de importar db e mail corretamente
from utils import login_required
from flask import redirect, url_for, session



cadastro_bp = Blueprint('cadastro', __name__)

UPLOAD_FOLDER = '/home/paulo.zuza/Premio_ANTT/arquivos/'
ALLOWED_EXTENSIONS = {'pdf', 'mp4', 'mov', 'avi'}

# Configuração de upload
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@cadastro_bp.route('/', methods=['GET', 'POST'])
def cadastro_home():
    premios = Premio.query.all()  # Carregar todos os prêmios
    categorias = Categoria.query.all()  # Carregar todas as categorias

    if request.method == 'POST':
        try:
            # Capturando os dados do formulário
            cd_seq_tb_premio = request.form.get('premio_id')
            cd_seq_tb_categoria = request.form.get('categoria_id')
            cd_seq_tb_concessionaria = request.form.get('concessionaria_id')

            titulo_medida = request.form.get('titulo_medida')

            # Verificação de título duplicado
            projeto_existente = MedidaDestaque.query.filter_by(ds_titulo_medida=titulo_medida).first()
            if projeto_existente:
                return jsonify(success=False, message=f"Erro: Já existe um Projeto cadastrado com este título: {titulo_medida}")

            # Verifique se os campos obrigatórios estão preenchidos
            if not cd_seq_tb_premio or not cd_seq_tb_categoria or not cd_seq_tb_concessionaria:
                return jsonify(success=False, message="Erro: Todos os campos obrigatórios devem ser preenchidos")

            # Obter o ID do usuário logado
            cd_seq_rl_usuarios = session.get('usuario_id')
            if not cd_seq_rl_usuarios:
                return jsonify(success=False, message="Erro: Usuário não autenticado.")

            no_responsavel = request.form.get('responsavel_nome')
            nu_cpf = request.form.get('responsavel_cpf').replace('.', '').replace('-', '')
            ds_email = request.form.get('email_responsavel')
            nu_telefone = request.form.get('telefone_responsavel')
            ds_equipe_principal = request.form.get('equipe_principal')
            ds_titulo_medida = request.form.get('titulo_medida')
            ds_descricao_medida = request.form.get('descricao_medida')
            dt_inicio = request.form.get('data_inicio') or None
            dt_implementacao = request.form.get('data_implementacao') or None
            ds_justificativa = request.form.get('justificativa_medida')
            ds_relevancia = request.form.get('relevancia_medida')
            ds_inovacao = request.form.get('inovacao_medida')
            ds_eficiencia = request.form.get('eficiencia_recursos')
            ds_replicabilidade = request.form.get('grau_replicabilidade')
            ds_barreiras_encontradas = request.form.get('barreiras_encontradas')
            ds_barreiras_vencidas = request.form.get('barreiras_vencidas')
            ds_fatores_sucesso = request.form.get('fatores_sucesso')
            ds_video_url = request.form.get('video_url')

            # Adicionando o dia 01 às datas para corresponder ao formato esperado
            if dt_inicio:
                dt_inicio = f"{dt_inicio}-01"  # Adiciona o dia 01
            if dt_implementacao:
                dt_implementacao = f"{dt_implementacao}-01"  # Adiciona o dia 01

            # Validação da data de implementação para garantir que esteja no ano de 2024
            if dt_implementacao:
                implementacao_date = datetime.strptime(dt_implementacao, "%Y-%m-%d")
                if implementacao_date.year != 2024:
                    return jsonify(success=False, message="Erro: A data de implementação deve ser no ano de 2024.")

            # Criando nova instância de MedidaDestaque
            nova_medida = MedidaDestaque(
                cd_seq_tb_premio=cd_seq_tb_premio,
                cd_seq_tb_categoria=cd_seq_tb_categoria,
                cd_seq_tb_concessionaria=cd_seq_tb_concessionaria,
                cd_seq_rl_usuarios=cd_seq_rl_usuarios,  # Atribuir o ID do usuário logado
                no_responsavel=no_responsavel,
                nu_cpf=nu_cpf,
                ds_email=ds_email,
                nu_telefone=nu_telefone,
                ds_equipe_principal=ds_equipe_principal,
                ds_titulo_medida=ds_titulo_medida,
                ds_descricao_medida=ds_descricao_medida,
                dt_inicio=dt_inicio,
                dt_implementacao=dt_implementacao,
                ds_justificativa=ds_justificativa,
                ds_relevancia=ds_relevancia,
                ds_inovacao=ds_inovacao,
                ds_eficiencia=ds_eficiencia,
                ds_replicabilidade=ds_replicabilidade,
                ds_barreiras_encontradas=ds_barreiras_encontradas,
                ds_barreiras_vencidas=ds_barreiras_vencidas,
                ds_fatores_sucesso=ds_fatores_sucesso,
                ds_video_url=ds_video_url,
                ds_possui_arquivos=False  # Será atualizado depois, se arquivos forem enviados
            )

            # Adiciona a medida à sessão do banco de dados
            db.session.add(nova_medida)
            db.session.flush()  # Garante que a nova medida tenha um ID antes de prosseguir

            # Processando arquivos
            files = request.files.getlist('files[]')
            for file in files:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    save_path = os.path.join(UPLOAD_FOLDER, filename)

                    # Verifica se o diretório de upload existe, senão, cria-o
                    if not os.path.exists(UPLOAD_FOLDER):
                        os.makedirs(UPLOAD_FOLDER)

                    try:
                        file.save(save_path)

                        # Criar instância de Arquivo
                        novo_arquivo = Arquivo(
                            cd_seq_rl_medida_destaque=nova_medida.cd_seq_rl_medida_destaque,
                            ds_arquivo=filename,
                            ds_tipo_arquivo=file.mimetype,
                            ds_caminho_arquivo=save_path
                        )

                        db.session.add(novo_arquivo)
                        nova_medida.ds_possui_arquivos = True  # Atualiza o status de arquivos

                    except Exception as e:
                        db.session.rollback()
                        return jsonify(success=False, message=f"Erro ao salvar o arquivo {filename}: {e}")

            # Confirma a transação no banco de dados
            db.session.commit()

            return jsonify(success=True, redirect_url=url_for('dashboard.dashboard'))
            #return jsonify(success=True, title=ds_titulo_medida, redirect_url=url_for('dashboard.dashboard'))



        except Exception as e:
            db.session.rollback()
            print(f"Erro ao salvar os dados: {str(e)}")  # Adiciona um print para ver o erro no console
            return jsonify(success=False, message=f"Ocorreu um erro ao tentar salvar o projeto: {str(e)}")

    return render_template('CadProjeto.html', premios=premios, categorias=categorias)

#def enviar_email(destinatario, nome_responsavel, titulo_projeto, nome_premio, nome_categoria, data_gravacao):
#    """Função para enviar e-mail de confirmação"""
#    with current_app.app_context():  # Certifique-se de que o contexto da aplicação está ativo
#        msg = Message(
#            subject="Confirmação de Cadastro de Projeto",
#            recipients=[destinatario],
#            body=f"""
#           Olá {nome_responsavel},
#
#            O projeto "{titulo_projeto}" foi cadastrado com sucesso.
#
#            Detalhes do cadastro:
#            - Título do Projeto: {titulo_projeto}
#            - Prêmio: {nome_premio}
#            - Categoria: {nome_categoria}
#            - Data da Gravação: {data_gravacao}
#            Atenciosamente,
#            Equipe: Gestão do PRÊMIO ANTT - DESTAQUES 2024
#            """
#        )
#        mail.send(msg)

@cadastro_bp.route('/listar_usuarios', methods=['GET'])
def listar_usuarios():
    try:
        usuarios = Usuario.query.all()  # Obtém todos os usuários cadastrados no banco
        usuarios_data = [{"id": usuario.cd_seq_rl_usuarios, "nome": usuario.no_usuario, "email": usuario.ds_email} for usuario in usuarios]
        return jsonify(success=True, usuarios=usuarios_data)
    except Exception as e:
        print(f"Erro ao listar usuários: {str(e)}")
        return jsonify(success=False, message="Erro ao carregar a lista de usuários.")


@cadastro_bp.route('/get_concessionarias', methods=['GET'])
def get_concessionarias():
    premio_id = request.args.get('premio_id')
    if premio_id:
        # Ordenando as concessionárias alfabeticamente
        concessionarias = Concessionaria.query.filter_by(cd_seq_tb_premio=premio_id).order_by(Concessionaria.no_nome_fantasia).all()
        concessionarias_data = [
            {"cd_seq_tb_concessionaria": concessionaria.cd_seq_tb_concessionaria, "no_nome_fantasia": concessionaria.no_nome_fantasia}
            for concessionaria in concessionarias
        ]
        return jsonify(concessionarias_data)
    return jsonify([])  # Retorna uma lista vazia se nenhum prêmio for selecionado

"""""
# Exemplo de função que renderiza o template
@cadastro_bp.route('/listar_projetos', methods=['GET'])
@login_required
def listar_projetos():
    usuario_id = session.get('usuario_id')  # Obtém o ID do usuário logado

    # Busca os projetos cadastrados por esse usuário
    projetos = db.session.query(MedidaDestaque).filter_by(cd_seq_rl_usuarios=usuario_id).all()

    # Verifica se as datas estão corretas no lado do servidor
    for projeto in projetos:
        if not isinstance(projeto.dt_inicio, datetime.date):  # Verifica se é uma instância de datetime.date
            projeto.dt_inicio = None
        if not isinstance(projeto.dt_implementacao, datetime.date):  # Verifica se é uma instância de datetime.date
            projeto.dt_implementacao = None

    return render_template('listar_projetos.html', projetos=projetos, datetime=datetime)

@cadastro_bp.route('/editar_projeto/<int:projeto_id>', methods=['GET', 'POST'])
@login_required
def editar_projeto(projeto_id):
    projeto = MedidaDestaque.query.get(projeto_id)

    if not projeto or projeto.avaliado:
        flash('Projeto não encontrado ou já avaliado.', 'error')
        return redirect(url_for('cadastro.listar_projetos'))

    if request.method == 'POST':
        try:
            projeto.ds_titulo_medida = request.form.get('titulo_medida')
            projeto.ds_descricao_medida = request.form.get('descricao_medida')
            # Atualize outros campos conforme necessário

            db.session.commit()
            flash('Projeto atualizado com sucesso!', 'success')
            return redirect(url_for('cadastro.listar_projetos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ocorreu um erro ao atualizar o projeto: {str(e)}', 'error')

    return render_template('editar_projeto.html', projeto=projeto)
"""
@cadastro_bp.route('/modificar_projeto/<int:projeto_id>', methods=['GET', 'POST'])
@login_required
def modificar_projeto(projeto_id):
    projeto = MedidaDestaque.query.get(projeto_id)

    if not projeto or projeto.avaliado:
        flash('Projeto não encontrado ou já avaliado.', 'error')
        return redirect(url_for('cadastro.listar_projetos'))

    if request.method == 'POST':
        try:
            projeto.ds_titulo_medida = request.form.get('titulo_medida')
            projeto.ds_descricao_medida = request.form.get('descricao_medida')
            # Atualize outros campos conforme necessário

            db.session.commit()
            flash('Projeto atualizado com sucesso!', 'success')
            return redirect(url_for('cadastro.listar_projetos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ocorreu um erro ao atualizar o projeto: {str(e)}', 'error')

    return render_template('editar_projeto.html', projeto=projeto)

@cadastro_bp.route('/submit_project', methods=['POST'])
def submit_project():
    try:
        # Processa os dados do projeto aqui
        # Depois do processamento bem-sucedido, redireciona para o dashboard
        return redirect(url_for('dashboard.home'))  # Redireciona para o dashboard
    except Exception as e:
        return jsonify(success=False, message=f"Ocorreu um erro: {str(e)}"), 500


@cadastro_bp.route('/check_titulo', methods=['GET'])
def check_titulo():
    titulo = request.args.get('titulo')
    if titulo:
        projeto_existente = MedidaDestaque.query.filter_by(ds_titulo_medida=titulo).first()
        if projeto_existente:
            return jsonify({'exists': True, 'titulo': projeto_existente.ds_titulo_medida})
    return jsonify({'exists': False})

@cadastro_bp.route('/arquivos/<path:filename>')
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@cadastro_bp.route('/get_cnpj/<int:concessionaria_id>', methods=['GET'])
def get_cnpj(concessionaria_id):
    concessionaria = Concessionaria.query.get(concessionaria_id)
    if concessionaria:
        return jsonify({'nu_cnpj': concessionaria.nu_cnpj})
    return jsonify({'nu_cnpj': ''}), 404

@cadastro_bp.route('/listagem_medidas', methods=['POST'])
def listagem_medidas():
    try:
        # Lógica para processar os dados
        return jsonify(success=True, message="Dados processados com sucesso")
    except Exception as e:
        return jsonify(success=False, message=f"Ocorreu um erro: {str(e)}")
    

# Certifique-se de definir o Blueprint corretamente
julgamento_bp = Blueprint('julgamento', __name__)

# Defina sua rota aqui
@julgamento_bp.route('/listagem_medidas', methods=['POST'])
def listagem_medidas():
    try:
        # Lógica de processamento de dados
        return jsonify(success=True, message="Processamento bem-sucedido.")
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500
