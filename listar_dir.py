from flask import Flask, render_template, request
import os

app = Flask(__name__)

# Caminho do diretório que você quer listar
DIRECTORY = '/home/paulo.zuza/Premio_ANTT'

@app.route('/')
def index():
    # Lista o conteúdo do diretório
    try:
        contents = os.listdir(DIRECTORY)
    except FileNotFoundError:
        contents = []

    # Cria uma lista de tuplas com nome e tipo (arquivo ou diretório)
    content_details = []
    for item in contents:
        item_path = os.path.join(DIRECTORY, item)
        if os.path.isdir(item_path):
            content_details.append((item, 'Diretório'))
        else:
            content_details.append((item, 'Arquivo'))

    return render_template('listar_dir.html', contents=content_details, directory=DIRECTORY)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
