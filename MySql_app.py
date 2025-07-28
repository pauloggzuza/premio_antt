from flask import Flask, render_template, request, redirect, url_for
from config import get_db_connection

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta'

@app.route('/', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        # Coleta os dados do formulário
        premio_id = request.form.get('premio')
        categoria_id = request.form.get('categoria')
        concessionaria_id = request.form.get('concessionaria')
        responsavel_nome = request.form.get('responsavel_nome')
        responsavel_cpf = request.form.get('responsavel_cpf')
        email_responsavel = request.form.get('email_responsavel')
        telefone_responsavel = request.form.get('telefone_responsavel')
        equipe_principal = request.form.get('equipe_principal')
        titulo_medida = request.form.get('titulo_medida')
        descricao_medida = request.form.get('descricao_medida')
        data_inicio = request.form.get('data_inicio')
        data_implementacao = request.form.get('data_implementacao')
        justificativa_medida = request.form.get('justificativa_medida')
        relevancia_medida = request.form.get('relevancia_medida')
        inovacao_medida = request.form.get('inovacao_medida')
        eficiencia_recursos = request.form.get('eficiencia_recursos')
        grau_replicabilidade = request.form.get('grau_replicabilidade')
        barreiras_encontradas = request.form.get('barreiras_encontradas')
        barreiras_vencidas = request.form.get('barreiras_vencidas')
        fatores_sucesso = request.form.get('fatores_sucesso')
        video_url = request.form.get('video_url')

        # Conecta ao banco de dados
        conn = get_db_connection()
        cursor = conn.cursor()

        # Insere os dados na tabela
        query = """
            INSERT INTO tb_submissao_premios (
                premio_id, categoria_id, concessionaria_id, responsavel_nome, responsavel_cpf,
                email_responsavel, telefone_responsavel, equipe_principal, titulo_medida, descricao_medida,
                data_inicio, data_implementacao, justificativa_medida, relevancia_medida, inovacao_medida,
                eficiencia_recursos, grau_replicabilidade, barreiras_encontradas, barreiras_vencidas, 
                fatores_sucesso, video_url
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            premio_id, categoria_id, concessionaria_id, responsavel_nome, responsavel_cpf,
            email_responsavel, telefone_responsavel, equipe_principal, titulo_medida, descricao_medida,
            data_inicio, data_implementacao, justificativa_medida, relevancia_medida, inovacao_medida,
            eficiencia_recursos, grau_replicabilidade, barreiras_encontradas, barreiras_vencidas, 
            fatores_sucesso, video_url
        ))
        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('form'))

    # Renderiza o formulário
    conn = get_db_connection()
    cursor = conn.cursor()

    # Obtém as opções de prêmios, categorias e concessionárias do banco de dados
    cursor.execute("SELECT id, premio_nome FROM tb_premios")
    premios = cursor.fetchall()

    cursor.execute("SELECT id, categoria_nome FROM tb_categorias")
    categorias = cursor.fetchall()

    cursor.execute("SELECT id, nome_concessionaria FROM tb_concessionarias")
    concessionarias = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('CadProjeto.html', premios=premios, categorias=categorias, concessionarias=concessionarias)

if __name__ == '__main__':
    app.run(debug=True)
