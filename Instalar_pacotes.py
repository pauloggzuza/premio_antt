import pkg_resources

# Gerar o arquivo versoes_e_pacotes_instalados.txt
with open('versoes_e_pacotes_instalados.txt', 'w') as file:
    installed_packages = pkg_resources.working_set
    installed_packages_list = sorted(["%s==%s" % (i.key, i.version) for i in installed_packages])
    
    for package in installed_packages_list:
        file.write(f"{package}\n")

print("Arquivo versoes_e_pacotes_instalados.txt gerado com sucesso.")
