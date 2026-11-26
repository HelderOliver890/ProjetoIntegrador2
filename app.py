
import streamlit as st
import sqlite3
import random
from datetime import datetime, date, time, timedelta
from streamlit_autorefresh import st_autorefresh

# ==========================================
# CONFIGURAÇÃO
# ==========================================

st.set_page_config(
    page_title="Organizador Inteligente - TDAH",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🧠 Organizador Inteligente")
st.caption("Um espaço para organizar tarefas, acompanhar sua rotina e encontrar seu ritmo.")

# ==========================================
# BANCO DE DADOS SQLITE
# ==========================================

conexao = sqlite3.connect("tarefas.db", check_same_thread=False)
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tarefas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descricao TEXT,
    data TEXT NOT NULL,
    horario TEXT NOT NULL,
    prioridade TEXT NOT NULL,
    status TEXT NOT NULL,
    etapas TEXT
)
""")

conexao.commit()


def buscar_tarefas():
    cursor.execute("""
        SELECT id, titulo, descricao, data, horario,
               prioridade, status, etapas
        FROM tarefas
        ORDER BY data, horario
    """)
    return cursor.fetchall()


def adicionar_tarefa(titulo, descricao, data_tarefa, horario,
                     prioridade, etapas=""):
    cursor.execute("""
        INSERT INTO tarefas
        (titulo, descricao, data, horario, prioridade, status, etapas)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        titulo, descricao, str(data_tarefa),
        str(horario), prioridade, "Pendente", etapas
    ))
    conexao.commit()


def atualizar_tarefa(id_tarefa, titulo, descricao, data_tarefa,
                     horario, prioridade):
    cursor.execute("""
        UPDATE tarefas
        SET titulo=?, descricao=?, data=?, horario=?, prioridade=?
        WHERE id=?
    """, (
        titulo, descricao, str(data_tarefa),
        str(horario), prioridade, id_tarefa
    ))
    conexao.commit()


def atualizar_status(id_tarefa, status):
    cursor.execute(
        "UPDATE tarefas SET status=? WHERE id=?",
        (status, id_tarefa)
    )
    conexao.commit()


def atualizar_etapas(id_tarefa, etapas):
    cursor.execute(
        "UPDATE tarefas SET etapas=? WHERE id=?",
        (etapas, id_tarefa)
    )
    conexao.commit()


def excluir_tarefa(id_tarefa):
    cursor.execute("DELETE FROM tarefas WHERE id=?", (id_tarefa,))
    conexao.commit()


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def analisar_prioridade(tarefa):
    """Sugere uma prioridade com base no texto e no prazo."""

    texto = (tarefa[1] + " " + (tarefa[2] or "")).lower()
    prazo = date.fromisoformat(tarefa[3])
    hoje = date.today()

    if any(palavra in texto for palavra in
           ["urgente", "prova", "entrega", "importante"]):
        return "Alta"

    if prazo <= hoje + timedelta(days=1):
        return "Alta"

    if prazo <= hoje + timedelta(days=3):
        return "Média"

    return "Baixa"


def gerar_etapas(titulo):
    """Cria uma sugestão inicial de pequenas etapas."""

    texto = titulo.lower()

    if any(p in texto for p in ["trabalho", "relatório", "projeto"]):
        return [
            "Separar os materiais necessários",
            "Pesquisar o assunto",
            "Organizar os tópicos",
            "Desenvolver o conteúdo",
            "Revisar o trabalho"
        ]

    if any(p in texto for p in ["estudar", "prova", "avaliação"]):
        return [
            "Separar o conteúdo de estudo",
            "Escolher um assunto para começar",
            "Estudar o primeiro assunto",
            "Fazer exercícios",
            "Revisar o conteúdo"
        ]

    if any(p in texto for p in ["limpar", "organizar"]):
        return [
            "Separar o que precisa ser organizado",
            "Começar por uma pequena parte",
            "Continuar por outra parte",
            "Finalizar e conferir"
        ]

    return [
        "Preparar o que será necessário",
        "Começar pela primeira pequena etapa",
        "Continuar a atividade",
        "Conferir se foi concluída"
    ]


