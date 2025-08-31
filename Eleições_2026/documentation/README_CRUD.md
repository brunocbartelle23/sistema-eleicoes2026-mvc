# Simulador de Votação com Flask

Este projeto é um simulador de votação simples, desenvolvido em Python usando o framework Flask. Ele simula o processo de votação em uma urna eletrônica, permitindo que os usuários se registrem, façam login e votem para diferentes cargos. Os resultados da votação são armazenados em um banco de dados local.

## Estrutura do Projeto

O projeto está organizado da seguinte forma:

-   `app.py`: O arquivo principal que inicializa a aplicação Flask e configura o gerenciamento de tokens JWT.
-   `base_dados.db`: O banco de dados local, criado com SQLite, onde os dados de usuários, votos e códigos de 2FA são armazenados.
-   `controllers/`:
    -   `usuarios.py`: Contém a lógica de roteamento para as funcionalidades de registro, login, votação, e visualização de resultados. Inclui a nova rota `/verificar_otp` para a autenticação em dois fatores.
-   `models/`:
    -   `create_bd.py`: O script para criar o banco de dados SQLite e as tabelas `Usuarios`, `Votos` e `TwoFactorCodes`.
-   `views/`:
    -   `static/`: Contém arquivos estáticos como imagens (`candidatos/` e `sons/`) e o arquivo de estilo (`style2.css`).
    -   `templates/`: Contém os arquivos HTML (`layout.html`, `home.html`, `entrar.html`, `registrar.html`, `resultados.html`) que definem a interface do usuário.

## Funcionalidades

-   **Registro de Usuário:** Novos usuários podem se registrar fornecendo nome de usuário, CPF, telefone, data de nascimento e senha.
-   **Login de Usuário com 2FA:** A autenticação agora exige dois passos. Após a verificação da senha, um código de segurança é enviado para o telefone do usuário, que deve ser inserido para completar o login.
-   **Simulador de Votação:** Uma interface de urna eletrônica permite que o usuário vote para múltiplos cargos (Deputado Estadual, Deputado Federal, Senador e Presidente).
-   **Resultados da Votação:** Os votos são armazenados no banco de dados e podem ser visualizados na página de resultados.

## Instruções de Instalação e Execução

### Pré-requisitos
Certifique-se de ter o Python e o `pip` instalados em seu sistema.

### 1. Clonar o Repositório

### 2. Instalar as Dependências

Abra o terminal na pasta do projeto e execute o seguinte comando para instalar as bibliotecas necessárias:

```bash
pip install Flask Flask-JWT-Extended Werkzeug