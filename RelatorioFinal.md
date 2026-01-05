# Relatório de Projeto: Sistema de Monitorização (STAER)

**Unidade Curricular:** Sistemas de Telecomunicações na Aeronautica


---

## 1. Introdução e Objetivos

Este projeto visa o desenvolvimento de uma aplicação web capaz de recolher, processar e visualizar tráfego aéreo em tempo real. O sistema utiliza dados provenientes de um recetor ADS-B (*Automatic Dependent Surveillance–Broadcast*) ou de uma fonte de dados simulada (`dump1090`), armazena o histórico de voos e apresenta uma interface gráfica para monitorização.

Os principais objetivos alcançados foram:
1.  **Recolha de Dados:** Consumo de uma stream JSON externa.
2.  **Persistência:** Armazenamento de telemetria em base de dados relacional.
3.  **Filtragem Inteligente:** Remoção de ruído e "aviões fantasma".
4.  **Visualização:** Dashboard interativo com mapa e tabela em tempo real.
5.  **Responsividade:** Adaptação automática da interface para dispositivos móveis.

---

## 2. Arquitetura do Sistema

O sistema foi desenhado com uma arquitetura modular **Cliente-Servidor**, separando a lógica de recolha de dados da lógica de apresentação.

### 2.1 Componentes Principais
   
* **Camada de Recolha (Fonte de Dados)**: No topo do fluxo, o hardware (SDR/Antena) e o software dump1090 captam os sinais de rádio ADS-B e disponibilizam-nos numa stream contínua em formato JSON. Esta camada é externa à aplicação web.

* **Camada de Backend (Processamento e Persistência)**: Desenvolvida em Python, esta camada divide-se em dois componentes essenciais:

  * **Collector**: Um processo independente que consome a stream JSON a cada segundo e armazena os dados brutos na base de dados SQLite (voos.db).

  * **API Server**: Utilizando a framework Flask, este componente expõe uma API REST. É aqui que reside a inteligência do sistema: antes de enviar os dados ao cliente, a API executa queries SQL com filtros de qualidade para remover ruído (sinais incompletos) e limitar o histórico aos últimos 30 segundos.

* **Camada de Frontend**: O cliente é uma aplicação web responsiva (HTML5/CSS3/JavaScript). O navegador do utilizador faz pedidos periódicos (AJAX Polling) à API do backend. O Gestor de Layout deteta automaticamente o tipo de dispositivo (PC ou Smartphone) e ajusta a disposição dos elementos: o Mapa Leaflet para visualização geoespacial e a Tabela de Dados para análise técnica detalhada.

### 2.2 Diagrama de Arquitetura

![Diagrama da Arquitetura do Sistema](Arquitetura\images\arquitetura.svg)


### 2.3 Diagrama de Casos de Uso (UCD)

O diagrama de casos de uso ilustra as interações funcionais entre os utilizadores (Atores) e o sistema STAER. Identificam-se três atores principais: o **Operador** (utilizador final), o **Hardware de Receção** (Dump1090) e os **Serviços Externos** (FlightAware).

#### Atores e Responsabilidades:
* **Operador:** Visualiza o mapa, consulta a tabela, aplica filtros (Ar/Solo) e acede a detalhes de voo.
* **Recetor (Dump1090):** Fornece o fluxo contínuo de dados brutos JSON.
* **Serviço Externo:** Fornece informação detalhada de rotas quando solicitado via link.

![Diagrama de Casos de Uso](Arquitetura\images\UCD.svg)

**Descrição dos Casos de Uso Principais:**
1.  **Monitorizar Tráfego:** O sistema atualiza automaticamente as posições sem intervenção manual.
2.  **Filtrar Visualização:** O operador pode alternar entre visualizar todos os aviões, apenas os que estão em voo ou apenas os de solo.
3.  **Consultar Detalhes:** Ao clicar numa aeronave, são apresentados dados técnicos (Velocidade, Altitude, Rumo).
4.  **Ver Plano de Voo:** Se o voo tiver um *Callsign*, o sistema permite a navegação externa para consultar a rota.
---

