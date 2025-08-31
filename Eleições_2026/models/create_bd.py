import sqlite3 as sqlite

con = sqlite.connect('../base_dados.db')
cur = con.cursor()

cur.execute('''CREATE TABLE IF NOT EXISTS Usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    cellphone_number VARCHAR(14) NOT NULL,
    data_nascimento DATE NOT NULL,
    cpf VARCHAR(11) NOT NULL
)''')

cur.execute("""CREATE TABLE IF NOT EXISTS Votos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        candidato_votado TEXT NOT NULL,
        cargo TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES Usuarios (id)
)""")

cur.execute("""CREATE TABLE IF NOT EXISTS TwoFactorCodes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        code TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES Usuarios (id)
)""")

con.commit()
con.close()