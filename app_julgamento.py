import os
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, make_response
from models import db, MedidaDestaque, Julgamento
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import traceback
import locale
locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')


# Criação do Blueprint
julgamento_bp = Blueprint('julgamento', __name__)

@julgamento_bp.route('/listagem_medidas', methods=['GET', 'POST'])
def listagem_medidas():
    try:
        if request.method == 'POST':
            medida_id = request.form.get('medida_id')
            if not medida_id:
                return jsonify(success=False, message="Selecione uma medida para julgar.")

            # Retorna um JSON com a URL de redirecionamento
            return jsonify(success=True, redirect_url=url_for('julgamento.detalhes_julgamento', medida_id=medida_id))

        # Listando todas as medidas de destaque para julgamento
        medidas = MedidaDestaque.query.all()
        return render_template('listagem_medidas.html', medidas=medidas)
    except Exception as e:
        print(f"Erro ao processar listagem_medidas: {e}")
        return jsonify(success=False, message="Ocorreu um erro ao tentar processar o julgamento.")


@julgamento_bp.route('/detalhes/<int:medida_id>', methods=['GET', 'POST'])
def detalhes_julgamento(medida_id):
    medida = MedidaDestaque.query.get_or_404(medida_id)

    if request.method == 'POST':
        try:
            # Verificar se já existe um julgamento para esta medida
            julgamento_existente = Julgamento.query.filter_by(cd_seq_rl_medida_destaque=medida_id).first()
            if julgamento_existente:
                return jsonify(success=False, message="Esta medida já foi julgada.")

            # Recebendo os dados do formulário de julgamento
            resultado_obtido = float(request.form.get('resultado_obtido', 0))
            grau_replicabilidade = float(request.form.get('grau_replicabilidade', 0))
            eficiencia_recursos = float(request.form.get('eficiencia_recursos', 0))
            grau_inovacao = float(request.form.get('grau_inovacao', 0))
            nota_final = (resultado_obtido + grau_replicabilidade + eficiencia_recursos + grau_inovacao) / 4
            comentarios = request.form.get('comentarios', '')

            # Validação dos valores numéricos
            if not (0 <= resultado_obtido <= 10 and 0 <= grau_replicabilidade <= 10 and 
                    0 <= eficiencia_recursos <= 10 and 0 <= grau_inovacao <= 10):
                return jsonify(success=False, message='Todos os campos de notas devem estar entre 0 e 10.')

            # Criando o julgamento
            novo_julgamento = Julgamento(
                cd_seq_rl_medida_destaque=medida.cd_seq_rl_medida_destaque,
                nu_resultado_obtido=resultado_obtido,
                nu_grau_replicabilidade=grau_replicabilidade,
                nu_eficiencia_recursos=eficiencia_recursos,
                nu_grau_inovacao=grau_inovacao,
                nu_nota_final=nota_final,
                ds_comentarios=comentarios
            )

            db.session.add(novo_julgamento)
            db.session.commit()

            # Retorna sucesso como JSON com a URL de redirecionamento
            return jsonify(success=True, message="Julgamento registrado com sucesso!", redirect_url=url_for('julgamento.listagem_medidas'))

        except ValueError:
            db.session.rollback()
            return jsonify(success=False, message="Erro: Por favor, insira valores numéricos válidos.")
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify(success=False, message=f"Erro ao registrar julgamento: {str(e)}")

    return render_template('julgamento.html', medida=medida)

def formatar_cpf(cpf):
    cpf = ''.join(filter(str.isdigit, cpf))
    if len(cpf) == 11:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf

def formatar_cnpj(cnpj):
    cnpj = ''.join(filter(str.isdigit, cnpj))
    if len(cnpj) == 14:
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    return cnpj

@julgamento_bp.route('/julgamento/gerar_pdf/<int:medida_id>', methods=['GET'])
def gerar_pdf(medida_id):
    medida = MedidaDestaque.query.get_or_404(medida_id)
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    elements = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(name='TitleStyle', parent=styles['Title'], fontSize=16, spaceAfter=12)
    header_style = ParagraphStyle(name='HeaderStyle', parent=styles['Heading2'], fontSize=14, spaceAfter=10)
    normal_style = ParagraphStyle(name='NormalStyle', parent=styles['BodyText'], fontSize=12)

    elements.append(Paragraph("Cadastro de Projetos - ANTT", title_style))
    elements.append(Spacer(1, 12))

    premio = medida.premio
    categoria = medida.categoria
    concessionaria = medida.concessionaria

    elements.append(Paragraph("Classe: " + (premio.no_premio if premio else 'N/A'), header_style))
    elements.append(Paragraph("Categoria: " + (categoria.ds_categoria if categoria else 'N/A'), normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Título do Projeto: ", header_style))
    elements.append(Paragraph(medida.ds_titulo_medida or 'N/A', normal_style))
    elements.append(Paragraph("Breve Descrição: ", header_style))
    elements.append(Paragraph(medida.ds_descricao_medida or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Data de Início da Execução: " + (medida.dt_inicio.strftime('%B de %Y') if medida.dt_inicio else 'N/A'), normal_style))
    elements.append(Paragraph("Data de Implementação: " + (medida.dt_implementacao.strftime('%B de %Y') if medida.dt_implementacao else 'N/A'), normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Justificativa do Projeto: ", header_style))
    elements.append(Paragraph(medida.ds_justificativa or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Relevância do Projeto: ", header_style))
    elements.append(Paragraph(medida.ds_relevancia or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Inovação do Projeto: ", header_style))
    elements.append(Paragraph(medida.ds_inovacao or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Utilização Eficiente dos Recursos: ", header_style))
    elements.append(Paragraph(medida.ds_eficiencia or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Grau de Replicabilidade: ", header_style))
    elements.append(Paragraph(medida.ds_replicabilidade or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Barreiras Encontradas: ", header_style))
    elements.append(Paragraph(medida.ds_barreiras_encontradas or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Barreiras Vencidas: ", header_style))
    elements.append(Paragraph(medida.ds_barreiras_vencidas or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Fatores de Sucesso: ", header_style))
    elements.append(Paragraph(medida.ds_fatores_sucesso or 'N/A', normal_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("URL do Vídeo: " + (medida.ds_video_url or 'N/A'), normal_style))
    elements.append(Spacer(1, 12))

    if medida.arquivos:
        elements.append(Paragraph("Arquivos Enviados:", header_style))
        for arquivo in medida.arquivos:
            elements.append(Paragraph(f"{arquivo.ds_arquivo} ({arquivo.ds_tipo_arquivo})", normal_style))
        elements.append(Spacer(1, 12))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=projeto_{medida.cd_seq_rl_medida_destaque}.pdf'
    return response
