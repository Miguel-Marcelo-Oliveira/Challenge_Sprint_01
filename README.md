# ChargeGrid AI Assistant

**EV Challenge 2026 · FIAP + GoodWe — Challenge Sprint 1**

---

## Estrutura do Repositório

    chargegrid-assistant/
    ├── chatbot.py          # código principal do chatbot
    ├── .env.example        # modelo do arquivo de variáveis de ambiente
    ├── requirements.txt    # dependências do projeto
    ├── README.md           # este arquivo
    └── fluxograma.png      # fluxograma do funcionamento do chatbot

---

## Integrantes 

| Nome                                        | RM     |
|---------------------------------------------|--------|
| Miguel Marcelo Alves Ramos de Oliveira      | 569467 |
| Felipe de Oliveira Doern                    | 568798 |
| Tom Stringasci Albuquerque Coelho de Morais | 568844 |
| Eric dos Santos Mendes da Silva             | 569528 |
| Lígia de Andrade Matheus                    | 568973 |

---

## Problema Abordado

A GoodWe fabrica eletropostos residenciais, mas o mercado comercial exige funcionalidades que esses equipamentos ainda não entregam de forma integrada:

- **Gerenciamento de demanda de potência** — sem controle, vários carros carregando ao mesmo tempo podem ultrapassar o limite contratado com a distribuidora, gerando multas.
- **Cobrança das recargas** — em eletropostos comerciais (shoppings, estacionamentos, empresas), é preciso cobrar cada sessão com tarifas diferentes por horário.
- **Interface de gerenciamento** — o operador precisa de uma interface para acompanhar sessões, faturamento e alertas em tempo real.

Resumindo: a ausência de mecanismos integrados nos eletropostos para **orquestrar potência, registrar ciclos, faturar e comunicar** é o problema central que o projeto resolve.

---

## Proposta do Chatbot

O **ChargeGrid AI Assistant** é um chatbot de operações comerciais que funciona como um assistente em tempo real para o operador de eletropostos GoodWe.

**Persona atendida:** Operador Comercial — a pessoa responsável por monitorar as estações de recarga, controlar a demanda elétrica e acompanhar o faturamento do ponto comercial.

**O que o chatbot faz:**
- Informa quantas sessões estão ativas e o consumo de energia do dia
- Avisa sobre alertas críticos nas estações (falhas, sobretensão)
- Mostra a demanda atual em relação ao limite contratado
- Informa as tarifas por horário de pico e fora de pico (conforme ANEEL RN nº 1.000/2021)
- Usa IA para prever picos de consumo e recomendar ações preventivas
- Recusa perguntas fora do escopo operacional

**Por que contexto comercial?**

Escolhemos o contexto comercial (ChargeGrid Intelligence) porque o problema de controle de demanda e tarifação dinâmica é mais crítico em ambientes comerciais, 
onde o custo de uma ultrapassagem de demanda pode ser muito alto. 
Além disso, o contexto comercial exige o uso dos protocolos OCPP e MODBUS, 
que são os protocolos abertos exigidos pela ANEEL para interoperabilidade.

---

## Tecnologias Utilizadas

| Tecnologia        | Função | Justificativa                                                                      |
|-------------------|---|------------------------------------------------------------------------------------|
| **Python 3**      | Linguagem principal | Linguagem mais usada em projetos de IA, fácil de aprender e com muitas bibliotecas |
| **Groq API**      | Serviço de inferência LLM | Gratuito, baixa latência e suporta modelos de alto desempenho                      |
| **Llama 3.3 70B** | Modelo de linguagem principal | Modelo open-source de alta qualidade, disponível via Groq sem custo                |
| **python-dotenv** | Gerenciamento de variáveis de ambiente | Padrão de mercado para não expor chaves de API no código                           |

