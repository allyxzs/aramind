"""Chamadas à OpenAI usando a Responses API."""
from __future__ import annotations

import json
import re
from typing import Any

from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI, RateLimitError

from .prompts import cards_instructions, quiz_instructions, summary_instructions, tutor_instructions


class AIServiceError(RuntimeError):
    """Erro de API com mensagem apropriada para a interface."""


def make_client(api_key: str) -> OpenAI:
    if not api_key or not api_key.strip():
        raise AIServiceError("Adicione sua chave de API na barra lateral para começar.")
    return OpenAI(api_key=api_key.strip(), timeout=90.0, max_retries=2)


def _ask(api_key: str, model: str, instructions: str, content: str) -> str:
    if not content.strip():
        raise AIServiceError("Inclua um texto ou uma pergunta antes de continuar.")
    try:
        client = make_client(api_key)
        response = client.responses.create(
            model=model,
            instructions=instructions,
            input=content,
            max_output_tokens=4_000,
            store=False,
        )
    except AuthenticationError as exc:
        raise AIServiceError("A API recusou a chave. Confira se ela está correta e ativa.") from exc
    except RateLimitError as exc:
        raise AIServiceError("A API está sem limite disponível no momento. Confira o uso e o faturamento da sua conta.") from exc
    except APIConnectionError as exc:
        raise AIServiceError("Não consegui conectar à API. Verifique sua conexão e tente novamente.") from exc
    except APIStatusError as exc:
        code = getattr(exc, "status_code", "desconhecido")
        raise AIServiceError(f"A API respondeu com um erro ({code}). Tente novamente em instantes.") from exc
    except AIServiceError:
        raise
    except Exception as exc:
        raise AIServiceError("Não consegui concluir este pedido. Confira o modelo configurado e tente novamente.") from exc

    output = (response.output_text or "").strip()
    if not output:
        raise AIServiceError("A resposta veio vazia. Tente reformular o pedido.")
    return output


def summarize(api_key: str, model: str, text: str, length: str, audience: str, focus: str) -> str:
    return _ask(api_key, model, summary_instructions(length, audience, focus), text)


def tutor_reply(api_key: str, model: str, material: str, history: list[dict[str, str]], question: str) -> str:
    turns = history[-8:]
    transcript = "\n\n".join(f"{turn['role'].upper()}: {turn['content']}" for turn in turns)
    content = f"CONVERSA RECENTE:\n{transcript}\n\nNOVA PERGUNTA DO ESTUDANTE:\n{question}" if transcript else question
    return _ask(api_key, model, tutor_instructions(material), content)


def _parse_json_array(raw: str) -> list[dict[str, Any]]:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
    start, end = cleaned.find("["), cleaned.rfind("]")
    if start < 0 or end < start:
        raise AIServiceError("A resposta não veio em um formato que eu consiga montar. Gere novamente.")
    try:
        value = json.loads(cleaned[start : end + 1])
    except json.JSONDecodeError as exc:
        raise AIServiceError("A resposta chegou incompleta. Gere novamente para montar a atividade.") from exc
    if not isinstance(value, list) or not value:
        raise AIServiceError("Não encontrei cartões ou questões para mostrar.")
    return [item for item in value if isinstance(item, dict)]


def create_flashcards(api_key: str, model: str, material: str, amount: int) -> list[dict[str, str]]:
    raw = _ask(api_key, model, cards_instructions(material, amount), "Crie os cartões de revisão pedidos.")
    cards = _parse_json_array(raw)
    result = [{"pergunta": str(item.get("pergunta", "")).strip(), "resposta": str(item.get("resposta", "")).strip()} for item in cards]
    result = [item for item in result if item["pergunta"] and item["resposta"]]
    if not result:
        raise AIServiceError("Não consegui montar cartões com pergunta e resposta. Tente novamente.")
    return result[:amount]


def create_quiz(api_key: str, model: str, material: str, amount: int) -> list[dict[str, Any]]:
    raw = _ask(api_key, model, quiz_instructions(material, amount), "Crie a atividade de múltipla escolha pedida.")
    questions = _parse_json_array(raw)
    cleaned: list[dict[str, Any]] = []
    for item in questions:
        options = item.get("alternativas")
        answer = item.get("correta")
        if not isinstance(options, list) or len(options) != 4 or not isinstance(answer, int) or answer not in range(4):
            continue
        cleaned.append({"pergunta": str(item.get("pergunta", "")), "alternativas": [str(x) for x in options], "correta": answer, "explicacao": str(item.get("explicacao", ""))})
    if not cleaned:
        raise AIServiceError("Não consegui montar questões válidas. Gere novamente.")
    return cleaned[:amount]