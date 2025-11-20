import streamlit as st
import requests
import json
from datetime import datetime

# Configuração da Página
st.set_page_config(page_title="MediVoice - Prontuário Inteligente", layout="wide")

API_URL = "http://127.0.0.1:8000"

st.title("🏥 MediVoice: Sistema de Prontuário com IA")

# --- Sidebar para Navegação ---
menu = st.sidebar.selectbox("Menu", ["Cadastro de Paciente", "Nova Evolução (Áudio)", "Consultar Prontuário"])

# --- Função Auxiliar para buscar pacientes ---
def get_pacientes_lista():
    try:
        response = requests.get(f"{API_URL}/pacientes/")
        if response.status_code == 200:
            return {p['id']: f"{p['nome_completo']} (CPF: {p['cpf']})" for p in response.json()}
        return {}
    except:
        st.error("Erro ao conectar com a API. O servidor está rodando?")
        return {}

# --- Tela 1: Cadastro de Paciente ---
if menu == "Cadastro de Paciente":
    st.header("Novo Paciente")
    with st.form("form_cadastro"):
        nome = st.text_input("Nome Completo")
        cpf = st.text_input("CPF")
        nasc = st.text_input("Data de Nascimento (DD/MM/AAAA)")
        submitted = st.form_submit_button("Cadastrar")

        if submitted:
            payload = {
                "nome_completo": nome,
                "cpf": cpf,
                "data_nascimento": nasc
            }
            try:
                res = requests.post(f"{API_URL}/pacientes/", json=payload)
                if res.status_code == 200:
                    st.success(f"Paciente {nome} cadastrado com sucesso!")
                else:
                    st.error(f"Erro: {res.text}")
            except Exception as e:
                st.error(f"Erro de conexão: {e}")

# --- Tela 2: Evolução por Áudio ---
elif menu == "Nova Evolução (Áudio)":
    st.header("Transcrição de Evolução Médica")
    
    mapa_pacientes = get_pacientes_lista()
    
    if not mapa_pacientes:
        st.warning("Nenhum paciente cadastrado.")
    else:
        paciente_selecionado_id = st.selectbox(
            "Selecione o Paciente", 
            options=list(mapa_pacientes.keys()),
            format_func=lambda x: mapa_pacientes[x]
        )
        
        col1, col2 = st.columns(2)
        with col1:
            crm = st.text_input("CRM do Médico", value="12345-SP")
        with col2:
            tipo = st.selectbox("Tipo de Registro", ["Evolução Diária", "Anamnese", "Laudo", "Prescrição"])

        st.divider()
        st.subheader("Gravação ou Upload")
        
        # Opção de Upload de arquivo
        uploaded_file = st.file_uploader("Arraste um áudio aqui (mp3, wav, m4a)", type=["mp3", "wav", "m4a", "ogg"])
        
        if st.button("Processar e Salvar Evolução"):
            if uploaded_file is not None and paciente_selecionado_id:
                with st.spinner('A IA está ouvindo e transcrevendo... Isso pode levar alguns segundos.'):
                    try:
                        files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
                        data = {
                            'paciente_id': paciente_selecionado_id,
                            'crm_medico': crm,
                            'tipo_registro': tipo
                        }
                        
                        res = requests.post(f"{API_URL}/evolucoes/audio/", data=data, files=files)
                        
                        if res.status_code == 200:
                            resultado = res.json()
                            st.success("Transcrição realizada e salva com sucesso!")
                            st.text_area("Texto Transcrito:", value=resultado['texto_transcrito'], height=200)
                        else:
                            st.error(f"Erro na API: {res.text}")
                            
                    except Exception as e:
                        st.error(f"Erro técnico: {e}")
            else:
                st.warning("Por favor, selecione um paciente e faça upload de um áudio.")

# --- Tela 3: Consultar Prontuário ---
elif menu == "Consultar Prontuário":
    st.header("Histórico do Paciente")
    
    mapa_pacientes = get_pacientes_lista()
    if mapa_pacientes:
        paciente_id = st.selectbox(
            "Buscar Paciente", 
            options=list(mapa_pacientes.keys()),
            format_func=lambda x: mapa_pacientes[x]
        )
        
        if st.button("Carregar Histórico"):
            try:
                res = requests.get(f"{API_URL}/pacientes/{paciente_id}")
                if res.status_code == 200:
                    dados = res.json()
                    st.info(f"Paciente: {dados['nome_completo']} | Nascimento: {dados['data_nascimento']}")
                    
                    st.write("---")
                    st.subheader("Evoluções")
                    
                    if not dados['evolucoes']:
                        st.write("Nenhum registro encontrado.")
                    
                    for evo in dados['evolucoes']:
                        with st.expander(f"{evo['data_registro']} - {evo['tipo_registro']} (Médico CRM: {evo['crm_medico']})"):
                            st.markdown(f"**Transcrição:**")
                            st.write(evo['texto_transcrito'])
            except Exception as e:
                st.error(f"Erro: {e}")