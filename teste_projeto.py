def testar_processamento_projeto():
    # Simulando os dados do formulário
    titulo_medida = "Projeto ANTT"
    no_responsavel = "João Silva"
    nu_cpf = "123.456.789-00"
    ds_email = "joao.silva@example.com"
    
    # Simulando o restante das variáveis do formulário (se necessário)
    nu_telefone = "(11) 98765-4321"
    ds_equipe_principal = "Equipe A"
    ds_descricao_medida = "Descrição detalhada do projeto"
    dt_inicio = "2024-01-01"
    dt_implementacao = "2024-12-01"

    # Imprimindo os valores para verificação
    print(f"Processando projeto: {titulo_medida}")
    print(f"Responsável: {no_responsavel}, CPF: {nu_cpf}, Email: {ds_email}")
    print(f"Telefone: {nu_telefone}")
    print(f"Equipe: {ds_equipe_principal}")
    print(f"Descrição: {ds_descricao_medida}")
    print(f"Data de início: {dt_inicio}")
    print(f"Data de implementação: {dt_implementacao}")

# Executando o teste isolado
testar_processamento_projeto()