## 3. Decisões Técnicas e Soluções Implementadas

Durante o desenvolvimento, foram identificados vários desafios técnicos relacionados com a natureza do sinal de rádio e a usabilidade da interface.

### 3.1 Tratamento de Ruído e "Aviões Fantasma"
**Problema:** O recetor captava frequentemente sinais Mode-S incompletos (apenas o código ICAO hex), sem Callsign, Altitude ou Velocidade. Estes sinais apareciam na tabela como linhas vazias ou dados corrompidos ("ruído").

**Solução (Filtro de Qualidade):**
Implementou-se um filtro no Backend (`SQL WHERE clause`). O sistema só devolve aeronaves que cumpram **pelo menos um** dos seguintes critérios:
1.  Possuem um **Callsign** válido (ex: "TP123").
2.  Possuem **Altitude** superior a 0.
3.  Estão confirmados como estando no **Solo** (flag `on_ground`).

### 3.2 Aeronaves no Solo vs. Mapa
**Problema:** Aeronaves no solo (`on_ground = true`) muitas vezes desligam o envio de coordenadas GPS precisas, enviando apenas sinais de presença. O sistema tentava desenhá-las no mapa sem coordenadas, gerando erros visuais.

**Solução:**
Separou-se a lógica de visualização:
* **Tabela:** Mostra *todas* as aeronaves captadas (incluindo as que estão no solo sem GPS), com um badge "GND".
* **Mapa:** Desenha *apenas* aeronaves com Latitude e Longitude válidas.

### 3.3 Design Responsive
**Decisão:** O layout foi desenhado para se adaptar ao dispositivo do utilizador, garantindo usabilidade em campo.
* **Desktop:** Layout horizontal (Mapa à esquerda 70%, Tabela à direita 30%).
* **Mobile:** Layout vertical (Mapa no topo 40%, Tabela em baixo 60%), priorizando a lista de dados devido ao ecrã reduzido.

---

## 4. Diagrama de Classes

A base de dados SQLite utiliza uma tabela central `flight_readings` que regista cada "ping" recebido. O modelo foi desenhado para suportar alta frequência de escrita.

![Diagrama de Classes / Modelo de Dados](Arquitetura\images\CD.svg)

---

## 5. Fluxo de Dados e Interação

O diagrama seguinte ilustra como o sistema processa a informação desde o momento em que o browser pede os dados até à visualização final, incluindo a lógica de ligação a serviços externos (FlightAware).

![Diagrama de Sequência](Arquitetura\images\SD.svg)

---

## 6. Funcionalidades da Interface

A interface final (`index.html`) foi desenvolvida com o objetivo de:

1.  **Monitorização em Tempo Real:** Atualização automática a cada 1 segundo.
2.  **Relógio Local:** Indicação precisa da hora do sistema no topo da tabela.
3.  **Filtros Dinâmicos:** Permite ao operador visualizar "Todos", "Apenas em Voo" ou "Apenas no Solo".
4.  **Links Externos:** Ao clicar num avião com Callsign, é gerado um link direto para o *FlightAware* ou *FlightRadar24* para consulta da rota.
5.  **Indicadores Visuais:**
    * Cores distintas para aviões selecionados.
    * Ícones rotativos baseados no `track` (rumo) da aeronave.
    * Badges visuais para aviões no solo (GND).

---

## 7. Conclusão

O projeto **STAER** cumpre todos os requisitos propostos. A transição de um simples mapa para um sistema robusto de monitorização foi conseguida através da implementação de filtros de dados no backend e de uma interface frontend reativa e moderna.

O sistema é capaz de operar de forma contínua, lidando eficazmente com as limitações inerentes aos sinais de rádio ADS-B (atenuação e falta de dados GPS no solo), oferecendo ao utilizador uma imagem fiel e limpa do espaço aéreo.