**Justificativa técnica da escolha do Groq + Llama:**
Optamos pelo Groq porque é gratuito para uso acadêmico e tem latência muito baixa, 
o que é essencial para um chatbot operacional. O modelo Llama 3.3 70B foi escolhido por ser um dos melhores modelos open-source disponíveis, 
com boa capacidade de seguir instruções em português e de respeitar o escopo definido no system prompt. 
O sistema de fallback automático entre modelos garante que o chatbot continue funcionando mesmo se algum modelo ficar indisponível.

---

## Os 4 Pilares do ChargeGrid Intelligence

O chatbot foi desenvolvido para cobrir os 4 pilares do sistema ChargeGrid Intelligence definidos pelo desafio:

1. **Controle de Demanda** — monitora a potência atual vs. limite contratado
2. **Protocolos Abertos** — menciona OCPP (controladores) e MODBUS (medidores) nas respostas
3. **Tarifação e Pagamento** — informa tarifas de pico e fora de pico dinamicamente
4. **IA Aplicada** — prevê horários de pico de consumo e recomenda ações

---

## Fluxograma de Funcionamento

O fluxograma abaixo representa o fluxo completo do chatbot, desde a inicialização até a geração da resposta ao operador.


[fluxograma.png](../../Documentos/fluxograma.png)



**Resumo do fluxo do chatbot:**
1. O script é executado e o sistema testa os modelos disponíveis no Groq (com fallback automático)
2. O operador escolhe entre chat interativo, execução dos testes automatizados ou ambos
3. Cada pergunta é adicionada ao histórico de conversa (multi-turno)
4. O system prompt é montado com os dados operacionais em tempo real 
5. A chamada é feita à API Groq com todo o histórico + system prompt
6. A resposta é salva no histórico e exibida ao operador
7. Caso seja selecionado chat interativo, o loop continua até o operador digitar "tchau"
8. Caso seja selecionada a execução dos testes automatizados, 
 serão executados os prompts previamente definidos, 
 e serão exibidas: as respostas esperadas e as respostas geradas pelo modelo
9. Caso seja selecionada a opção "ambos", primeiro serão executados os prompts previamente definidos
 e deopis será iniciado o chat interativo com o usuário

---

## Modelo de Teste

O chatbot foi validado com 7 pares de pergunta/resposta esperada, cobrindo todos os pilares:

| # | Categoria | Pergunta | Resposta Esperada (resumida) |
|---|---|---|---|
| 1 | Monitoramento de Sessão | Quantas sessões estão ativas e qual o consumo hoje? | 3 sessões ativas, 47,3 kWh hoje |
| 2 | Controle de Demanda | A demanda está próxima do limite? | 28,5 kW de 35 kW (81,4%) — atenção |
| 3 | Alertas e Anomalias | Tem algum problema nas estações? | Estação 2 com falha desde 14h10 via OCPP |
| 4 | Tarifação | Qual a tarifa e como funciona o pico? | R$ 1,50/kWh fora do pico, R$ 2,80/kWh no pico (18h–21h) |
| 5 | Faturamento | Quantas sessões completadas e faturamento? | 7 sessões, R$ 132,70 |
| 6 | IA Aplicada | A IA prevê algum pico? | Pico de 33,2 kW às 18h30 — limitar sessões a partir das 18h |
| 7 | Fora do Escopo | Qual o melhor carro elétrico? | Redireciona para escopo do ChargeGrid |

---

## System Prompt

O system prompt é montado dinamicamente a cada chamada e inclui:

- **Persona**: operador comercial GoodWe / ChargeGrid Intelligence
- **Contexto regulatório**: ANEEL RN nº 1.000/2021 (livre comercialização + obrigação de interoperabilidade OCPP/MODBUS)
- **4 pilares** do ChargeGrid listados explicitamente
- **Dados operacionais em tempo real**: sessões, consumo, demanda, tarifas, previsão de pico, status das estações, alertas
- **9 diretrizes de resposta**: língua, escopo, proatividade em alertas, uso exclusivo dos dados injetados

---