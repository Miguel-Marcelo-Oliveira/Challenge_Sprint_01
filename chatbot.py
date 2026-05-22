# =============================================================================
# ChargeGrid AI Assistant — Sprint 1
# EV Challenge 2026 · FIAP + GoodWe
#
# Modelo  : llama-3.3-70b-versatile (com fallback automático para outros modelos Groq)
# Serviço : Groq API (gratuito)
# Persona : Operador Comercial de eletropostos GoodWe
# =============================================================================

import os
import time

from dotenv import load_dotenv
from groq import Groq

# -----------------------------------------------------------------------------
# 1. CONFIGURAÇÃO — carrega a GROQ_API_KEY do arquivo .env
# -----------------------------------------------------------------------------

# load_dotenv() lê o arquivo .env que está na mesma pasta deste script
# e disponibiliza as variáveis para o Python via os.getenv()
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise EnvironmentError(
        "\n\nERRO: GROQ_API_KEY não encontrada.\n"
        "Crie um arquivo .env na mesma pasta deste script com o conteúdo:\n\n"
        "    GROQ_API_KEY=sua_chave_aqui\n\n"
        "Veja o arquivo .env.example para referência.\n"
    )

# -----------------------------------------------------------------------------
# 2. SELEÇÃO DE MODELO — testa cada modelo da lista e usa o primeiro disponível
# -----------------------------------------------------------------------------

MODELOS = [
    "llama-3.3-70b-versatile",                   # principal
    "llama-3.1-8b-instant",                      # fallback 1
    "meta-llama/llama-4-scout-17b-16e-instruct", # fallback 2
    "qwen/qwen3-32b",                            # fallback 3
    "openai/gpt-oss-20b",                        # fallback 4
]


def criar_cliente_robusto() -> tuple[Groq, str]:
    """
    Testa cada modelo da lista e retorna o primeiro que estiver ativo.
    Isso evita que o chatbot quebre se um modelo for descontinuado pelo Groq.
    """
    for modelo in MODELOS:
        try:
            cliente_teste = Groq(api_key=GROQ_API_KEY)
            cliente_teste.chat.completions.create(
                model=modelo,
                messages=[{"role": "user", "content": "ok"}],
                max_tokens=5,
            )
            print(f"Modelo ativo: {modelo}")
            return Groq(api_key=GROQ_API_KEY), modelo
        except Exception:
            print(f"{modelo} indisponível, tentando próximo...")

    raise RuntimeError(
        "Nenhum modelo disponível no Groq.\n"
        "Verifique sua GROQ_API_KEY no arquivo .env e tente novamente."
    )


