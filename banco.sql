-- Tabela de Clientes
CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cpf_cnpj VARCHAR(20) UNIQUE NOT NULL
);

-- Tabela de Veículos
CREATE TABLE veiculos (
    placa VARCHAR(10) PRIMARY KEY,
    cliente_id INT REFERENCES clientes(id) ON DELETE SET NULL,
    modelo VARCHAR(50) NOT NULL,
    cor VARCHAR(20),
    tipo VARCHAR(20),
    tamanho VARCHAR(20)
);

-- Tabela de Vagas
CREATE TABLE vagas (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(10) UNIQUE NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'Livre'
);

-- Tabela de Registros de Entrada e Saída
CREATE TABLE registros (
    id SERIAL PRIMARY KEY,
    placa VARCHAR(10) REFERENCES veiculos(placa),
    vaga_id INT REFERENCES vagas(id),
    data_entrada TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_saida TIMESTAMP,
    valor_pago DECIMAL(10, 2) DEFAULT 0.00,
    status VARCHAR(20) DEFAULT 'Ativo'
);

-- Vagas Iniciais para Teste
INSERT INTO vagas (codigo, tipo) VALUES 
('A1', 'Normal'), 
('A2', 'Normal'), 
('P1', 'Preferencial');