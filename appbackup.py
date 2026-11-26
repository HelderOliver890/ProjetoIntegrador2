import streamlit as st
from datetime import datetime

# ----------------------------
# CONFIGURAÇÃO
# ----------------------------
st.set_page_config(page_title="Organizador com IA", layout="centered")

st.title("🧠 Organizador Inteligente para TDAH")

# ----------------------------
# INICIALIZAÇÃO
# ----------------------------
if "tarefas" not in st.session_state:
    st.session_state.tarefas = []

# ----------------------------
# IA SIMPLES
# ----------------------------
def sugerir_prioridade(texto):
    texto = texto.lower()

    if "urgente" in texto or "prova" in texto or "hoje" in texto:
        return "Alta"
    elif "depois" in texto or "sem pressa" in texto:
        return "Baixa"
    else:
        return "Média"

# ----------------------------
# ADICIONAR TAREFA
# ----------------------------
st.subheader("➕ Adicionar tarefa")

with st.form("form_tarefa"):
    tarefa = st.text_input("Digite sua tarefa")
    data = st.date_input("Escolha a data do lembrete")
    enviar = st.form_submit_button("Adicionar")

    if enviar:
        if tarefa.strip() != "":
            prioridade = sugerir_prioridade(tarefa)

            st.session_state.tarefas.append({
                "texto": tarefa,
                "data": data,
                "prioridade": prioridade,
                "status": "Pendente"
            })

            st.success("Tarefa adicionada!")

# ----------------------------
# LISTA DE TAREFAS
# ----------------------------
st.subheader("📋 Lista de tarefas")

if len(st.session_state.tarefas) == 0:
    st.info("Nenhuma tarefa cadastrada.")
else:
    for i, t in enumerate(st.session_state.tarefas):

        col1, col2, col3, col4 = st.columns([4,2,2,2])

        with col1:
            st.write(f"**{t['texto']}**")

        with col2:
            st.write(f"📅 {t['data']}")

        with col3:
            if t["prioridade"] == "Alta":
                st.error("Alta")
            elif t["prioridade"] == "Média":
                st.warning("Média")
            else:
                st.success("Baixa")

        with col4:
            if st.button("✔", key=f"done_{i}"):
                st.session_state.tarefas[i]["status"] = "Concluída"

        if t["status"] == "Concluída":
            st.write("✅ Concluída")
        else:
            st.write("⏳ Pendente")

        st.divider()

# ----------------------------
# LEMBRETES
# ----------------------------
st.subheader("🔔 Lembretes de Hoje")

hoje = datetime.today().date()

lembretes = [
    t for t in st.session_state.tarefas
    if t["data"] == hoje and t["status"] == "Pendente"
]

if lembretes:
    for t in lembretes:
        st.warning(f"Lembrete: {t['texto']}")
else:
    st.success("Nenhum lembrete para hoje")

# ----------------------------
# IA - SUGESTÕES
# ----------------------------
st.subheader("🤖 Sugestões Inteligentes")

pendentes = [t for t in st.session_state.tarefas if t["status"] == "Pendente"]

if len(pendentes) > 5:
    st.info("Você tem muitas tarefas. Tente focar nas mais importantes.")

if any(t["prioridade"] == "Alta" for t in pendentes):
    st.warning("Você possui tarefas urgentes! Priorize elas.")

if len(pendentes) == 0 and len(st.session_state.tarefas) > 0:
    st.success("Parabéns! Você concluiu todas as tarefas 🎉")
