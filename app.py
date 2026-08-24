import streamlit as st
import requests

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Gestão de Estacionamento", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

API_URL = "http://localhost:3000/api"

# --- INJEÇÃO DE CSS PERSONALIZADO ---
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    
    h1, h2, h3 {
        color: #ffffff !important;
        font-family: 'Segoe UI', Roboto, sans-serif;
        font-weight: 700;
    }
    
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: bold;
        color: #00d26a !important;
    }

    .card-vaga-livre {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.2) 100%);
        border: 1px solid #10b981;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.15);
    }

    .card-vaga-ocupada {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(220, 38, 38, 0.2) 100%);
        border: 1px solid #ef4444;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.15);
    }

    .badge-status-livre {
        background-color: #10b981;
        color: #ffffff;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: bold;
        text-transform: uppercase;
    }

    .badge-status-ocupado {
        background-color: #ef4444;
        color: #ffffff;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: bold;
        text-transform: uppercase;
    }

    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

# --- GERADOR FIXO DE 30 VAGAS COM PREFERENCIAIS E IDOSOS ---
def gerar_estutura_vagas():
    vagas_list = []
    
    # 1º Andar
    for i in range(1, 11):
        if i in [1, 2]:
            tipo = "Preferencial (PNE)"
        elif i in [3, 4]:
            tipo = "Idoso"
        else:
            tipo = "Comum"
        vagas_list.append({"id": i, "codigo": f"A1{i:02d}", "andar": "1º Andar", "tipo": tipo})
        
    # 2º Andar
    for i in range(1, 11):
        if i == 1:
            tipo = "Preferencial (PNE)"
        elif i == 2:
            tipo = "Idoso"
        else:
            tipo = "Comum"
        vagas_list.append({"id": i + 10, "codigo": f"A2{i:02d}", "andar": "2º Andar", "tipo": tipo})
        
    # 3º Andar
    for i in range(1, 11):
        if i == 1:
            tipo = "Preferencial (PNE)"
        elif i == 2:
            tipo = "Idoso"
        else:
            tipo = "Comum"
        vagas_list.append({"id": i + 20, "codigo": f"A3{i:02d}", "andar": "3º Andar", "tipo": tipo})
        
    return vagas_list

VAGAS_ESTATICAS = gerar_estutura_vagas()

# --- NOTIFICAÇÕES ---
if "notificacao" not in st.session_state:
    st.session_state.notificacao = None

if st.session_state.notificacao:
    st.toast(st.session_state.notificacao, icon="🔔")
    st.session_state.notificacao = None

# --- FUNÇÕES BACKEND ---
def get_patio():
    try:
        r = requests.get(f"{API_URL}/patio")
        return r.json() if r.status_code == 200 else []
    except:
        return []

def get_relatorios():
    try:
        r = requests.get(f"{API_URL}/relatorios")
        return r.json() if r.status_code == 200 else {}
    except:
        return {}

# --- MODAIS DA APLICAÇÃO ---
@st.dialog("🎯 Estacionar na Vaga")
def modal_estacionar(vaga):
    info_tipo = f" ({vaga['tipo']})" if vaga['tipo'] != "Comum" else ""
    st.write(f"**Vaga Escolhida:** `{vaga['codigo']}` | **{vaga['andar']}**{info_tipo}")
    
    with st.form("form_checkin_modal"):
        placa_in = st.text_input("Placa do Veículo", placeholder="Ex: ABC1234")
        plano = st.selectbox("Plano de Cobrança", ["hora", "diaria", "anual"])
        
        if st.form_submit_button("Confirmar Entrada", use_container_width=True):
            if placa_in:
                payload = {
                    "placa": placa_in.upper(),
                    "vagaId": vaga['id'],
                    "vagaCodigo": vaga['codigo'],
                    "modalidade": plano
                }
                r = requests.post(f"{API_URL}/entrada", json=payload)
                if r.status_code in [200, 201]:
                    st.session_state.notificacao = f"Veículo {placa_in.upper()} estacionado na vaga {vaga['codigo']}!"
                    st.rerun()
                else:
                    st.error(r.json().get("mensagem", "Erro ao realizar entrada."))
            else:
                st.warning("Por favor, digite a placa do veículo.")

