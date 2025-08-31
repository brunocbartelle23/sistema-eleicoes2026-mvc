import os
from flask import Flask
from flask_jwt_extended import JWTManager
from controllers.usuarios import usuarios_bp

template_dir = os.path.abspath('./views/templates/')
static_dir = os.path.abspath('./views/static/')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.config["JWT_SECRET_KEY"] = 'chave secreta dos guri'
jwt = JWTManager(app)

app.register_blueprint(usuarios_bp)

if __name__ == '__main__':
    app.run(debug=True)