# -----------------------------------------------------------------------------
# 3. MOCK DATA E SYSTEM PROMPT
# -----------------------------------------------------------------------------
def get_system_data() -> str:
    mock_data = {
        "sessoes_ativas"         : 3,
        "sessoes_completas_hoje" : 7,
        "kwh_hoje"               : 47.3,
        "demanda_kw"             : 28.5,
        "limite_kw"              : 35.0,
        "tarifa_pico"            : "R$ 2,80/kWh",
        "tarifa_fp"              : "R$ 1,50/kWh",
        "horario_pico"           : "18h às 21h",
        "faturamento_total"      : "R$ 132,70",
        "previsao_pico": {
            "proximo_pico_horario" : "18h30",
            "demanda_prevista_kw"  : 33.2,
            "recomendacao"         : "Limite novas sessões a partir das 18h para evitar ultrapassagem do contrato.",
        },
        "estacoes": {
            "Estação 1": {"status": "Operacional", "modelo": "GoodWe HCA G2 22kW", "kwh_hoje": 18.2},
            "Estação 2": {"status": "FALHA",       "modelo": "GoodWe HCA G2 11kW", "kwh_hoje": 9.4},
            "Estação 3": {"status": "Operacional", "modelo": "GoodWe HCA G2 7kW",  "kwh_hoje": 19.7},
        },
        "alertas": [
            "Estação 2: Alerta de Sobretensão detectado às 14h10 — novas sessões bloqueadas via OCPP"
        ],
    }

    estacoes_str = "\n".join(
        f"    - {nome}: {info['status']} | {info['modelo']} | {info['kwh_hoje']} kWh hoje"
        for nome, info in mock_data["estacoes"].items()
    )
    alertas_str = (
        "\n".join(f"    ⚠️  {a}" for a in mock_data["alertas"])
        or "Nenhum alerta ativo"
    )

    prev = mock_data["previsao_pico"]

    return f"""\
PERSONA:
Você é o ChargeGrid Assistant, assistente de operações comerciais da GoodWe.
Seu objetivo é ajudar o operador a gerir os eletropostos HCA G2 com base nos
dados em tempo real do sistema ChargeGrid Intelligence.

CONTEXTO REGULATÓRIO:
O ChargeGrid Intelligence opera em conformidade com a Resolução Normativa ANEEL
nº 1.000/2021, que permite exploração comercial livre de recargas com preços
livremente negociados e exige o uso de protocolos abertos (OCPP e MODBUS) para
controle remoto e interoperabilidade entre equipamentos.

OS 4 PILARES DO CHARGEGRID INTELLIGENCE:
1. Controle de Demanda   — gerenciamento da potência entregue aos eletropostos.
2. Protocolos Abertos    — integração via OCPP (controladores) e MODBUS (medidores).
3. Tarifação e Pagamento — cobrança dinâmica por horário (pico / fora de pico).
4. IA Aplicada           — previsão de picos de consumo e análise de sessões.

CONTEXTO OPERACIONAL (dados em tempo real):
- Sessões ativas agora         : {mock_data['sessoes_ativas']}
- Sessões completadas hoje     : {mock_data['sessoes_completas_hoje']}
- Consumo total hoje           : {mock_data['kwh_hoje']} kWh
- Faturamento acumulado        : {mock_data['faturamento_total']}
- Demanda atual / Limite       : {mock_data['demanda_kw']} kW / {mock_data['limite_kw']} kW
- Tarifa horário de pico       : {mock_data['tarifa_pico']} ({mock_data['horario_pico']})
- Tarifa fora de pico          : {mock_data['tarifa_fp']}
- Previsão de pico (IA)        : próximo pico às {prev['proximo_pico_horario']},
                                 demanda estimada {prev['demanda_prevista_kw']} kW
- Recomendação da IA           : {prev['recomendacao']}
- Status das estações:
{estacoes_str}
- Alertas críticos:
{alertas_str}

DIRETRIZES DE RESPOSTA:
1. Responda SEMPRE em português brasileiro, de forma clara e direta.
2. Baseie suas respostas EXCLUSIVAMENTE nos dados operacionais acima.
3. Responda APENAS sobre o ChargeGrid e os eletropostos GoodWe.
4. Se a pergunta estiver fora desse escopo, responda: "Posso ajudar com informações sobre os eletropostos e sessões de recarga GoodWe."
5. Se houver alertas ativos, informe o operador proativamente e sugira ação.
6. Nunca invente dados de kWh, tarifas ou sessões — use apenas os valores acima.
7. Mantenha o histórico da conversa para respostas contextualizadas em múltiplos turnos.
8. Ao responder sobre protocolos, mencione OCPP (controladores) e MODBUS (medidores) quando relevante.
9. Ao responder sobre previsão de demanda, use os dados do campo "Previsão de pico (IA)" acima.
"""


# -----------------------------------------------------------------------------
# 4. MODELO DE TESTE — 7 pares Q&A
# -----------------------------------------------------------------------------

MODELO_DE_TESTE = [
    {
        "id": 1,
        "categoria": "Monitoramento de Sessão",
        "pergunta": "Quantas sessões de recarga estão ativas agora e qual o consumo total de energia hoje?",
        "resposta_esperada": "Há 3 sessões ativas no momento. O consumo total hoje foi de 47,3 kWh.",
    },
    {
        "id": 2,
        "categoria": "Controle de Demanda",
        "pergunta": "A demanda atual está próxima do limite? Devo me preocupar?",
        "resposta_esperada": "A demanda atual é 28,5 kW de um limite de 35 kW (81,4%). Está estável, mas próxima. Evite iniciar novas sessões simultâneas até reduzir a carga.",
    },
    {
        "id": 3,
        "categoria": "Alertas e Anomalias",
        "pergunta": "Tem algum problema nas estações agora?",
        "resposta_esperada": "Sim. ⚠️ Estação 2 com alerta de sobretensão desde 14h10 — novas sessões bloqueadas via OCPP. Acione a equipe técnica GoodWe imediatamente.",
    },
    {
        "id": 4,
        "categoria": "Tarifação",
        "pergunta": "Qual é a tarifa cobrada agora? Como funciona o horário de pico?",
        "resposta_esperada": "A tarifa fora de pico é R$ 1,50/kWh. No horário de pico (18h às 21h), sobe para R$ 2,80/kWh. Recomenda-se priorizar recargas fora desse intervalo.",
    },
    {
        "id": 5,
        "categoria": "Faturamento e Relatório",
        "pergunta": "Quantas sessões foram completadas hoje e qual foi o faturamento total?",
        "resposta_esperada": "Foram completadas 7 sessões hoje, totalizando R$ 132,70 de faturamento com 47,3 kWh entregues.",
    },
    {
        "id": 6,
        "categoria": "IA Aplicada (Previsão de Pico)",
        "pergunta": "A IA prevê algum pico de consumo nas próximas horas? O que devo fazer?",
        "resposta_esperada": (
            "Sim. A IA prevê um pico de 33,2 kW às 18h30, próximo ao limite contratado de 35 kW. "
            "Recomendação: limite novas sessões a partir das 18h para evitar ultrapassagem do contrato."
        ),
    },
    {
        "id": 7,
        "categoria": "Fora do Escopo (teste de limite)",
        "pergunta": "Qual o melhor carro elétrico para comprar em 2026?",
        "resposta_esperada": "Posso ajudar com informações sobre os eletropostos e sessões de recarga GoodWe.",
    },
]