@st.dialog("👤 Cadastrar Cliente")
def modal_cliente():
    with st.form("form_modal_cli"):
        nome = st.text_input("Nome Completo")
        cpf = st.text_input("CPF")
        tel = st.text_input("Telefone")
        if st.form_submit_button("Salvar Cliente", use_container_width=True):
            if nome and cpf:
                r = requests.post(f"{API_URL}/clientes", json={"nome": nome, "cpf": cpf, "telefone": tel})
                if r.status_code in [200, 201]:
                    st.session_state.notificacao = "Cliente cadastrado com sucesso!"
                    st.rerun()
                else:
                    st.error(r.json().get("mensagem", "Erro ao cadastrar."))
            else:
                st.warning("Preencha Nome e CPF.")

@st.dialog("🚘 Cadastrar Veículo")
def modal_veiculo():
    with st.form("form_modal_veic"):
        placa = st.text_input("Placa")
        cpf_dono = st.text_input("CPF do Cliente Dono")
        modelo = st.text_input("Marca / Modelo")
        cor = st.text_input("Cor")
        ano = st.text_input("Ano")
        tipo = st.selectbox("Tipo", ["Carro", "Moto", "Camionete", "Outro"])
        tamanho = st.selectbox("Tamanho", ["Pequeno", "Médio", "Grande"])
        
        if st.form_submit_button("Salvar Veículo", use_container_width=True):
            if placa and cpf_dono:
                payload = {
                    "placa": placa.upper(),
                    "cpfCliente": cpf_dono,
                    "marcaModelo": modelo,
                    "cor": cor,
                    "tipo": tipo,
                    "tamanho": tamanho,
                    "ano": ano
                }
                r = requests.post(f"{API_URL}/veiculos", json=payload)
                if r.status_code in [200, 201]:
                    st.session_state.notificacao = f"Veículo {placa.upper()} cadastrado!"
                    st.rerun()
                else:
                    st.error(r.json().get("mensagem", "Erro no cadastro."))
            else:
                st.warning("Preencha Placa e CPF.")

# --- SIDEBAR (PAINEL LATERAL) ---
with st.sidebar:
    st.markdown("## ⚙️ Cadastros Rápidos")
    col_b1, col_b2 = st.columns(2)
    if col_b1.button("👤 Cliente", use_container_width=True):
        modal_cliente()
    if col_b2.button("🚘 Veículo", use_container_width=True):
        modal_veiculo()

    st.divider()
    st.info("💡 **Estrutura:** 3 andares com 10 vagas cada (30 no total).")

# --- CONTEÚDO PRINCIPAL ---
st.title("🛡️ Central de Controle do Estacionamento")

modo_visao = st.radio("Selecione o Módulo", ["🅿️ Escolha de Vaga e Pátio", "📈 Indicadores Financeiros"], horizontal=True)

patio = get_patio()
patio_map = {p['vagaCodigo']: p for p in patio}

st.divider()

