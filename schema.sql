-- Mart Beer - Site de reservas e pedidos para retirada na loja
-- Banco de dados MySQL

DROP DATABASE IF EXISTS martbeer;
CREATE DATABASE martbeer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE martbeer;

-- Funcionários da loja que acessam o painel
CREATE TABLE usuario (
    id_usuario  INT AUTO_INCREMENT PRIMARY KEY,
    nome        VARCHAR(100) NOT NULL,
    login       VARCHAR(30)  NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL
);

CREATE TABLE categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nome         VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE produto (
    id_produto    INT AUTO_INCREMENT PRIMARY KEY,
    id_categoria  INT           NOT NULL,
    nome          VARCHAR(120)  NOT NULL,
    preco         DECIMAL(10,2) NOT NULL,
    estoque       INT           NOT NULL DEFAULT 0,
    alcoolico     TINYINT(1)    NOT NULL DEFAULT 1,
    ativo         TINYINT(1)    NOT NULL DEFAULT 1,
    CONSTRAINT fk_prod_categoria FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria),
    CONSTRAINT ck_prod_preco   CHECK (preco > 0),
    CONSTRAINT ck_prod_estoque CHECK (estoque >= 0)
);

CREATE TABLE cliente (
    id_cliente      INT AUTO_INCREMENT PRIMARY KEY,
    nome            VARCHAR(100) NOT NULL,
    telefone        VARCHAR(15)  NOT NULL UNIQUE,
    data_nascimento DATE         NOT NULL
);

CREATE TABLE pedido (
    id_pedido          INT AUTO_INCREMENT PRIMARY KEY,
    codigo_retirada    CHAR(6)       NOT NULL UNIQUE,
    id_cliente         INT           NOT NULL,
    data_pedido        DATETIME      NOT NULL,
    data_hora_retirada DATETIME      NOT NULL,
    valor_total        DECIMAL(10,2) NOT NULL,
    status             ENUM('RESERVADO','PRONTO','RETIRADO','CANCELADO') NOT NULL DEFAULT 'RESERVADO',
    observacao         VARCHAR(200)  NULL,
    CONSTRAINT fk_pedido_cliente FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente)
);

CREATE TABLE item_pedido (
    id_item         INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido       INT           NOT NULL,
    id_produto      INT           NOT NULL,
    quantidade      INT           NOT NULL,
    preco_unitario  DECIMAL(10,2) NOT NULL,
    subtotal        DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_item_pedido  FOREIGN KEY (id_pedido)  REFERENCES pedido(id_pedido),
    CONSTRAINT fk_item_produto FOREIGN KEY (id_produto) REFERENCES produto(id_produto),
    CONSTRAINT ck_item_qtd CHECK (quantidade > 0)
);

CREATE INDEX idx_pedido_retirada ON pedido (data_hora_retirada);

INSERT INTO categoria (nome) VALUES ('Cervejas'), ('Destilados'), ('Refrigerantes e Águas'), ('Conveniência');

INSERT INTO produto (id_categoria, nome, preco, estoque, alcoolico) VALUES
(1, 'Cerveja Pilsen lata 350ml',          3.99, 240, 1),
(1, 'Cerveja Puro Malte long neck 330ml', 6.49, 96,  1),
(1, 'Cerveja Pilsen fardo 12 latas',      44.90, 15, 1),
(2, 'Vodka 1L',                           39.90, 8,  1),
(2, 'Cachaça 600ml',                      19.90, 2,  1),
(3, 'Refrigerante 2L',                    9.99,  30, 0),
(3, 'Água mineral 500ml',                 2.50,  60, 0),
(4, 'Gelo 5kg',                           14.00, 20, 0),
(4, 'Carvão 3kg',                         18.50, 10, 0);
