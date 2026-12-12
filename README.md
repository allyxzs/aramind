<div align="center">
  <img src="assets/aramind-mark.svg" width="76" alt="Símbolo ARAMind" />
  <h1>ARAMind</h1>
  <p><strong>Estudar com intenção. Entender no seu ritmo.</strong></p>
  <p>Resumos, tutoria contextual e prática de recuperação com Python, Streamlit e a API da OpenAI.</p>
</div>

---

## Uma prévia do espaço

O ARAMind foi desenhado com uma linguagem editorial e tranquila: fundo de papel, verde de folha, acentos terrosos e hierarquia tipográfica clara. A interface evita painéis luminosos e decoração excessiva; o foco fica no material e na leitura.

![Prévia visual da tela de resumo do ARAMind](assets/previews/resumo.png)

| Assistente contextual | Revisão ativa |
| --- | --- |
| ![Prévia visual do assistente de estudos](assets/previews/assistente.png) | ![Prévia visual dos cartões de revisão](assets/previews/revisao.png) |

### Passeio pelas telas

![Passeio animado pelas telas de resumo, tutor e revisão](assets/previews/aramind-tour.gif)

> As imagens e o GIF são prévias visuais estáticas dos componentes do projeto, criadas para apresentar o layout no GitHub. O app em execução é renderizado pelo Streamlit.

## O que o ARAMind faz

### Resumo de textos

- Cole anotações ou importe arquivos **PDF, DOCX, TXT e Markdown**.
- Ajuste a extensão do resumo e o nível de linguagem.
- Peça foco especial em conceitos, causas, exemplos ou relações.
- Veja contagem de palavras, caracteres e tempo de leitura estimado.
- Baixe o resultado em Markdown e leve o material para o tutor.

### Assistente de estudos

- Faça perguntas com ou sem um material de referência.
- Mantenha uma conversa curta com contexto das últimas mensagens.
- Receba explicações em partes, exemplos e checagens de entendimento.
- O tutor sinaliza quando a resposta não aparece no material enviado.

### Revisão ativa

- Gere cartões com pergunta e resposta e revele uma resposta por vez.
- Monte questionários de múltipla escolha a partir do texto.
- Confira respostas, pontuação e explicações depois de responder.

### Histórico de estudo

- Reabra resumos, conversas e atividades recentes.
- Pesquise pelo título, texto de origem ou conteúdo gerado.
- Baixe qualquer resposta como Markdown.
- Apague o histórico local mediante confirmação.

## Privacidade e uso da API

- A chave é lida de `OPENAI_API_KEY`, de `st.secrets` ou informada na barra lateral. A chave digitada fica somente na memória da sessão e **não é gravada no histórico**.
- PDF, DOCX, TXT e Markdown são extraídos no próprio processo do app. O arquivo original não é enviado; o texto extraído só segue para a API quando a pessoa confirma a atividade.
- Antes de cada tarefa com IA, o app pede confirmação de que o texto será enviado à OpenAI.
- O histórico fica em SQLite no perfil local do processo (`~/.aramind/history.sqlite3`). No Streamlit hospedado, isso significa o disco do servidor e pode ser efêmero. Esta versão não oferece login nem separação de dados entre vários usuários; não a exponha publicamente como serviço multiusuário sem adicionar autenticação e armazenamento isolado.
- O ARAMind não envia pedidos para a web, não faz OCR em PDFs digitalizados e não garante a correção de todo conteúdo gerado. Confira conceitos importantes com suas fontes de estudo.

## Requisitos

- Python 3.10 ou superior.
- Uma chave de API da OpenAI com acesso ao modelo configurado.
- Dependências listadas em `requirements.txt`.

## Executar localmente

```bash
git clone https://github.com/allyxzs/aramind.git
cd aramind
python -m venv .venv
```

Ative o ambiente virtual e instale as dependências:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

Configure a chave da API como variável de ambiente (recomendado) ou crie um `.env` local baseado em `.env.example`:

```bash
# Linux / macOS
export OPENAI_API_KEY="sua-chave"

# Windows PowerShell
$env:OPENAI_API_KEY="sua-chave"
```

Também é possível copiar `.env.example` para `.env` e substituir o valor de exemplo pela sua chave. O `.env` está no `.gitignore` e não deve ser enviado ao GitHub.

Inicie a interface:

```bash
streamlit run app.py
```

O modelo padrão pode ser alterado com `OPENAI_MODEL` ou no painel **Conexão com a IA** dentro do app. O uso da API pode gerar cobrança conforme a conta e o modelo escolhidos. As respostas são solicitadas com `store=False`; isso controla o armazenamento dos objetos de resposta da API, mas não substitui a leitura das políticas de dados da OpenAI.

## Gerar as prévias visuais

As imagens do README podem ser recriadas com Pillow:

```bash
python -m pip install -r requirements-dev.txt
python scripts/generate_readme_media.py
```

## Tecnologias

| Parte | Tecnologia |
| --- | --- |
| Interface | Streamlit |
| Geração de texto | SDK oficial Python da OpenAI · Responses API |
| PDFs | PyMuPDF |
| DOCX | python-docx |
| Histórico | SQLite da biblioteca padrão |
| Configuração local | python-dotenv e variáveis de ambiente |

A integração usa `client.responses.create(...)` e lê o texto gerado por `response.output_text`. Consulte a [referência oficial da Responses API em Python](https://developers.openai.com/api/reference/python/resources/responses/methods/create) e a [documentação oficial do SDK](https://developers.openai.com/api/reference/python).

## Estrutura

```text
aramind/
├── app.py                         # Interface Streamlit e fluxos de estudo
├── aramind/
│   ├── ai.py                      # Integração, tratamento de erros e validação
│   ├── documents.py               # Extração de arquivos no servidor local
│   ├── prompts.py                 # Instruções de resumo, tutoria e revisão
│   └── storage.py                 # Histórico SQLite no perfil local
├── assets/
│   ├── aramind-mark.svg           # Símbolo do app
│   └── previews/                  # Prévia visual e GIF para o README
├── .streamlit/config.toml         # Tema e limites do Streamlit
├── .env.example                   # Exemplo de variáveis locais
├── .gitignore
├── requirements.txt                # Dependências da aplicação
├── requirements-dev.txt            # Pillow para recriar as prévias
└── scripts/
    └── generate_readme_media.py    # Gera imagens e GIF do README
```

## Limites do processamento de arquivos

- Cada arquivo pode ter até 25 MB.
- O texto extraído pode ter até 80 mil caracteres por atividade; divida documentos maiores em partes.
- PDF precisa conter texto selecionável. Digitalizações exigem OCR antes de usar no ARAMind.
- Tabelas e quadros complexos podem perder parte da estrutura durante a extração.

## Licença

Ainda não definida.