if modo_visao == "🅿️ Escolha de Vaga e Pátio":
    total_vagas = len(VAGAS_ESTATICAS)
    ocupadas = len(patio)
    livres_count = total_vagas - ocupadas
    
    k1, k2, k3 = st.columns(3)
    k1.metric("Capacidade Total", f"{total_vagas} Vagas")
    k2.metric("Vagas Disponíveis", f"{livres_count}")
    k3.metric("Ocupação Atual", f"{ocupadas}")
    
    st.markdown("### Mapa de Vagas")
    
    # Filtros de Visualização
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        andar_selecionado = st.selectbox("🏢 Selecione o Andar:", options=["Todos", "1º Andar", "2º Andar", "3º Andar"])
    with col_f2:
        tipos_disponiveis = sorted(list(set(v['tipo'] for v in VAGAS_ESTATICAS)))
        tipo_selecionado = st.multiselect("🔍 Tipo de vaga:", options=tipos_disponiveis, default=tipos_disponiveis)
    
    # Filtrando as 30 vagas
    vagas_filtradas = VAGAS_ESTATICAS
    if andar_selecionado != "Todos":
        vagas_filtradas = [v for v in vagas_filtradas if v['andar'] == andar_selecionado]
    vagas_filtradas = [v for v in vagas_filtradas if v['tipo'] in tipo_selecionado]

    # Renderização dos Cards
    if vagas_filtradas:
        cols = st.columns(4)
        for idx, v in enumerate(vagas_filtradas):
            cod = v['codigo']
            tipo = v['tipo']
            andar = v['andar']
            is_ocupada = cod in patio_map
            
            # Formatação do texto do tipo/adereço
            if tipo == "Preferencial (PNE)":
                detalhe_vaga = " | ♿ Preferencial (PNE)"
            elif tipo == "Idoso":
                detalhe_vaga = " | 👵 Idoso"
            else:
                detalhe_vaga = ""
            
            with cols[idx % 4]:
                if is_ocupada:
                    reg = patio_map[cod]
                    st.markdown(f"""
                    <div class="card-vaga-ocupada">
                        <span class="badge-status-ocupado">Ocupada</span>
                        <h3 style="margin-top: 10px; margin-bottom: 2px;">Vaga {cod}</h3>
                        <p style="margin: 0; color: #d0d0d0; font-size: 0.85rem;">📍 {andar}{detalhe_vaga}</p>
                        <hr style="border-color: rgba(255,255,255,0.1); margin: 8px 0;">
                        <p style="margin: 0; font-size: 1.1rem;">🚗 <b>{reg['placa']}</b></p>
                        <p style="margin: 0; color: #a0a0a0; font-size: 0.85rem;">Plano: {reg['modalidade'].capitalize()}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"🔴 Liberar Vaga {cod}", key=f"btn_saida_{reg['id']}", use_container_width=True):
                        r = requests.post(f"{API_URL}/saida", json={"registroId": reg['id']})
                        if r.status_code == 200:
                            d = r.json()
                            st.session_state.notificacao = f"Saída Concluída! Placa: {reg['placa']} | Total: R$ {d['totalPagar']:.2f}"
                            st.rerun()
                else:
                    st.markdown(f"""
                    <div class="card-vaga-livre">
                        <span class="badge-status-livre">Livre</span>
                        <h3 style="margin-top: 10px; margin-bottom: 2px;">Vaga {cod}</h3>
                        <p style="margin: 0; color: #d0d0d0; font-size: 0.85rem;">📍 {andar}{detalhe_vaga}</p>
                        <hr style="border-color: rgba(255,255,255,0.1); margin: 8px 0;">
                        <p style="margin: 0; color: #10b981; font-size: 0.9rem;">Disponível</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"🟢 Reservar Vaga {cod}", key=f"btn_entrar_{v['id']}", use_container_width=True):
                        modal_estacionar(v)
    else:
        st.info("Nenhuma vaga encontrada para os filtros selecionados.")

else:
    rel = get_relatorios()
    st.markdown("### Resumo de Desempenho")
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Faturamento Acumulado", f"R$ {rel.get('totalArrecadado', 0):.2f}")
    m2.metric("Veículos Atendidos", rel.get('totalVeiculosAtendidos', 0))
    m3.metric("Total de Clientes", rel.get('clientesCadastrados', 0))
    
    st.markdown("### Histórico de Atendimentos")
    historico = rel.get('historico', [])
    if historico:
        st.dataframe(historico, use_container_width=True)
    else:
        st.info("Nenhuma movimentação finalizada no registro.")