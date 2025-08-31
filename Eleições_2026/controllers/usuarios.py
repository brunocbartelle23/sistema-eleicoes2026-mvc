import os
import sqlite3 as sqlite
import random
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash

template_dir = os.path.abspath('../views/templates/')
static_dir = os.path.abspath('./views/static/')
usuarios_bp = Blueprint('usuarios', __name__, template_folder=template_dir, static_folder=static_dir)


@usuarios_bp.route("/home")
def home():
    return render_template("home.html")

@usuarios_bp.route("/resultados")
def resultados():
    return render_template("resultados.html")

@usuarios_bp.route("/user_data")
@jwt_required()
def user_data():
    user_id = get_jwt_identity()
    con = sqlite.connect('base_dados.db')
    cur = con.cursor()
    cur.execute("SELECT id, username FROM Usuarios WHERE id=?", (user_id,))
    user = cur.fetchone()
    con.close()
    if user:
        return jsonify({"id": user[0], "username": user[1]})
    return jsonify({"msg": "Usuário não encontrado"}), 404


@usuarios_bp.route("/resultados_data")
@jwt_required()
def resultados_data():
    con = sqlite.connect('base_dados.db')
    cur = con.cursor()
    cur.execute("SELECT cargo, candidato_votado, COUNT(*) FROM Votos GROUP BY cargo, candidato_votado")
    votos = cur.fetchall()
    con.close()

    dados_resultados = {}
    for cargo, candidato, contagem in votos:
        if cargo not in dados_resultados:
            dados_resultados[cargo] = {}
        dados_resultados[cargo][candidato] = contagem

    return jsonify(dados_resultados)


@usuarios_bp.route("/votar", methods=["POST"])
@jwt_required()
def votar():
    user_id = get_jwt_identity()
    candidato = request.json.get('candidato')
    cargo = request.json.get('cargo')

    if not candidato or not cargo:
        return jsonify({"msg": "Dados do voto incompletos."}), 400

    con = sqlite.connect('base_dados.db')
    cur = con.cursor()

    cur.execute("SELECT * FROM Votos WHERE user_id = ? AND cargo = ?", (user_id, cargo))
    if cur.fetchone():
        con.close()
        return jsonify({"msg": f"Você já votou para o cargo de {cargo}."}), 409

    cur.execute("INSERT INTO Votos (user_id, candidato_votado, cargo) VALUES (?, ?, ?)", (user_id, candidato, cargo))
    con.commit()
    con.close()

    return jsonify({"msg": "Voto registrado com sucesso!"}), 201


@usuarios_bp.route('/', methods=['GET', 'POST'])
def registrar():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cellphone_number = request.form['cellphone_number']
        data_nascimento = request.form['data_nascimento']
        cpf = request.form['cpf']
        hashed_password = generate_password_hash(password)

        try:
            nascimento = datetime.strptime(data_nascimento, "%Y-%m-%d")
            hoje = datetime.today()
            idade = hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))
            if idade < 16:
                return jsonify({"error": "Idade mínima para registro é 16 anos."}), 400
        except ValueError:
            return jsonify({"error": "Data de nascimento inválida."}), 400

        cpf_numeros = ''.join(filter(str.isdigit, cpf))
        if len(cpf_numeros) != 11:
            return jsonify({"error": "CPF inválido. Deve ter 11 dígitos."}), 400
        celular_numeros = ''.join(filter(str.isdigit, cellphone_number))
        if len(celular_numeros) != 11:
            return jsonify({"error": "Número de celular inválido. Deve conter DDD + 9 dígitos."}), 400
        if len(password) < 8:
            return jsonify({"error": "A senha deve ter no mínimo 8 caracteres."}), 400


        con = sqlite.connect('base_dados.db')
        cur = con.cursor()
        cur.execute("SELECT * FROM Usuarios WHERE cpf=?", (cpf,))
        if cur.fetchone():
            con.close()
            return jsonify({"error": "Usuário já existe!"}), 400

        cur.execute(
            "INSERT INTO Usuarios (username, password, cellphone_number, data_nascimento, cpf) VALUES (?, ?, ?, ?, ?)",
            (username, hashed_password, cellphone_number, data_nascimento, cpf)
        )
        con.commit()
        con.close()

        return jsonify({"msg": "Registrado com sucesso!"}), 201

    return render_template('registrar.html')


def envio_sms(cellphone_number, code):
    print(f"\nCÓDIGO DE VERIFICAÇÃO para {cellphone_number}: {code}")


@usuarios_bp.route('/entrar', methods=['GET', 'POST'])
def entrar():
    if request.method == 'POST':
        cpf = request.form['cpf']
        password = request.form['password']

        con = sqlite.connect('base_dados.db')
        cur = con.cursor()
        cur.execute("SELECT * FROM Usuarios WHERE cpf=?", (cpf,))
        user = cur.fetchone()

        if user and check_password_hash(user[2], password):
            user_id = user[0]
            cellphone = user[3]

            otp_code = str(random.randint(100000, 999999))
            expires_at = (datetime.now() + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')


            cur.execute("DELETE FROM TwoFactorCodes WHERE user_id = ?", (user_id,))
            cur.execute("INSERT INTO TwoFactorCodes (user_id, code, expires_at) VALUES (?, ?, ?)",
                        (user_id, otp_code, expires_at))
            con.commit()

            envio_sms(cellphone, otp_code)

            con.close()
            return jsonify({"msg": "success", "user_id": user_id, "telefone": cellphone})

        con.close()
        return jsonify({"msg": "error", "error": "Usuário ou senha inválidos."}), 401

    return render_template('entrar.html')


@usuarios_bp.route('/verificar_otp', methods=['POST'])
def verificar_otp():
    user_id = request.json.get('user_id')
    otp_code = request.json.get('otp_code')

    con = sqlite.connect('base_dados.db')
    cur = con.cursor()

    cur.execute("SELECT * FROM TwoFactorCodes WHERE user_id = ? AND code = ?", (user_id, otp_code))
    otp_data = cur.fetchone()

    if otp_data:
        expires_at = datetime.strptime(otp_data[3], '%Y-%m-%d %H:%M:%S')
        if datetime.now() < expires_at:
            cur.execute("DELETE FROM TwoFactorCodes WHERE user_id = ?", (user_id,))
            con.commit()
            con.close()
            access_token = create_access_token(identity=str(user_id))
            return jsonify(access_token=access_token), 200
        else:
            cur.execute("DELETE FROM TwoFactorCodes WHERE user_id = ?", (user_id,))
            con.commit()
            con.close()
            return jsonify({"msg": "error", "error": "Código expirado."}), 400
    else:
        con.close()
        return jsonify({"msg": "error", "error": "Código de verificação incorreto."}), 400