DICAS = {
    "Organização": [
        "Anote suas atividades assim que lembrar delas.",
        "Utilize uma lista única para reunir suas tarefas.",
        "Organize o dia escolhendo algumas atividades prioritárias."
    ],
    "Concentração": [
        "Experimente deixar o celular longe durante uma atividade.",
        "Escolha um ambiente com menos distrações.",
        "Tente se concentrar em uma tarefa por vez."
    ],
    "Procrastinação": [
        "Comece por apenas cinco minutos. O objetivo inicial é começar.",
        "Divida uma atividade grande em pequenas etapas.",
        "Não espere ter vontade para começar: escolha uma primeira ação simples."
    ],
    "Memória": [
        "Configure lembretes para compromissos importantes.",
        "Mantenha seus objetos importantes em lugares definidos.",
        "Registre compromissos no momento em que forem combinados."
    ],
    "Descanso": [
        "Inclua pequenas pausas entre atividades.",
        "Evite planejar mais tarefas do que consegue realizar.",
        "Respeite seus limites e ajuste sua rotina quando necessário."
    ]
}


def escolher_dica(categoria=None):
    if categoria is None:
        categoria = random.choice(list(DICAS.keys()))
    return categoria, random.choice(DICAS[categoria])


# ==========================================
# CARREGAR DADOS
# ==========================================

tarefas = buscar_tarefas()

hoje = date.today()
agora = datetime.now()

pendentes = [t for t in tarefas if t[6] == "Pendente"]
concluidas = [t for t in tarefas if t[6] == "Concluída"]

tarefas_hoje = [
    t for t in tarefas
    if t[3] == str(hoje) and t[6] == "Pendente"
]

atrasadas = [
    t for t in pendentes
    if date.fromisoformat(t[3]) < hoje
]

# ==========================================
# MENU LATERAL
# ==========================================

st.sidebar.title("Menu")

