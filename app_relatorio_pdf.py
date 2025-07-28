from flask import Blueprint, make_response
from models import MedidaDestaque
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from io import BytesIO
import locale
locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')



# Blueprint para o relatório PDF
relatorio_pdf_bp = Blueprint('relatorio_pdf', __name__)

def formatar_cpf(cpf):
    # Remove qualquer caractere que não seja número
    cpf = ''.join(filter(str.isdigit, cpf))
    if len(cpf) == 11:
        # Formata o CPF no formato XXX.XXX.XXX-XX
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf  # Retorna o CPF sem formatação se não tiver 11 dígitos

def formatar_cnpj(cnpj):
    # Remove qualquer caractere que não seja número
    cnpj = ''.join(filter(str.isdigit, cnpj))
    if len(cnpj) == 14:
        # Formata o CNPJ no formato XX.XXX.XXX/XXXX-XX
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    return cnpj  # Retorna o CNPJ sem formatação se não tiver 14 dígitos


@relatorio_pdf_bp.route('/relatorio/pdf/relatorio', methods=['GET'])
def relatorio_julgamento():
    # Buscando todos os registros da tabela MedidaDestaque
    medidas = MedidaDestaque.query.all()

    # Criação do PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    elements = []

    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(name='TitleStyle', parent=styles['Title'], fontSize=16, spaceAfter=12)
    header_style = ParagraphStyle(name='HeaderStyle', parent=styles['Heading2'], fontSize=14, spaceAfter=10)
    normal_style = ParagraphStyle(name='NormalStyle', parent=styles['BodyText'], fontSize=12)

    # Título do relatório
    elements.append(Paragraph("Cadastro de Projetos - ANTT", title_style))
    elements.append(Spacer(1, 12))

    for medida in medidas:
        # Acessando os relacionamentos via SQLAlchemy
        premio = medida.premio
        categoria = medida.categoria
        concessionaria = medida.concessionaria

        # Adicionando seções com as informações da medida
        elements.append(Paragraph("Classe: " + (premio.no_premio if premio else 'N/A'), header_style))
        elements.append(Paragraph("Categoria: " + (categoria.ds_categoria if categoria else 'N/A'), normal_style))
        elements.append(Paragraph("Concessionária: " + (concessionaria.no_razao_social if concessionaria else 'N/A'), normal_style))
        elements.append(Paragraph("CNPJ da Concessionária: " + (formatar_cnpj(concessionaria.nu_cnpj) if concessionaria.nu_cnpj else 'N/A'), normal_style))
        #elements.append(Paragraph("CNPJ da Concessionária: " + (concessionaria.nu_cnpj or 'N/A'), normal_style))
        elements.append(Spacer(1, 12))

        elements.append(Paragraph("Responsável: " + (medida.no_responsavel or 'N/A'), normal_style))
        elements.append(Paragraph("CPF do Responsável: " + (formatar_cpf(medida.nu_cpf) if medida.nu_cpf else 'N/A'), normal_style))
        #elements.append(Paragraph("CPF do Responsável: " + (medida.nu_cpf or 'N/A'), normal_style))
        elements.append(Paragraph("E-mail: " + (medida.ds_email or 'N/A'), normal_style))
        elements.append(Paragraph("Telefone: " + (medida.nu_telefone or 'N/A'), normal_style))
        elements.append(Spacer(1, 12))

        elements.append(Paragraph("Membros da Equipe Principal do Projeto: ", header_style))
        elements.append(Paragraph(medida.ds_equipe_principal or 'N/A', normal_style))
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

        # Adicionando quebra de página entre projetos
        elements.append(PageBreak())

    # Construindo o PDF
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=relatorio_julgamento.pdf'
    return response
