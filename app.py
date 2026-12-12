from __future__ import annotations

import html
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from aramind.ai import AIServiceError, create_flashcards, create_quiz, summarize, tutor_reply
from aramind.documents import DocumentReadError, extract_text
from aramind.storage import clear_history, initialize, list_entries, save_entry

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
MODEL_DEFAULT = os.getenv("OPENAI_MODEL", "gpt-6.3-astra")
MAX_SOURCE_CHARS = 80_000

st.set_page_config(page_title="ARAMind · estudos com intenção", page_icon="assets/aramind-mark.svg", layout="wide", initial_sidebar_state="expanded")

CUSTOM_CSS = """
<style>
:root{--paper:#f5f3ec;--ink:#282d29;--muted:#727a72;--line:#e2e2d9;--leaf:#526c5a;--leaf-dark:#294237;--clay:#b7775d;--soft:#eeece4;--card:#fffefa}
html,body,[class*="css"]{font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:var(--ink)}
.stApp{background:var(--paper)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#edeae1;border-right:1px solid #deded4}
[data-testid="stSidebar"]>div:first-child{padding-top:1.6rem}
.block-container{max-width:1240px;padding-top:2rem;padding-bottom:4rem}
.brand{display:flex;align-items:center;gap:11px;padding:2px 4px 25px;border-bottom:1px solid #d8d8ce;margin-bottom:19px}
.brand-mark{width:38px;height:38px;border-radius:12px;background:var(--leaf-dark);color:#f5f3ec;display:grid;place-items:center;font-family:'Newsreader',serif;font-size:24px}
.brand-name{font-size:17px;letter-spacing:-.7px;font-weight:700}.brand-caption{font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:#81877e;margin-top:2px}
.kicker{font-size:10px;font-weight:700;letter-spacing:.16em;color:var(--leaf);text-transform:uppercase;margin-bottom:8px}
.hero-title{font-family:Georgia,'Times New Roman',serif;font-size:44px;line-height:1.04;letter-spacing:-1.4px;font-weight:400;margin:0 0 12px;color:#252b26}
.hero-copy{font-size:14px;color:#697169;line-height:1.65;max-width:700px;margin:0 0 24px}
.subhead{font-family:Georgia,'Times New Roman',serif;font-size:26px;font-weight:400;letter-spacing:-.5px;margin:0 0 6px}
.mini-label{font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:#788078;font-weight:700}
.note-card{background:#eeece4;border:1px solid #dfded4;border-radius:12px;padding:15px 17px;font-size:12px;line-height:1.6;color:#59635a}
.source-card{background:#fffefa;border:1px solid #e2e2d9;border-radius:14px;padding:20px 20px 6px}
.metric-card{border-top:1px solid #d9dacf;padding:15px 4px 7px}.metric-number{font-family:Georgia,'Times New Roman',serif;font-size:29px;color:#2a3d32}
.output-card{background:#fffefa;border:1px solid #e1e1d8;border-radius:14px;padding:22px 24px;margin-top:14px}
.output-card h1,.output-card h2,.output-card h3{font-family:Georgia,'Times New Roman',serif;color:#293c32}
.stButton>button,.stDownloadButton>button{border-radius:8px;border:1px solid #cfd4cb;background:#fffefa;color:#39483d;font-weight:600;min-height:42px;transition:background .15s,border-color .15s}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#7c9681;color:#294237;background:#f8f8f1}
.stButton>button[kind="primary"]{background:#294237;border-color:#294237;color:#fffefa}
.stButton>button[kind="primary"]:hover{background:#3c5a49;border-color:#3c5a49;color:#fffefa}
.stTextArea textarea,.stTextInput input,.stSelectbox [data-baseweb="select"]>div,.stNumberInput input{background:#fffefa;border-color:#dcded6;border-radius:8px}
.stTextArea textarea{line-height:1.6}
.stTabs [data-baseweb="tab-list"]{gap:12px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{height:44px;color:#6f786f}
.stTabs [aria-selected="true"]{color:#30483a}
div[data-testid="stExpander"]{border:1px solid var(--line);border-radius:10px;background:#fffefa}
hr{border-color:var(--line)}
[data-testid="stMetric"]{background:#fffefa;border:1px solid var(--line);padding:14px 17px;border-radius:11px}
[data-testid="stMetricLabel"]{color:#6f786f}
[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card);border-color:var(--line);border-radius:14px}
[data-testid="stChatMessage"]{background:#fffefa;border:1px solid var(--line);border-radius:12px}
.study-card{background:#fffefa;border:1px solid #e0e1d9;border-radius:13px;padding:19px 20px;margin:10px 0}
.study-card-question{font-family:Georgia,'Times New Roman',serif;font-size:20px;line-height:1.35;color:#2d4034}
.pill{display:inline-block;border:1px solid #d4d9cf;border-radius:99px;padding:5px 10px;font-size:10px;color:#526352;letter-spacing:.04em;background:#f8f8f1}
@media(max-width:800px){.block-container{padding:1.25rem 1rem 3rem}.hero-title{font-size:36px}.source-card{padding:14px}}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def get_secret(name: str, default: str = "") -> str:
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default


def api_key() -> str:
    return st.session_state.get("aramind_api_key", "") or os.getenv("OPENAI_API_KEY", "") or get_secret("OPENAI_API_KEY")


def active_model() -> str:
    return st.session_state.get("aramind_model", MODEL_DEFAULT).strip() or MODEL_DEFAULT


def init_state() -> None:
    defaults = {
        "page": "Resumo", "source_text": "", "summary_output": "", "summary_source": "",
        "chat_history": [], "flashcards": [], "quiz": [], "quiz_checked": False,
        "quiz_answers": {}, "history_search": "", "source_title": "Material sem título",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "aramind_api_key" not in st.session_state:
        st.session_state.aramind_api_key = os.getenv("OPENAI_API_KEY", "") or get_secret("OPENAI_API_KEY")
    if "aramind_model" not in st.session_state:
        st.session_state.aramind_model = MODEL_DEFAULT
    initialize()


def page_header(kicker: str, title: str, copy: str) -> None:
    st.markdown(f'<div class="kicker">{kicker}</div><h1 class="hero-title">{title}</h1><p class="hero-copy">{copy}</p>', unsafe_allow_html=True)


def require_consent(key: str = "api_consent") -> bool:
    return st.checkbox(
        "Entendo que o texto desta atividade será enviado à API da OpenAI para gerar a resposta.",
        key=key,
        help="O arquivo é extraído pelo processo do app antes da chamada; se o app estiver hospedado, essa extração acontece no servidor. O conteúdo da solicitação é enviado à OpenAI.",
    )


def save_ai_result(kind: str, source: str, output: str, title: str | None = None) -> None:
    name = title or st.session_state.get("source_title", "Material sem título")
    save_entry(kind, name, source, output, active_model())


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown('<div class="brand"><div class="brand-mark">a.</div><div><div class="brand-name">ARAMind</div><div class="brand-caption">estudar com intenção</div></div></div>', unsafe_allow_html=True)
        st.markdown('<div class="mini-label" style="margin:0 0 8px 8px">Seu espaço</div>', unsafe_allow_html=True)
        page = st.radio("Navegação", ["Resumo", "Assistente", "Revisão ativa", "Histórico"], key="page", label_visibility="collapsed", format_func=lambda x: {"Resumo":"▤  Resumir material", "Assistente":"↗  Conversar com o tutor", "Revisão ativa":"✳  Revisar e praticar", "Histórico":"◷  Histórico local"}[x])
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("Conexão com a IA", expanded=not bool(api_key())):
            st.text_input("Chave da API", type="password", placeholder="sk-…", key="aramind_api_key", help="A chave fica apenas na sessão atual do app.")
            st.text_input("Modelo", key="aramind_model", help="Você pode alterar o modelo conforme o acesso da sua conta.")
            if api_key():
                st.caption("Chave presente nesta sessão. Ela não é salva no histórico.")
            else:
                st.caption("Defina OPENAI_API_KEY no ambiente ou informe a chave acima.")
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="note-card"><b>Um espaço para pensar.</b><br>Resumos, perguntas e revisões feitos a partir do material que você escolheu.</div>', unsafe_allow_html=True)
        st.caption("Seus textos e atividades ficam no histórico local deste ambiente.")
    return page


def reset_material_outputs() -> None:
    st.session_state.summary_output = ""
    st.session_state.summary_source = ""
    st.session_state.flashcards = []
    st.session_state.quiz = []
    st.session_state.quiz_answers = {}
    st.session_state.quiz_checked = False
    st.session_state.chat_history = []


def render_summary() -> None:
    page_header("LEITURA E SÍNTESE · 01", "Texto claro, ideias no lugar.", "Traga um capítulo, uma anotação ou aquele texto longo. O ARAMind organiza os pontos principais sem apagar as nuances.")

    with st.expander("Importar um arquivo de estudo", expanded=False):
        uploaded = st.file_uploader("PDF, DOCX, TXT ou Markdown · até 25 MB", type=["pdf", "docx", "txt", "md"], key="study_upload")
        left, right = st.columns([1, 2])
        with left:
            if st.button("Ler arquivo no dispositivo", disabled=uploaded is None, use_container_width=True):
                try:
                    content = extract_text(uploaded.name, uploaded.getvalue())
                    reset_material_outputs()
                    st.session_state.source_text = content
                    st.session_state.source_title = Path(uploaded.name).stem
                    st.success(f"Material carregado: {len(content):,} caracteres.")
                except DocumentReadError as exc:
                    st.error(str(exc))
        with right:
            st.caption("PDFs digitalizados precisam de OCR. O arquivo é lido aqui; somente o texto extraído é enviado à API quando você confirma uma atividade.")

    with st.container(border=True):
        source = st.text_area("Seu material", key="source_text", height=255, max_chars=MAX_SOURCE_CHARS, placeholder="Cole suas anotações, um capítulo ou um texto de aula…", help="O conteúdo é guardado nesta sessão e, quando você autorizar uma atividade, enviado à API configurada.", on_change=reset_material_outputs)
    chars = len(source)
    words = len(source.split())
    reading_minutes = max(1, round(words / 220)) if words else 0
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f'<div class="metric-card"><div class="mini-label">Palavras</div><div class="metric-number">{words:,}</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="metric-card"><div class="mini-label">Caracteres</div><div class="metric-number">{chars:,}</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="metric-card"><div class="mini-label">Tempo de leitura</div><div class="metric-number">{reading_minutes} min</div></div>', unsafe_allow_html=True)
    st.markdown("")
    a, b, c = st.columns([1, 1, 1.5])
    with a: length = st.selectbox("Tamanho do resumo", ["Enxuto · até 1 minuto", "Equilibrado · leitura rápida", "Detalhado · preserve relações"], index=1)
    with b: audience = st.selectbox("Nível de linguagem", ["Direto e acessível", "Ensino médio", "Graduação", "Especializado"], index=0)
    with c: focus = st.text_input("O que merece atenção?", placeholder="Ex.: conceitos, causas e consequências")

    consent = require_consent()
    run = st.button("Organizar minhas ideias", type="primary", icon=":material/auto_awesome:", disabled=not source.strip(), use_container_width=True)
    if run:
        if not api_key():
            st.error("Configure uma chave da API no painel lateral para gerar o resumo.")
        elif not consent:
            st.error("Marque a confirmação acima antes de enviar o texto para a API.")
        else:
            try:
                with st.spinner("Lendo o material e organizando os pontos principais…"):
                    result = summarize(api_key(), active_model(), source, length, audience, focus)
                st.session_state.summary_output = result
                st.session_state.summary_source = source
                st.session_state.source_title = st.session_state.source_title or "Material sem título"
                save_ai_result("Resumo", source, result)
                st.toast("Resumo pronto", icon="✳")
            except AIServiceError as exc:
                st.error(str(exc))

    if st.session_state.summary_output:
        with st.container(border=True):
            out_left, out_right = st.columns([4, 1])
            with out_left:
                st.markdown('<div class="kicker">SÍNTESE DO SEU MATERIAL</div>', unsafe_allow_html=True)
            with out_right:
                st.download_button("Baixar .md", st.session_state.summary_output, file_name="aramind-resumo.md", mime="text/markdown", use_container_width=True)
            st.markdown(st.session_state.summary_output)
        if st.button("Levar este material ao assistente", icon=":material/forum:"):
            st.session_state.page = "Assistente"
            st.session_state.chat_history = []
            st.rerun()


def render_tutor() -> None:
    page_header("TUTORIA EM CONTEXTO · 02", "Pergunte até fazer sentido.", "Converse sobre o material que você trouxe. O tutor explica por partes, usa exemplos e aponta quando uma resposta não está no texto.")
    if st.session_state.source_text.strip():
        st.markdown(f'<span class="pill">Material ativo · {len(st.session_state.source_text.split()):,} palavras</span>', unsafe_allow_html=True)
        with st.expander("Ver material de referência"):
            st.text(st.session_state.source_text[:5000] + ("…" if len(st.session_state.source_text) > 5000 else ""))
    else:
        st.info("Você pode conversar livremente ou carregar um texto na aba Resumo para o tutor usar como referência.")
    for turn in st.session_state.chat_history:
        with st.chat_message(turn["role"]):
            st.markdown(turn["content"])
    consent = require_consent()
    question = st.chat_input("O que ficou confuso? Peça um exemplo, uma comparação…")
    if question:
        if not api_key():
            st.error("Configure uma chave da API no painel lateral.")
        elif not consent:
            st.error("Marque a confirmação acima antes de enviar sua pergunta para a API.")
        else:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            try:
                with st.chat_message("assistant"):
                    with st.spinner("Preparando uma explicação…"):
                        answer = tutor_reply(api_key(), active_model(), st.session_state.source_text, st.session_state.chat_history[:-1], question)
                    st.markdown(answer)
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                save_ai_result("Assistente", st.session_state.source_text or question, answer, title=question[:90])
            except AIServiceError as exc:
                st.error(str(exc))
    if st.session_state.chat_history and st.button("Limpar conversa desta sessão", icon=":material/delete_sweep:"):
        st.session_state.chat_history = []
        st.rerun()


def cards_as_markdown(cards: list[dict[str, str]]) -> str:
    return "\n\n".join(f"### Cartão {index}\n**Pergunta:** {card['pergunta']}\n\n**Resposta:** {card['resposta']}" for index, card in enumerate(cards, 1))


def quiz_as_markdown(questions: list[dict]) -> str:
    return "\n\n".join(f"### {index}. {item['pergunta']}\n" + "\n".join(f"- {letter}. {option}" for letter, option in zip("ABCD", item["alternativas"])) + f"\n\n**Resposta:** {item['alternativas'][item['correta']]}\n\n{item['explicacao']}" for index, item in enumerate(questions, 1))


def render_review() -> None:
    page_header("PRÁTICA DE RECUPERAÇÃO · 03", "Aprender também é lembrar.", "Transforme seu material em perguntas e cartões. Tente responder antes de revelar — esse esforço ajuda a fixar o que você estudou.")
    material = st.session_state.source_text.strip()
    if not material:
        st.warning("Carregue ou cole um texto na aba Resumo para criar uma revisão baseada no seu conteúdo.")
        return
    st.markdown(f'<span class="pill">Material pronto · {len(material.split()):,} palavras</span>', unsafe_allow_html=True)
    cards_tab, quiz_tab = st.tabs(["Cartões de revisão", "Questionário"])
    with cards_tab:
        amount_cards = st.slider("Quantidade de cartões", 3, 12, 6, key="card_amount")
        consent_cards = require_consent("cards_api_consent")
        if st.button("Criar cartões", type="primary", disabled=not bool(material), key="create_cards"):
            if not api_key(): st.error("Configure uma chave da API no painel lateral.")
            elif not consent_cards: st.error("Marque a confirmação antes de enviar o texto para a API.")
            else:
                try:
                    with st.spinner("Separando conceitos que valem a revisão…"):
                        st.session_state.flashcards = create_flashcards(api_key(), active_model(), material, amount_cards)
                    save_ai_result("Cartões de revisão", material, cards_as_markdown(st.session_state.flashcards))
                except AIServiceError as exc: st.error(str(exc))
        for index, card in enumerate(st.session_state.flashcards):
            with st.container(border=True):
                st.markdown(f'<div class="mini-label">CARTÃO {index + 1:02d} · PERGUNTA</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="study-card-question">{html.escape(card["pergunta"])}</div>', unsafe_allow_html=True)
                reveal_key = f"reveal_card_{index}"
                if st.button("Revelar resposta" if not st.session_state.get(reveal_key) else "Ocultar resposta", key=f"toggle_{index}"):
                    st.session_state[reveal_key] = not st.session_state.get(reveal_key, False)
                if st.session_state.get(reveal_key): st.success(card["resposta"])
    with quiz_tab:
        amount_quiz = st.slider("Número de questões", 3, 10, 5, key="quiz_amount")
        consent_quiz = require_consent("quiz_api_consent")
        if st.button("Montar questionário", type="primary", key="create_quiz"):
            if not api_key(): st.error("Configure uma chave da API no painel lateral.")
            elif not consent_quiz: st.error("Marque a confirmação antes de enviar o texto para a API.")
            else:
                try:
                    with st.spinner("Criando questões sobre suas ideias principais…"):
                        st.session_state.quiz = create_quiz(api_key(), active_model(), material, amount_quiz)
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_checked = False
                    save_ai_result("Questionário", material, quiz_as_markdown(st.session_state.quiz))
                except AIServiceError as exc: st.error(str(exc))
        if st.session_state.quiz:
            with st.form("answer_quiz"):
                for index, item in enumerate(st.session_state.quiz):
                    st.markdown(f"**{index + 1}. {item['pergunta']}**")
                    answer = st.radio("Escolha uma alternativa", item["alternativas"], key=f"answer_{index}", index=None, label_visibility="collapsed")
                    st.session_state.quiz_answers[index] = answer
                checked = st.form_submit_button("Conferir respostas", type="primary")
            if checked: st.session_state.quiz_checked = True
            if st.session_state.quiz_checked:
                answered = [i for i, item in enumerate(st.session_state.quiz) if st.session_state.quiz_answers.get(i) is not None]
                score = sum(st.session_state.quiz_answers.get(i) == item["alternativas"][item["correta"]] for i, item in enumerate(st.session_state.quiz))
                st.metric("Seu resultado", f"{score} de {len(st.session_state.quiz)}", help="Revise as explicações abaixo, inclusive as questões que acertou.")
                if len(answered) < len(st.session_state.quiz): st.info(f"Você respondeu {len(answered)} de {len(st.session_state.quiz)} questões.")
                for index, item in enumerate(st.session_state.quiz):
                    correct = item["alternativas"][item["correta"]]
                    selected = st.session_state.quiz_answers.get(index)
                    if selected == correct: st.success(f"{index + 1}. Correto. {item['explicacao']}")
                    elif selected is None: st.info(f"{index + 1}. Resposta: {correct}. {item['explicacao']}")
                    else: st.error(f"{index + 1}. A resposta era: {correct}. {item['explicacao']}")


def render_history() -> None:
    page_header("SEU CAMINHO DE ESTUDO · 04", "Volte ao que já construiu.", "Resumos, conversas e atividades ficam no banco local deste ambiente. Pesquise por tema e reabra uma resposta quando quiser.")
    search = st.text_input("Buscar no histórico", placeholder="Ex.: fotossíntese, revolução industrial…")
    entries = list_entries(search)
    if not entries:
        st.info("Nada salvo por aqui ainda. Quando você gerar um resumo ou uma atividade, ela aparecerá nesta lista.")
        return
    st.caption(f"{len(entries)} registro(s) nesta busca · até 100 mais recentes")
    for item in entries:
        date = item["created_at"]
        heading = f"{item['kind']} · {item['title']}  —  {date}"
        with st.expander(heading):
            st.markdown(item["output"])
            with st.popover("Ver texto de origem"):
                st.text(item["source"][:6000] + ("…" if len(item["source"]) > 6000 else ""))
            st.download_button("Baixar resposta em Markdown", item["output"], file_name=f"aramind-{item['kind'].lower().replace(' ', '-')}.md", mime="text/markdown", key=f"download_{item['id']}")
    st.divider()
    with st.expander("Apagar todo o histórico local"):
        st.warning("Essa ação remove os registros deste banco local e não pode ser desfeita.")
        confirm = st.checkbox("Entendo que não poderei recuperar esses registros.", key="confirm_clear_history")
        if st.button("Apagar histórico", disabled=not confirm, type="secondary"):
            clear_history()
            st.session_state.confirm_clear_history = False
            st.rerun()


init_state()
page = render_sidebar()
if page == "Resumo":
    render_summary()
elif page == "Assistente":
    render_tutor()
elif page == "Revisão ativa":
    render_review()
else:
    render_history()

st.markdown("<br><hr><div style='color:#858b82;font-size:11px'>ARAMind · feito para estudar com mais clareza, uma ideia de cada vez.</div>", unsafe_allow_html=True)