pagina = st.sidebar.radio(
    "Escolha uma área:",
    [
        "Painel inicial",
        "Minhas tarefas",
        "Assistente inteligente",
        "Dividir tarefas",
        "Foco e concentração",
        "Dicas para organização"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Organizador Inteligente para TDAH")


# ==========================================
# 1. PAINEL INICIAL
# ==========================================

if pagina == "Painel inicial":

    st.header("Seu dia em resumo")
    st.write("Acompanhe suas atividades e avance no seu próprio ritmo.")

    total = len(tarefas)
    total_concluidas = len(concluidas)
    total_pendentes = len(pendentes)

    progresso = total_concluidas / total if total > 0 else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Total de tarefas", total)
    col2.metric("Pendentes", total_pendentes)
    col3.metric("Concluídas", total_concluidas)

    st.subheader("Progresso geral")
    st.progress(progresso)
    st.caption(f"{int(progresso * 100)}% das tarefas concluídas.")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Tarefas de hoje")

        if tarefas_hoje:
            for t in tarefas_hoje:
                st.warning(f"**{t[1]}** — {t[4]}")
        else:
            st.success("Você não tem tarefas pendentes para hoje.")

    with col2:
        st.subheader("Tarefas atrasadas")

        if atrasadas:
            for t in atrasadas:
                st.error(f"**{t[1]}** — prazo: {t[3]}")
        else:
            st.success("Nenhuma tarefa atrasada.")

    st.divider()

    st.subheader("Próximas atividades")

    proximas = sorted(
        pendentes,
        key=lambda t: (t[3], t[4])
    )[:5]

    if proximas:
        for t in proximas:
            st.write(
                f"📌 **{t[1]}** | {t[3]} às {t[4]} | "
                f"Prioridade: {t[5]}"
            )
    else:
        st.info("Cadastre uma tarefa para começar.")

    st.divider()

    st.subheader("Uma dica para hoje")

    categoria, dica = escolher_dica()
    st.info(f"**{categoria}:** {dica}")


# ==========================================
# 2. MINHAS TAREFAS
# ==========================================

elif pagina == "Minhas tarefas":

    st.header("Minhas tarefas")

    with st.expander("➕ Cadastrar nova tarefa", expanded=True):

        with st.form("form_nova_tarefa"):

            titulo = st.text_input("Nome da tarefa")
            descricao = st.text_area("Descrição (opcional)")

            col1, col2 = st.columns(2)

            with col1:
                data_tarefa = st.date_input(
                    "Data da tarefa",
                    value=hoje
                )

            with col2:
                horario = st.time_input(
                    "Horário",
                    value=time(9, 0)
                )

            prioridade = st.selectbox(
                "Prioridade",
                ["Alta", "Média", "Baixa"]
            )

            salvar = st.form_submit_button(
                "Adicionar tarefa",
                use_container_width=True
            )

            if salvar:
                if titulo.strip():
                    adicionar_tarefa(
                        titulo.strip(),
                        descricao,
                        data_tarefa,
                        horario,
                        prioridade
                    )
                    st.success("Tarefa cadastrada!")
                    st.rerun()
                else:
                    st.error("Digite o nome da tarefa.")

    st.divider()

    st.subheader("Lista de atividades")

    filtro = st.selectbox(
        "Filtrar tarefas",
        ["Todas", "Pendentes", "Concluídas"]
    )

    if filtro == "Pendentes":
        lista = pendentes
    elif filtro == "Concluídas":
        lista = concluidas
    else:
        lista = tarefas

    if not lista:
        st.info("Nenhuma tarefa encontrada.")

    for t in lista:

        with st.container(border=True):

            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"### {t[1]}")
                st.write(t[2] or "Sem descrição.")
                st.caption(
                    f"Data: {t[3]} | Horário: {t[4]} | "
                    f"Prioridade: {t[5]}"
                )

                if t[6] == "Concluída":
                    st.success("Concluída")
                else:
                    st.warning("Pendente")

            with col2:
                if t[6] == "Pendente":
                    if st.button("Concluir", key=f"concluir_{t[0]}"):
                        atualizar_status(t[0], "Concluída")
                        st.rerun()
                else:
                    if st.button("Reabrir", key=f"reabrir_{t[0]}"):
                        atualizar_status(t[0], "Pendente")
                        st.rerun()

                if st.button("Excluir", key=f"excluir_{t[0]}"):
                    excluir_tarefa(t[0])
                    st.rerun()

            with st.expander("Editar tarefa"):

                with st.form(f"editar_{t[0]}"):

                    novo_titulo = st.text_input(
                        "Nome",
                        value=t[1]
                    )

                    nova_descricao = st.text_area(
                        "Descrição",
                        value=t[2] or ""
                    )

                    nova_data = st.date_input(
                        "Data",
                        value=date.fromisoformat(t[3]),
                        key=f"data_{t[0]}"
                    )

                    novo_horario = st.time_input(
                        "Horário",
                        value=time.fromisoformat(t[4]),
                        key=f"hora_{t[0]}"
                    )

                    nova_prioridade = st.selectbox(
                        "Prioridade",
                        ["Alta", "Média", "Baixa"],
                        index=["Alta", "Média", "Baixa"].index(t[5]),
                        key=f"prioridade_{t[0]}"
                    )

                    salvar_edicao = st.form_submit_button("Salvar alterações")

                    if salvar_edicao:
                        if novo_titulo.strip():
                            atualizar_tarefa(
                                t[0],
                                novo_titulo,
                                nova_descricao,
                                nova_data,
                                novo_horario,
                                nova_prioridade
                            )
                            st.success("Tarefa atualizada!")
                            st.rerun()
                        else:
                            st.error("O nome não pode ficar vazio.")


# ==========================================
# 3. ASSISTENTE INTELIGENTE
# ==========================================

elif pagina == "Assistente inteligente":

    st.header("Assistente inteligente")
    st.write(
        "O sistema analisa suas tarefas e oferece sugestões "
        "para ajudar na organização."
    )

    if not pendentes:

        st.success("Você não possui tarefas pendentes!")

    else:

        st.subheader("Análise da sua rotina")

        if len(pendentes) >= 5:
            st.warning(
                "Você possui várias tarefas pendentes. "
                "Considere organizar suas atividades e escolher "
                "uma de cada vez."
            )

        if atrasadas:
            st.error(
                f"Você possui {len(atrasadas)} tarefa(s) atrasada(s). "
                "Avalie quais ainda precisam ser realizadas."
            )

        tarefas_ordenadas = sorted(
            pendentes,
            key=lambda t: (
                date.fromisoformat(t[3]),
                {"Alta": 0, "Média": 1, "Baixa": 2}.get(t[5], 3)
            )
        )

        st.subheader("Sugestões para suas tarefas")

        for t in tarefas_ordenadas:

            sugestao = analisar_prioridade(t)

            with st.container(border=True):

                st.markdown(f"### {t[1]}")

                st.write(f"Prazo: {t[3]} às {t[4]}")
                st.write(f"Prioridade cadastrada: {t[5]}")
                st.write(f"Prioridade sugerida: **{sugestao}**")

                prazo = date.fromisoformat(t[3])

                if prazo < hoje:
                    st.error(
                        "Esta atividade está atrasada. "
                        "Verifique se é necessário atualizar o prazo."
                    )

                elif prazo == hoje:
                    st.warning(
                        "Esta atividade tem prazo para hoje. "
                        "Considere começar por uma pequena etapa."
                    )

                elif sugestao == "Alta":
                    st.warning(
                        "Esta tarefa merece atenção. "
                        "Reserve um período para realizá-la."
                    )

                else:
                    st.info(
                        "Você pode planejar esta atividade "
                        "em um horário adequado."
                    )

        st.divider()

        st.subheader("Minha recomendação")

        primeira = tarefas_ordenadas[0]

        st.success(
            f"Experimente começar por: **{primeira[1]}**. "
            "Concentre-se nessa atividade antes de passar para outra."
        )


# ==========================================
# 4. DIVIDIR TAREFAS
# ==========================================

elif pagina == "Dividir tarefas":

    st.header("Dividir tarefas grandes")

    st.write(
        "Transforme uma atividade complexa em pequenas etapas "
        "para facilitar o início e o acompanhamento."
    )

    if pendentes:

        opcoes = {
            f"{t[1]} (ID {t[0]})": t
            for t in pendentes
        }

        escolha = st.selectbox(
            "Selecione uma tarefa",
            list(opcoes.keys())
        )

        tarefa_escolhida = opcoes[escolha]

        st.subheader("Etapas sugeridas")

        if st.button("Gerar etapas para esta tarefa"):
            etapas = gerar_etapas(tarefa_escolhida[1])
            atualizar_etapas(
                tarefa_escolhida[0],
                "\n".join(etapas)
            )
            st.rerun()

        etapas_salvas = tarefa_escolhida[7] or ""

        if etapas_salvas:

            lista_etapas = etapas_salvas.split("\n")

            st.write("Marque as etapas concluídas:")

            if "etapas_marcadas" not in st.session_state:
                st.session_state.etapas_marcadas = {}

            chave = f"etapas_{tarefa_escolhida[0]}"

            if chave not in st.session_state.etapas_marcadas:
                st.session_state.etapas_marcadas[chave] = []

            marcadas = st.session_state.etapas_marcadas[chave]

            novas_marcadas = []

            for i, etapa in enumerate(lista_etapas):

                marcada = st.checkbox(
                    etapa,
                    value=i in marcadas,
                    key=f"etapa_{tarefa_escolhida[0]}_{i}"
                )

                if marcada:
                    novas_marcadas.append(i)

            st.session_state.etapas_marcadas[chave] = novas_marcadas

            percentual = (
                len(novas_marcadas) / len(lista_etapas)
                if lista_etapas else 0
            )

            st.progress(percentual)
            st.caption(
                f"{len(novas_marcadas)} de {len(lista_etapas)} etapas concluídas."
            )

            if len(novas_marcadas) == len(lista_etapas):
                st.success("Todas as etapas foram concluídas!")

            if st.button("Limpar etapas marcadas"):
                st.session_state.etapas_marcadas[chave] = []
                st.rerun()

        else:
            st.info("Clique em 'Gerar etapas' para começar.")

    else:
        st.info("Cadastre uma tarefa pendente para utilizar esta função.")


# ==========================================
# 5. FOCO E CONCENTRAÇÃO
# ==========================================

elif pagina == "Foco e concentração":

    st.header("Foco e concentração")

    st.write(
        "Utilize um temporizador para organizar períodos "
        "de concentração e descanso."
    )

    st.subheader("Temporizador de foco")

    col1, col2 = st.columns(2)

    with col1:
        minutos_foco = st.number_input(
            "Tempo de concentração (minutos)",
            min_value=1,
            max_value=120,
            value=25
        )

    with col2:
        minutos_pausa = st.number_input(
            "Tempo de descanso (minutos)",
            min_value=1,
            max_value=60,
            value=5
        )

    if "timer_fim" not in st.session_state:
        st.session_state.timer_fim = None

    if "timer_tipo" not in st.session_state:
        st.session_state.timer_tipo = "Foco"

    if "timer_duracao" not in st.session_state:
        st.session_state.timer_duracao = 0

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Iniciar foco", use_container_width=True):
            st.session_state.timer_tipo = "Foco"
            st.session_state.timer_duracao = int(minutos_foco * 60)
            st.session_state.timer_fim = (
                datetime.now() + timedelta(
                    seconds=st.session_state.timer_duracao
                )
            )
            st.rerun()

    with col2:
        if st.button("Iniciar descanso", use_container_width=True):
            st.session_state.timer_tipo = "Descanso"
            st.session_state.timer_duracao = int(minutos_pausa * 60)
            st.session_state.timer_fim = (
                datetime.now() + timedelta(
                    seconds=st.session_state.timer_duracao
                )
            )
            st.rerun()

    with col3:
        if st.button("Parar", use_container_width=True):
            st.session_state.timer_fim = None
            st.rerun()

    if st.session_state.timer_fim:

        st_autorefresh(interval=1000, key="atualizar_timer")

        segundos = max(
            0,
            int(
                (st.session_state.timer_fim - datetime.now()).total_seconds()
            )
        )

        minutos = segundos // 60
        segundos_restantes = segundos % 60

        st.subheader(st.session_state.timer_tipo)

        st.markdown(
            f"<h1 style='text-align:center;font-size:70px;'>"
            f"{minutos:02d}:{segundos_restantes:02d}</h1>",
            unsafe_allow_html=True
        )

        if segundos == 0:
            st.session_state.timer_fim = None
            st.success("Período finalizado! Faça uma pausa ou inicie outro ciclo.")
        else:
            st.info("Continue no seu ritmo. Você pode parar quando precisar.")

    else:
        st.info("Escolha um período para começar.")

    st.divider()

    st.subheader("Sugestões para manter o foco")

    st.write("- Escolha uma atividade por vez.")
    st.write("- Reduza as distrações do ambiente.")
    st.write("- Faça pequenas pausas.")
    st.write("- Ajuste o tempo de concentração às suas necessidades.")


# ==========================================
# 6. DICAS PARA ORGANIZAÇÃO
# ==========================================

elif pagina == "Dicas para organização":

    st.header("Dicas para organização")

    st.write(
        "Consulte orientações práticas para ajudar a organizar "
        "suas atividades cotidianas."
    )

    categoria = st.selectbox(
        "Escolha um tema",
        list(DICAS.keys())
    )

    st.subheader(f"Dicas sobre {categoria.lower()}")

    for i, dica in enumerate(DICAS[categoria], start=1):

        with st.container(border=True):
            st.write(f"**Dica {i}**")
            st.write(dica)

    st.divider()

    if st.button("Mostrar uma dica aleatória"):
        categoria_sorteada, dica_sorteada = escolher_dica()

        st.success(f"**{categoria_sorteada}:** {dica_sorteada}")

    st.caption(
        "As dicas são orientações gerais de organização e não "
        "substituem avaliação ou acompanhamento profissional."
    )


# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "Organizador Inteligente para Pessoas com TDAH | "
    "Projeto acadêmico desenvolvido com Python e Streamlit."
)

conexao.close()
