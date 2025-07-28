import pkg_resources

# Gerar o arquivo com a lista de pacotes instalados
with open('versoes_e_pacotes_instalados.txt', 'w') as file:
    # Listar os pacotes instalados
    installed_packages = pkg_resources.working_set
    installed_packages_list = sorted(["%s==%s" % (i.key, i.version) for i in installed_packages])
    
    # Escrever os pacotes no arquivo
    for package in installed_packages_list:
        file.write(f"{package}\n")

print("Arquivo 'versoes_e_pacotes_instalados.txt' gerado com sucesso.")
