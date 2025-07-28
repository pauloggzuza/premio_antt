from flask import Blueprint, render_template, make_response
from models import MedidaDestaque, Premio, Categoria, Concessionaria, Julgamento
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from io import BytesIO
import matplotlib.pyplot as plt
import textwrap

relatorio_bp = Blueprint('relatorio', __name__)

@relatorio_bp.route('/relatorio', methods=['GET'])
def relatorio_julgamento():
    # Buscando todos os registros da tabela MedidaDestaque
    medidas = MedidaDestaque.query.all()

    # Criação do PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
    elements = []

    # Estilos
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    normal_style = ParagraphStyle(name='Normal', fontSize=8, leading=10)

    # Título do relatório
    elements.append(Paragraph("Relatório de Julgamentos - ANTT", title_style))
    elements.append(Spacer(1, 12))

    # Cabeçalho da Tabela
    data = [["Prêmio", "Categoria", "Concessionária", "CNPJ", "Responsável", "CPF", "E-mail", "Telefone", 
             "Título", "Descrição", "Data Início", "Data Implementação", "Justificativa", "Relevância", 
             "Inovação", "Eficiência", "Replicabilidade", "Barreiras Encontradas", "Barreiras Vencidas", 
             "Fatores de Sucesso", "URL do Vídeo"]]

    # Dados da Tabela
    for medida in medidas:
        premio = Premio.query.get(medida.premio_id)
        categoria = Categoria.query.get(medida.categoria_id)
        concessionaria = Concessionaria.query.get(medida.concessionaria_id)

        data.append([
            premio.nome if premio else '',
            categoria.nome if categoria else '',
            concessionaria.nome if concessionaria else '',
            medida.cnpj,
            medida.responsavel_nome,
            medida.responsavel_cpf,
            medida.email_responsavel,
            medida.telefone_responsavel,
            Paragraph(medida.titulo_medida, normal_style),
            Paragraph(medida.descricao_medida, normal_style),
            medida.data_inicio.strftime('%d/%m/%Y') if medida.data_inicio else '',
            medida.data_implementacao.strftime('%d/%m/%Y') if medida.data_implementacao else '',
            Paragraph(medida.justificativa_medida, normal_style),
            Paragraph(medida.relevancia_medida, normal_style),
            Paragraph(medida.inovacao_medida, normal_style),
            Paragraph(medida.eficiencia_recursos, normal_style),
            Paragraph(medida.grau_replicabilidade, normal_style),
            Paragraph(medida.barreiras_encontradas, normal_style),
            Paragraph(medida.barreiras_vencidas, normal_style),
            Paragraph(medida.fatores_sucesso, normal_style),
            medida.video_url
        ])

    # Definindo a tabela e seu estilo
    table = Table(data, repeatRows=1, colWidths=[70, 70, 70, 50, 60, 50, 70, 60, 100, 100, 50, 50, 100, 100, 100, 100, 100, 100, 100, 100, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP')
    ]))
    elements.append(table)

    # Construindo o PDF
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=relatorio_julgamento.pdf'
    return response

@relatorio_bp.route('/relatorio/grafico', methods=['GET'])
def relatorio_grafico():
    # Buscando todos os registros da tabela MedidaDestaque
    medidas = MedidaDestaque.query.all()

    # Preparando os dados para o gráfico
    medidas_com_nota = []

    for medida in medidas:
        if medida.julgamentos:
            nota_final = sum(julgamento.nota_final for julgamento in medida.julgamentos) / len(medida.julgamentos)
            medidas_com_nota.append((medida.titulo_medida, nota_final))

    # Ordenando as medidas por nota final (maior para menor)
    medidas_com_nota.sort(key=lambda x: x[1], reverse=True)

    # Selecionando as cinco primeiras medidas
    top_5_medidas = medidas_com_nota[:5]
    titulos_top_5 = [textwrap.fill(item[0], 20) for item in top_5_medidas]  # Quebrando linhas a cada 20 caracteres
    notas_top_5 = [item[1] for item in top_5_medidas]

    # Criando o gráfico de barras
    plt.figure(figsize=(10, 6))
    plt.barh(titulos_top_5, notas_top_5, color='skyblue')
    plt.xlabel('Nota Final')
    plt.ylabel('Título da Medida')
    plt.title('Top 5 Medidas de Destaque por Nota Final')
    plt.gca().invert_yaxis()  # Invertendo para que o primeiro lugar fique no topo
    plt.tight_layout()

    # Salvando o gráfico em um buffer
    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    plt.close()

    return render_template('relatorio_grafico.html', img_data=buffer.getvalue())
