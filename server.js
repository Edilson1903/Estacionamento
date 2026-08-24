const express = require('express');
const cors = require('cors');

const app = express();
app.use(express.json());
app.use(cors());

// --- BANCO DE DADOS EM MEMÓRIA ---
let clientes = [];
let veiculos = [];
let vagas = [
    { id: 1, codigo: 'A1', tipo: 'Normal', status: 'Livre' },
    { id: 2, codigo: 'A2', tipo: 'Normal', status: 'Livre' },
    { id: 3, codigo: 'P1', tipo: 'Preferencial (PCD)', status: 'Livre' },
    { id: 4, codigo: 'I1', tipo: 'Idoso', status: 'Livre' },
    { id: 5, codigo: 'M1', tipo: 'Moto', status: 'Livre' }
];
let registros = [];
let historicoSaidas = [];

// --- TABELA DE PREÇOS (PADRÃO) ---
const PRECOS = {
    hora: 10.00,
    diaria: 60.00,
    anual: 1200.00
};

// 1. Cadastrar Cliente
app.post('/api/clientes', (req, res) => {
    const { nome, cpf, telefone } = req.body;

    const clienteExistente = clientes.find(c => c.cpf === cpf);
    if (clienteExistente) {
        return res.status(400).json({ mensagem: 'CPF já cadastrado.' });
    }

    const novoCliente = { id: clientes.length + 1, nome, cpf, telefone };
    clientes.push(novoCliente);
    res.status(201).json({ mensagem: 'Cliente cadastrado com sucesso!', cliente: novoCliente });
});

// 2. Cadastrar Veículo
app.post('/api/veiculos', (req, res) => {
    const { placa, cpfCliente, marcaModelo, cor, tipo, tamanho, ano } = req.body;
    const placaUpper = placa.toUpperCase();

    const cliente = clientes.find(c => c.cpf === cpfCliente);
    if (!cliente) {
        return res.status(404).json({ mensagem: 'Cliente não encontrado com esse CPF.' });
    }

    const veiculoExistente = veiculos.find(v => v.placa === placaUpper);
    if (veiculoExistente) {
        return res.status(400).json({ mensagem: 'Veículo com esta placa já cadastrado.' });
    }

    const novoVeiculo = {
        placa: placaUpper,
        clienteCpf: cpfCliente,
        marcaModelo,
        cor,
        tipo,
        tamanho,
        ano
    };
    veiculos.push(novoVeiculo);
    res.status(201).json({ mensagem: 'Veículo cadastrado com sucesso!' });
});

// 3. Listar Vagas
app.get('/api/vagas', (req, res) => {
    res.json(vagas);
});

// 4. Listar Pátio Ativo
app.get('/api/patio', (req, res) => {
    const ativos = registros.filter(r => r.status === 'Ativo');
    res.json(ativos);
});

// 5. Registrar Entrada
app.post('/api/entrada', (req, res) => {
    const { placa, vagaId, modalidade } = req.body; // modalidade: 'hora', 'diaria', 'anual'
    const placaUpper = placa.toUpperCase();

    const veiculo = veiculos.find(v => v.placa === placaUpper);
    if (!veiculo) {
        return res.status(404).json({ mensagem: 'Veículo não cadastrado! Cadastre-o primeiro.' });
    }

    const vaga = vagas.find(v => v.id === parseInt(vagaId) && v.status === 'Livre');
    if (!vaga) {
        return res.status(400).json({ mensagem: 'Vaga indisponível ou inexistente.' });
    }

    vaga.status = 'Ocupada';

    const novoRegistro = {
        id: registros.length + 1,
        placa: placaUpper,
        vagaId: vaga.id,
        vagaCodigo: vaga.codigo,
        modalidade: modalidade || 'hora',
        entrada: new Date(),
        saida: null,
        valorPago: 0,
        status: 'Ativo'
    };

    registros.push(novoRegistro);
    res.status(201).json({ mensagem: 'Entrada registrada com sucesso!' });
});

// 6. Registrar Saída e Cálculo de Preços
app.post('/api/saida', (req, res) => {
    const { registroId } = req.body;
    const registro = registros.find(r => r.id === parseInt(registroId) && r.status === 'Ativo');

    if (!registro) {
        return res.status(404).json({ mensagem: 'Registro não encontrado ou já finalizado.' });
    }

    registro.saida = new Date();
    const diffMs = registro.saida - new Date(registro.entrada);
    let valorTotal = 0;
    let duracaoFormatada = '';

    if (registro.modalidade === 'anual') {
        valorTotal = 0; // Já pago no plano anual
        duracaoFormatada = 'Plano Anual';
    } else if (registro.modalidade === 'diaria') {
        const dias = Math.max(1, Math.ceil(diffMs / (1000 * 60 * 60 * 24)));
        valorTotal = dias * PRECOS.diaria;
        duracaoFormatada = `${dias} dia(s)`;
    } else {
        // Cobrança por Hora
        const horas = Math.max(1, Math.ceil(diffMs / (1000 * 60 * 60)));
        valorTotal = horas * PRECOS.hora;
        duracaoFormatada = `${horas} hora(s)`;
    }

    registro.valorPago = valorTotal;
    registro.status = 'Finalizado';

    // Desocupar a vaga
    const vaga = vagas.find(v => v.id === registro.vagaId);
    if (vaga) vaga.status = 'Livre';

    // Adicionar aos relatórios
    historicoSaidas.push({ ...registro, duracaoFormatada });

    res.json({
        mensagem: 'Saída concluída!',
        duracao: duracaoFormatada,
        totalPagar: valorTotal
    });
});

// 7. Obter Relatórios
app.get('/api/relatorios', (req, res) => {
    const totalArrecadado = historicoSaidas.reduce((acc, curr) => acc + curr.valorPago, 0);
    res.json({
        totalArrecadado,
        totalVeiculosAtendidos: historicoSaidas.length,
        veiculosCadastrados: veiculos.length,
        clientesCadastrados: clientes.length,
        historico: historicoSaidas
    });
});

app.listen(3000, () => console.log('Servidor rodando em http://localhost:3000'));