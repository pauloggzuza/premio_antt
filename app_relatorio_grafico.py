import os
from flask import Blueprint, make_response
from models import MedidaDestaque, Premio, Categoria
from io import BytesIO
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import textwrap

# Configurando o backend do matplotlib para 'Agg'
import matplotlib
matplotlib.use('Agg')

# Blueprint para o relatório gráfico
relatorio_grafico_bp = Blueprint('relatorio_grafico', __name__)

# Função para adicionar numeração de página
def add_page_number(canvas, doc):
    page_num = canvas.getPageNumber()
    text = f"Página {page_num}"
    canvas.drawRightString(11 * inch, 0.75 * inch, text)

@relatorio_grafico_bp.route('/relatorio/grafico/relatorio', methods=['GET'])
def relatorio_grafico():
    # Preparação para o PDF com orientação paisagem
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []
    styles = getSampleStyleSheet()
    
    # Título do relatório, mantendo-o junto com o primeiro gráfico
    title_section = [
        Paragraph("Resultados do Concurso PRÊMIO ANTT - DESTAQUES 2024: Projetos Vencedores por Classe e Categoria", styles['Title']),
        Spacer(1, 6)  # Reduzido para 6 para economizar espaço
    ]
    
    # Obter todos os prêmios
    premios = Premio.query.all()

    first_graph = True  # Controle para identificar o primeiro gráfico

    for premio in premios:
        # Obter todas as categorias dentro do prêmio atual
        categorias = Categoria.query.all()

        for categoria in categorias:
            # Buscando todas as medidas de destaque para o prêmio e categoria atuais
            medidas = MedidaDestaque.query.filter_by(cd_seq_tb_premio=premio.cd_seq_tb_premio, cd_seq_tb_categoria=categoria.cd_seq_tb_categoria).all()

            # Preparando os dados para o gráfico
            medidas_com_nota = []
            for medida in medidas:
                if medida.julgamentos:
                    # Calculando a nota final como a média das notas dos julgamentos
                    nota_final = sum(julgamento.nu_nota_final for julgamento in medida.julgamentos) / len(medida.julgamentos)
                    medidas_com_nota.append((medida.ds_titulo_medida, nota_final))

            if medidas_com_nota:
                # Ordenando as medidas por nota final (maior para menor)
                medidas_com_nota.sort(key=lambda x: x[1], reverse=True)

                # Selecionando as cinco primeiras medidas
                top_5_medidas = medidas_com_nota[:5]
                titulos_top_5 = [textwrap.fill(item[0], 20) for item in top_5_medidas]
                notas_top_5 = [item[1] for item in top_5_medidas]

                # Limpando o cache do gráfico antes de gerar um novo
                plt.clf()
                plt.cla()

                # Criando o gráfico de barras
                plt.figure(figsize=(10, 6))  # Reduzindo o tamanho do gráfico
                bars = plt.barh(titulos_top_5, notas_top_5, color='skyblue')
                plt.xlabel('Nota Final')
                plt.ylabel('Título do Projeto')
                plt.title(f'Top 5 Projetos de Destaque\n{premio.no_premio} - {categoria.ds_categoria}')
                plt.gca().invert_yaxis()  # Invertendo para que o primeiro lugar fique no topo
                
                # Adicionando o valor da nota no topo de cada barra
                for bar in bars:
                    plt.text(
                        bar.get_width(),  # X position (end of the bar)
                        bar.get_y() + bar.get_height() / 2,  # Y position (center of the bar)
                        f'{bar.get_width():.2f}',  # Text to display (formatted value)
                        va='center',  # Vertical alignment
                        ha='left',  # Horizontal alignment
                        fontsize=10,  # Font size
                        color='black'  # Text color
                    )
                
                plt.tight_layout()

                # Salvando o gráfico em um buffer de bytes
                img_buffer = BytesIO()
                plt.savefig(img_buffer, format='png')
                plt.close()  # Fechando a figura para liberar memória
                img_buffer.seek(0)

                # Agora, usamos o buffer de bytes diretamente
                img = Image(img_buffer, width=450, height=300)  # Ajuste de tamanho para caber no PDF

                if first_graph:
                    # Agrupar o título do relatório com o primeiro gráfico
                    elements.append(KeepTogether(title_section + [
                        Paragraph(f'Classe: {premio.no_premio}', styles['Heading2']),
                        Paragraph(f'Categoria: {categoria.ds_categoria}', styles['Heading3']),
                        img
                    ]))
                    first_graph = False  # Depois do primeiro gráfico, mudamos o comportamento
                else:
                    # Para os demais gráficos
                    elements.append(KeepTogether([
                        Paragraph(f'Classe: {premio.no_premio}', styles['Heading2']),
                        Paragraph(f'Categoria: {categoria.ds_categoria}', styles['Heading3']),
                        img
                    ]))
                elements.append(PageBreak())  # Quebra de página após cada gráfico

    # Gráfico de barras no final com o resumo de todos os projetos cadastrados
    todas_medidas = MedidaDestaque.query.all()
    resumo_medidas = []
    for medida in todas_medidas:
        if medida.julgamentos:
            nota_final = sum(julgamento.nu_nota_final for julgamento in medida.julgamentos) / len(medida.julgamentos)
            resumo_medidas.append((medida.ds_titulo_medida, nota_final))

    if resumo_medidas:
        resumo_medidas.sort(key=lambda x: x[1], reverse=True)
        titulos_resumo = [textwrap.fill(item[0], 20) for item in resumo_medidas]
        notas_resumo = [item[1] for item in resumo_medidas]

        # Dividindo os gráficos em múltiplas páginas se necessário
        num_bars_per_graph = 5
        for i in range(0, len(titulos_resumo), num_bars_per_graph):
            subset_titulos = titulos_resumo[i:i+num_bars_per_graph]
            subset_notas = notas_resumo[i:i+num_bars_per_graph]

            # Criando o gráfico de barras verticais
            plt.figure(figsize=(10, 6))
            bars = plt.bar(subset_titulos, subset_notas, color='skyblue')
            plt.xlabel('Título do Projeto')
            plt.ylabel('Nota Final')
            plt.title('Resumo de Todos os Projetos Cadastrados')
            plt.xticks(rotation=45, ha="right")
            
            # Adicionando o valor da nota no topo de cada barra
            for bar in bars:
                plt.text(
                    bar.get_x() + bar.get_width() / 2,  # X position (center of the bar)
                    bar.get_height(),  # Y position (height of the bar)
                    f'{bar.get_height():.2f}',  # Text to display (formatted value)
                    va='bottom',  # Vertical alignment
                    ha='center',  # Horizontal alignment
                    fontsize=10,  # Font size
                    color='black'  # Text color
                )

            plt.tight_layout()

            # Salvando o gráfico em um buffer de bytes
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png')
            plt.close()
            img_buffer.seek(0)

            # Adicionando o gráfico de barras ao PDF
            img = Image(img_buffer, width=450, height=300)  # Reduzindo tamanho do gráfico final
            elements.append(KeepTogether([
                Paragraph("Resumo de Todos os Projetos Cadastrados", styles['Heading2']),
                img
            ]))
            elements.append(PageBreak())  # Quebra de página após cada gráfico

    # Construindo o PDF com numeração de páginas
    doc.build(elements, onLaterPages=add_page_number, onFirstPage=add_page_number)
    pdf = buffer.getvalue()
    buffer.close()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=relatorio_julgamento.pdf'
    return response