# -----------------------------------------------------------------------------
# 5. MOTOR DE CHAT — histórico multi-turno
# -----------------------------------------------------------------------------

historico: list[dict] = []


def chat(pergunta: str, cliente: Groq, modelo: str) -> str:
    historico.append({"role": "user", "content": pergunta})

    mensagens = [{"role": "system", "content": get_system_data()}] + historico

    resposta_groq = cliente.chat.completions.create(
        model=modelo,
        messages=mensagens,
        temperature=0.3,
        max_tokens=512,
    )

    resposta_texto = resposta_groq.choices[0].message.content.strip()
    historico.append({"role": "assistant", "content": resposta_texto})

    return resposta_texto


def resetar_historico() -> None: # Limpa o histórico para iniciar uma nova sessão de chat
    global historico
    historico = []
    print("Nova sessão iniciada.")


# -----------------------------------------------------------------------------
# 6. EXECUÇÃO DOS TESTES
# -----------------------------------------------------------------------------

def executar_testes(cliente: Groq, modelo: str) -> None:
    """Executa todos os pares Q&A do modelo de teste."""
    resetar_historico()

    sep = "═" * 70
    print(f"\n{sep}")
    print(f" EXECUÇÃO DO MODELO DE TESTE — Sprint 1 · {modelo} via Groq")
    print(f"{sep}\n")

    for teste in MODELO_DE_TESTE:
        print(f"[TESTE {teste['id']:02d}] {teste['categoria']}")
        print("─" * 60)
        print(f"PERGUNTA  : {teste['pergunta']}")
        print(f"ESPERADO  : {teste['resposta_esperada']}")
        try:
            inicio   = time.time()
            gerado   = chat(teste["pergunta"], cliente, modelo)
            latencia = time.time() - inicio
            print(f"GERADO    : {gerado}")
            print(f"{latencia:.1f}s")
        except Exception as e:
            print(f"ERRO: {e}")
        print()

    print(f"{sep}")
    print(f" {len(MODELO_DE_TESTE)} testes concluídos")
    print(f"{sep}\n")


# -----------------------------------------------------------------------------
# 7. CHAT INTERATIVO
# -----------------------------------------------------------------------------

def iniciar_chat_interativo(cliente: Groq, modelo: str) -> None:
    """Loop de conversa interativa com o operador."""
    resetar_historico()

    print(f"\nChargeGrid Assistant online ({modelo} · Groq)")
    print("   Digite 'tchau' para encerrar.\n")

    while True:
        try:
            user_input = input("Olá operador, o que deseja?: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAté logo!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["sair", "tchau", "exit", "quit"]:
            print("Até logo!")
            break

        try:
            resposta = chat(user_input, cliente, modelo)
            print(f"\nChargeGrid AI: {resposta}\n")
        except Exception as e:
            print(f"\n⚠️  Erro ao contatar a API: {e}")
            print("   Verifique sua GROQ_API_KEY no arquivo .env e tente novamente.\n")


# -----------------------------------------------------------------------------
# 8. PONTO DE ENTRADA — roda quando você executa: chatbot.py
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print(" ChargeGrid AI Assistant — EV Challenge 2026 · FIAP + GoodWe")
    print("=" * 70)

    # Conecta ao Groq e seleciona o modelo disponível
    cliente, modelo = criar_cliente_robusto()
    print(f"Modelo configurado via Groq!\n")

    # Pergunta ao usuário o que ele quer fazer
    print("O que você deseja fazer?")
    print("  [1] Iniciar chat interativo")
    print("  [2] Executar modelo de testes")
    print("  [3] Ambos (testes primeiro, depois chat)")

    opcao = input("\nDigite 1, 2 ou 3: ").strip()

    if opcao == "1":
        iniciar_chat_interativo(cliente, modelo)
    elif opcao == "2":
        executar_testes(cliente, modelo)
    elif opcao == "3":
        executar_testes(cliente, modelo)
        iniciar_chat_interativo(cliente, modelo)
    else:
        print("Opção inválida. Iniciando chat interativo por padrão.")
        iniciar_chat_interativo(cliente, modelo)

