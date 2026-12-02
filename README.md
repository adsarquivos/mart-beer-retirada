<<<<<<< HEAD
# Mart Beer · Peça e Retire

Site de reservas e pedidos para retirada na loja da Distribuidora Mart Beer (São José da Lapa/MG).
Projeto Integrado Interdisciplinar · Análise e Desenvolvimento de Sistemas.

Tecnologias: Python 3 + Flask + MySQL 8 (PyMySQL).

## O que o site faz

Cliente:
- Vê o catálogo com o estoque disponível.
- Monta o pedido, informa nome, telefone, data de nascimento e horário de retirada.
- Recebe um código de 6 caracteres para apresentar na loja.

Loja:
- Login do funcionário.
- Painel com os pedidos do dia.
- Muda o status: Reservado → Pronto (separado) → Retirado. Cancelar devolve o estoque.

Regras:
- Pedido só com estoque disponível. O estoque é reservado na hora do pedido.
- Retirada dentro do horário: seg–sáb 9h às 21h, dom 9h às 18h.
- Antecedência mínima de 30 minutos e máxima de 7 dias.
- Somente maiores de 18 anos.

## Como rodar no Windows

1. Instale o Python 3.11 ou superior (marque "Add Python to PATH").
2. Instale o MySQL Server 8 e anote a senha do usuário `root`.
3. No terminal, dentro da pasta do projeto:

   ```
   pip install -r requirements.txt
   set DB_USER=root
   set DB_PASS=SUA_SENHA
   python init_db.py
   python app.py
   ```

   No PowerShell, troque os `set` por: `$env:DB_USER="root"; $env:DB_PASS="SUA_SENHA"`

4. Abra http://127.0.0.1:5002 (cliente) e http://127.0.0.1:5002/loja (loja).

Usuário da loja: `valeria` / `1234`.

## Estrutura

```
mart-beer-retirada/
├── app.py            # rotas do cliente e da loja
├── regras.py         # horário de funcionamento e idade
├── db.py             # conexão com o MySQL
├── init_db.py        # cria o banco e o usuário da loja
├── schema.sql        # tabelas, categorias e produtos iniciais
├── requirements.txt
└── templates/        # telas HTML
```
=======
# mart-beer-retirada
Projeto acadêmico desenvolvido para a disciplina de Projeto Integrado, consistindo em um sistema de gestão de pedidos e retirada de produtos para a distribuidora Mart Beer.
>>>>>>> origin/main
