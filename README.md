# Seazone Gap Detector

Dashboard para detecção e análise de gaps de 1-2 noites entre reservas confirmadas, com recomendações de ação baseadas em dados reais de precificação e concorrentes.

**Demo:** https://orphan-dashboard.vercel.app

---

## O que é

"Gaps" (noites órfãs) são períodos de 1 ou 2 noites entre duas reservas confirmadas que ficam vazios no calendário. Esses gaps têm baixa probabilidade de ser reservados com estadia mínima padrão — o dashboard os identifica e sugere ações para maximizar ocupação e receita.

## Guia do Dashboard

### Aba "Ativas — Abr–Jul 2026"

Visão operacional dos gaps que ainda estão em aberto no calendário. Toda a lógica de recomendação é pré-calculada em Python e embarcada no JSON estático.

#### Filtro de período

Dois modos de filtro:

- **Botões de mês (Abr/Mai/Jun/Jul):** Filtro rápido que exibe apenas os gaps com `gap_start` dentro daquele mês calendário. Clicar novamente deseleciona ("Todos").
- **Intervalo personalizado:** Dois inputs de data (`De` / `Até`) que filtram por `gap_start >= from AND gap_start <= to`. Qualquer um dos dois pode ficar vazio (filtra apenas pelo lado preenchido). Ativar o intervalo manual desmarca o botão de mês, e vice-versa.

O contador "X de Y gaps" na barra do filtro atualiza em tempo real.

#### Cards de métricas (Aba Ativas)

Todos os cards refletem **apenas os gaps do período filtrado**, não o total.

| Card | O que mostra | Fonte |
|------|-------------|-------|
| **Gaps no Período** | Contagem de gaps no filtro ativo | Contagem de registros |
| **Receita Potencial** | Soma de `seazone_base_price × gap_nights` para todos os gaps do filtro | `potential_revenue` no JSON |
| **Preço acima do mercado** | Gaps com `price_vs_market = above_p75` (vermelho) + `above_p50` (laranja) | Comparativo Stays×1.19 vs P50 concorrentes |
| **Com dados concorrentes** | Gaps que têm `competitor_p50` não nulo — para esses a recomendação é mais precisa | Cruzamento com Sirius PIC |

> **Receita Potencial** usa o preço base Stays (sem markup Airbnb) multiplicado pelo número de noites. É uma estimativa conservadora do que seria arrecadado se o gap fosse preenchido.

#### Filtro ⭐ Feriados e Eventos

Botão exclusivo em âmbar que, quando ativo, exibe apenas os gaps dentro de uma janela de **±1 dia** em torno dos feriados nacionais de 2026. Gaps em feriados têm alta ocupação regional e devem ser tratados com prioridade máxima.

Feriados cobertos (2026):
`01/01` Confraternização · `16-17/02` Carnaval · `03/04` Paixão de Cristo · `21/04` Tiradentes · `01/05` Dia do Trabalho · `04/06` Corpus Christi · `07/09` Independência · `12/10` Nossa Sra Aparecida · `02/11` Finados · `15/11` Proclamação da República · `20/11` Consciência Negra · `25/12` Natal

Gaps próximos a feriado recebem o badge `⭐` na coluna **Imóvel** da tabela.

#### Distribuição de Ações Recomendadas

Gráfico de barras horizontais com a distribuição das ações primárias. Cada barra é a proporção dos gaps com aquela ação como principal. As situações **não são mutuamente exclusivas** — um mesmo gap pode ter múltiplas ações listadas na linha expandida; a `primary_action` representa a mais urgente.

| Ação | Cor | Critério |
|------|-----|---------|
| **Reduzir estadia mínima** | Roxo | Gap 2n com min_stay=2n sem gapper (ativar 1n dobra as chances) · ou min_stay > gap_nights (reserva impossível) |
| **Revisar Pmin — CS Proprietários** | Vermelho-rosa | Pmin ativo de origem "Proprietario" — contatar CS antes de qualquer ajuste |
| **Ajustar Pmin — RM** | Amarelo | Pmin ativo de origem "RM" com preço acima de P25 — ajustar diretamente no Sapron |
| **Reduzir preço** | Vermelho | Preço Airbnb acima do P25 dos concorrentes — gaps = reservas de baixíssima antecedência, preço competitivo é essencial |
| **Promoções OTA** | Laranja | Early Bird + Última Hora (Airbnb) · Genius + promoções (Booking) — máximo 15% de desconto |
| **Aguardar reserva** | Verde | Gapper ativo e preço dentro do P25 — sistema ok |
| **Sem dados de concorrentes** | Cinza | Sem P25/P50/P75 disponíveis — verificar manualmente no Sapron |

#### Tabela de Gaps Ativos

Tabela paginada (50 linhas/página) com filtro por tipo de ação. Cada linha é clicável para expandir detalhes.

**Filtros:**

| Filtro | O que filtra |
|--------|-------------|
| **⭐ Feriados e eventos** | Apenas gaps dentro de ±1 dia dos feriados nacionais 2026 |
| **Estado** | UF do imóvel (SC, RS, BA, RJ, SP…) |
| **Cidade** | Cidade do imóvel |
| **Categoria** | Categoria curta (ex: `JR-2Q`, `SUP-3Q`, `MASTER-4Q`) |
| **Gap (noites)** | 1 ou 2 noites |
| **Buscar imóvel** | Busca parcial por `id_seazone` |
| **Tipo de ação** | Filtro dentro da própria tabela por `primary_action` |

Todos os filtros são cumulativos. O botão "Limpar" aparece quando qualquer filtro está ativo.

**Colunas:**

| Coluna | O que mostra |
|--------|-------------|
| **Imóvel** | `id_seazone` + badge ⭐ quando próximo a feriado |
| **Cidade · Categoria** | Cidade e badge de categoria curta (ex: `JR-2Q`) |
| **Período do Gap** | `gap_start → gap_end` |
| **Noites** | 1n (roxo) ou 2n (lilás) |
| **Preço Stays** | `seazone_base_price` (antes do markup Airbnb) |
| **vs Mercado** | Posição do preço Airbnb vs P25/P50/P75 dos concorrentes |
| **Gapper** | Se o sistema já reduziu a estadia mínima automaticamente |
| **Ação** | Badge com a `primary_action` do gap |

**Badge "vs Mercado":**

| Badge | Critério | Significado |
|-------|---------|-------------|
| 🔴 `+X% acima P75` | `seazone_airbnb > competitor_p75` | Preço muito acima do mercado — risco de não reservar |
| 🟠 `+X% acima P50` | `seazone_airbnb > competitor_p50` | Preço moderadamente acima — desconto pode ajudar |
| 🟢 `Na mediana` | `p25 < seazone_airbnb ≤ p50` | Preço competitivo — aguardar |
| 🔵 `X% abaixo P25` | `seazone_airbnb ≤ competitor_p25` | Preço abaixo do mercado — não há necessidade de reduzir |
| `—` | Sem dados de concorrentes | Não foi possível comparar |

O `%` exibido é calculado como: `(seazone_airbnb_price - competitor_p50) / competitor_p50 × 100`.

**Badge "Gapper":**

| Badge | Critério |
|-------|---------|
| ✅ `Gapper ativo` (verde esmeralda) | `gapper_status = 1` — Gapper Calendário: sistema detectou e reduziu min_stay automaticamente |
| ✅ `Gapper ativo` (verde teal) | `gapper_status = 2` — Gapper Período: redução por regra de período |
| ⚠️ `Sem gapper` | `gapper_status = 0` — sistema não reduziu a estadia mínima; se min_stay > gap_nights, o gap está bloqueado |

**Linha expandida (clique para abrir):**

Ao clicar numa linha, abre um painel com:

1. **Grade de preços:** Preço base Stays · Preço Airbnb (base × 1.19) · **P25** (azul) · **P50** (verde) · N concorrentes na amostra.

2. **Barra visual de posição de preço:** Representa graficamente onde o preço Airbnb (marcador azul) está em relação ao range P25–P75 dos concorrentes (banda verde). Linha central = P50.
   - Escala dinâmica: `min = min(P25×0.8, airbnb×0.85)` · `max = max(P75×1.2, airbnb×1.15)`

3. **Status da estadia mínima + Pmin:** Lado a lado.
   - **Estadia mínima:** se gapper foi aplicado (origem e valor), se está bloqueando o gap, ou sem informação.
   - **Pmin (preço mínimo / preço especial):**
     - `Pmin: R$350` em âmbar — pmin ativo na data do gap
     - `Pmin: não` — sem pmin para a data
     - Origem `RM` ou `Proprietario` com instrução de ação para cada caso
     - ⚠️ Proprietário: aviso laranja para contatar CS antes de qualquer ajuste
     - Badge `∞ infinito` quando fim do pmin > 2027 (pmin indefinido, geralmente de proprietário insatisfeito)

4. **Ações recomendadas:** Lista completa de todas as ações aplicáveis ao gap, ordenadas por prioridade. As situações são **cumulativas** — um gap pode ter várias ações ao mesmo tempo. Destaque visual por tipo:
   - ⭐ Âmbar — contexto de feriado (prioridade 0, aparece primeiro)
   - 🔴 Rosa escuro — ações de prioridade 1 (bloqueadores críticos)
   - Cinza — contexto (gapper ativo, status de sistema)

---

### Aba "Histórico — Out/2025–Mar/2026"

Visão analítica dos gaps passados, útil para entender padrões e sazonalidade.

#### Filtro de data (Histórico)

Range picker simples (`De` / `Até`) que filtra por `gap_start`. Ao limpar (botão ✕), volta para todos os registros. O filtro de data é aplicado **em cima** dos demais filtros (cidade, OTA, urgência, etc.).

#### Cards de métricas (Histórico)

| Card | O que mostra | Observação |
|------|-------------|------------|
| **Total de Gaps** | Total geral no dataset + contagem do filtro ativo | Mostra "X de Y" quando há filtro |
| **Receita Potencial** | Soma de `night_price × gap_nights` (preço Nekt × noites) | Estimativa se todos os gaps fossem preenchidos |
| **Imóveis Afetados** | Contagem de `listing_id` únicos com pelo menos um gap | — |
| **Gaps Urgentes** | Gaps com `urgency = urgent` (0-3 dias até o gap) | Baseado em `days_until_gap` na data de geração |

**Urgência** é definida em `build_json.py` com base em `days_until_gap` na data de geração do dataset:
```
urgent:  days_until_gap < 3
high:    days_until_gap < 7
medium:  days_until_gap < 14
low:     days_until_gap >= 14
past:    gap_start < data de geração
```

#### Gráfico: Gaps por Mês

Gráfico de barras (Recharts `BarChart`) com eixo X = mês/ano e eixo Y = número de gaps. Mostra a distribuição temporal dos gaps históricos. Útil para identificar sazonalidade — meses com mais gaps podem indicar períodos de alta demanda onde os gaps têm maior custo de oportunidade.

**Dados:** `gaps_by_month.json` — agregação de `COUNT(*)` por `(gap_month, gap_year)` via query Nekt.

#### Gráfico: Gaps por Cidade

Gráfico de barras horizontais com as 10 cidades com mais gaps. Eixo X = número de gaps, eixo Y = cidade.

**Dados:** `gaps_by_city.json` — agregação por `city` (campo extraído de `sapron_public_property_property.region` com `TRIM(element_at(split(region, ','), 1))`). Inclui também `listings_count` e `potential_revenue` por cidade, mas apenas `gap_count` é exibido no gráfico.

#### Gráfico: Gaps por OTA

Gráfico de barras com as OTAs (plataformas) onde os gaps ocorrem. Identifica quais plataformas concentram mais oportunidades perdidas.

**Dados:** `gaps_by_ota.json` — agregação por `ota` (campo `partner.name` da tabela `stays_reservation_detailsf` no Nekt). O campo `partner` é uma struct — acesso correto: `partner.name`.

#### Filtros da Tabela Histórica

| Filtro | Tipo | Fonte |
|--------|------|-------|
| **Cidade** | Dropdown | Valores únicos de `city` em `gaps.json` |
| **OTA** | Dropdown | Valores únicos de `ota` em `gaps.json` |
| **Urgência** | Dropdown | urgent / high / medium / low / past |
| **Noites** | Dropdown | 1 noite / 2 noites |
| **Busca** | Text input | Filtra por `property_code` (id_seazone) — busca parcial case-insensitive |

Todos os filtros são aplicados cumulativamente (AND lógico). A contagem "X de Y" atualiza em tempo real.

#### Tabela Histórica

Tabela paginada com os gaps históricos filtrados. Colunas:

| Coluna | Fonte |
|--------|-------|
| Imóvel | `property_code` (id_seazone) |
| Período | `gap_start → gap_end` |
| Noites | `gap_nights` |
| OTA | `ota` (nome da plataforma) |
| Cidade | `city` |
| Preço/noite | `night_price` (preço da reserva adjacente no Nekt) |
| Receita potencial | `potential_revenue = night_price × gap_nights` |
| Urgência | Badge colorida por `urgency` |
| Ação sugerida | `action_label` (baseado em urgência e OTA) |

---

## Arquitetura

```
hackthon/
├── scripts/                    # Scripts Python para gerar os JSONs
│   ├── generate_data.py        # Documentação das queries SQL Nekt
│   ├── build_json.py           # Gera gaps.json histórico
│   ├── build_enrichment.py     # Gera competitor_prices.json e gapper_status.json
│   ├── build_upcoming_gaps.py  # Gera upcoming_gaps.json (Abril)
│   ├── build_full_upcoming_gaps.py  # Gera upcoming_gaps.json (Abr–Jul) — dados brutos + recomendações iniciais
│   ├── build_metadata.py            # Enriquece com cidade/estado/categoria (listing_category.csv)
│   ├── update_min_prices.py         # Enriquece com preço mínimo (min_prices.csv)
│   └── build_recommendations.py     # Recalcula recomendações finais com toda a lógica (rodar por último)
│
├── *.csv                       # Dados brutos exportados (NÃO commitar — ver .gitignore)
│   ├── gapper_status_raw.csv         # Abril 2026
│   ├── gapper_status_may_jul.csv     # Maio–Julho 2026
│   ├── competitor_prices_raw.csv     # Abril 2026
│   ├── competitor_prices_may_jul.csv # Maio–Julho 2026
│   ├── current_prices_raw.csv        # Abril 2026
│   ├── current_prices_may_jul.csv    # Maio–Julho 2026
│   ├── listing_category.csv          # Categorias GCP
│   └── min_prices.csv                # Preços mínimos (exportar do Sheets diariamente)
│
└── orphan-dashboard/           # Next.js 14 app
    ├── public/data/            # JSONs gerados (servidos estaticamente)
    │   ├── gaps.json           # 5.000 gaps históricos Out–Mar
    │   ├── summary.json        # Métricas agregadas
    │   ├── gaps_by_city.json   # Gaps por cidade
    │   ├── gaps_by_month.json  # Gaps por mês
    │   ├── gaps_by_ota.json    # Gaps por OTA
    │   └── upcoming_gaps.json  # 5.666 gaps Abr–Jul com recomendações
    ├── components/             # React components
    ├── lib/                    # Types e utils
    └── app/                    # Next.js App Router
```

**Padrão:** Sem backend — Python consulta as fontes de dados, gera JSONs estáticos, e o Next.js os serve diretamente do `public/`. Zero infra extra, deploy gratuito na Vercel.

---

## Fontes de Dados

### GCP BigQuery

| Dataset | Tabela | Uso |
|---------|--------|-----|
| `gaps` | `gaps_bi` | Lista de gaps ativos por imóvel/data (Abr–Jul 2026) |
| `infos` | `kpi_min_stay_current` | Status do gapper e estadia mínima aplicada |
| `competitors` | `listing_category` | Categoria do imóvel (Studio, 1Q, etc.) |

**Acesso:** Via MCP `Data_Lake_Airbnb_PRD` com `source='gcp'`.

### Sirius (AWS Athena)

> ⚠️ Bancos Sirius têm sufixos aleatórios. Use `get_tables_context(source='sirius')` para confirmar os nomes.

| Database (prefixo) | Tabela | Uso |
|--------------------|--------|-----|
| `competitorsdata-*` | `competitors_plus` | Lista de concorrentes por imóvel |
| `competitorsdata-*` | `daily_revenue_competitors` | Preços diários dos concorrentes |
| `pricingdata-*` | `last_offered_price` | Preço atual Stays por imóvel/data |
| `saprondata-*` | `listing_otas` | OTAs configuradas por imóvel |

**Sufixos confirmados (verificar se mudaram):**
- `competitorsdata-ytphkan8jhr0`
- `pricingdata-pzprucbusfet`
- `saprondata-9dkamzx2grjg`

### Nekt (AWS Athena)

| Schema | Tabela | Uso |
|--------|--------|-----|
| `nekt_trusted` | `stays_reservation_detailsf` | Reservas Stays (dados históricos) |
| `nekt_trusted` | `sapron_public_property_property` | Mapeamento `stays_listing_id → id_seazone` |
| `nekt_trusted` | `bigquery_competitors_listing_category` | Categoria do imóvel |

**Acesso:** Via MCP `Nekt` com `execute_sql()`.

---

## Queries SQL Principais

### Gaps ativos (GCP)

```sql
-- Gaps de 1-2 noites com status gapper e estadia mínima
SELECT 
  g.id_seazone,
  g.date,
  g.gap,
  k.min_stay,
  COALESCE(k.gapper, 0) as gapper,
  COALESCE(k.origin, '') as origin
FROM gaps.gaps_bi g
LEFT JOIN infos.kpi_min_stay_current k 
  ON g.id_seazone = k.id_seazone AND g.date = k.date
WHERE g.date >= '2026-04-01' AND g.date <= '2026-07-30'
  AND g.gap <= 2
ORDER BY g.date, g.id_seazone
```

**Disponibilidade:** `gaps_bi` cobre Abr–Jul 2026. `kpi_min_stay_current` cobre Abr/2026–Mar/2027.

### Preços dos concorrentes (Sirius)

```sql
-- P25/P50/P75 de concorrentes Airbnb por imóvel por data
SELECT 
  cp.listing as id_seazone,
  drc.date,
  APPROX_PERCENTILE(drc.price, 0.25) as p25,
  APPROX_PERCENTILE(drc.price, 0.50) as p50,
  APPROX_PERCENTILE(drc.price, 0.75) as p75,
  COUNT(DISTINCT drc.airbnb_listing_id) as n_competitors
FROM competitors_plus cp
JOIN daily_revenue_competitors drc ON cp.airbnb_listing_id = drc.airbnb_listing_id
WHERE cp.state = 'current'
  AND drc.date >= DATE '2026-04-01' AND drc.date <= DATE '2026-07-30'
  AND drc.blocked = false
  AND drc.price > 0
GROUP BY cp.listing, drc.date
ORDER BY cp.listing, drc.date
LIMIT 100000
```

**Disponibilidade:** `daily_revenue_competitors` cobre Abr/2026–Fev/2027.

### Preços atuais Stays (Sirius)

```sql
-- Preço base Stays com min_stay=1 por imóvel por data
SELECT id_seazone, date, price as current_price
FROM last_offered_price
WHERE date >= DATE '2026-04-01' AND date <= DATE '2026-07-30'
  AND min_stay = 1
ORDER BY id_seazone, date
LIMIT 100000
```

**Disponibilidade:** `last_offered_price` cobre Abr–Out/2026.

---

## Lógica de Recomendação

### Markup Stays → Airbnb

A partir de 19/12/2025, o Stays aplica markup de **×1.19** no preço base para o Airbnb.

```python
MARKUP_AIRBNB = 1.19
seazone_airbnb_price = base_price * 1.19
```

Histórico: ×1.10 (antes de 22/10/2025) → ×1.17 (22/10–18/12/2025) → ×1.19 (a partir de 19/12/2025)

### Contexto: reservas de baixíssima antecedência

Gaps de 1-2 noites geram reservas com check-in em menos de duas semanas — o que chamamos de **baixíssima antecedência**. Para esse perfil de reserva, o objetivo prioritário é sempre baixar o preço no período do gap para maximizar a ocupação, mesmo que o imóvel esteja com gapper ativo.

### Situações identificadas por gap (cumulativas)

Cada gap pode ter múltiplas situações ao mesmo tempo. O script `build_recommendations.py` avalia todas e gera uma lista de ações ordenadas por prioridade.

#### Situação 1 — Estadia mínima bloqueando o gap

```
Gap 2n + min_stay = 2n + gapper = 0
  → Ativar Gapper ou reduzir min_stay para 1n
  → Justificativa: permitir 1n dobra as chances de reserva no gap

Gap Xn + min_stay > Xn + gapper = 0
  → Reserva impossível — reduzir min_stay para Xn obrigatoriamente
```

**priority = 1** (bloqueador crítico)

#### Situação 2 — Preço mínimo (Pmin) ativo acima de P25

```
Pmin ativo + seazone_airbnb > competitor_p25:
  Origem "Proprietario" → Revisar com CS Proprietários (NÃO ajustar sem contato)
  Origem "RM"           → Reduzir Pmin para ~P25 diretamente no Sapron

Pmin ativo + sem dados de concorrentes:
  Origem "Proprietario" → Sinalizar para CS Proprietários monitorar
```

**priority = 1** quando preço acima de P25 · **priority = 2** quando dentro do mercado

> ⚠️ Pmin de proprietário **nunca** deve ser removido sem que a área de CS Proprietários contate o proprietário primeiro. Um Pmin alto durante um gap é especialmente prejudicial pois reduz ainda mais a chance de reserva de baixíssima antecedência.

> `pmin_infinito = true` quando a data de fim é ≥ 2027 — indica Pmin indefinido, geralmente aplicado por proprietário insatisfeito com a precificação praticada.

#### Situação 3 — Preço acima de P25 dos concorrentes

```
seazone_airbnb > competitor_p25
  → Reduzir preço para ~P25 (referência prioritária)
  → Fallback para P50 quando P25 não disponível
```

**priority = 2**

Referência de preço: **P25** (não mais P50/P75 como antes). Gaps = baixíssima antecedência — o preço precisa estar no quartil inferior do mercado para converter.

#### Situação 4 — Promoções OTA

```
Preço acima de P25: → "Ativar Early Bird + Última Hora (Airbnb) + Genius (Booking)"
                       Preço c/ 15% desconto = seazone_airbnb × 0.85
Preço competitivo:  → "Ativar promoções de visibilidade" (sem desconto agressivo)
```

**priority = 3** — Porcentagem máxima de desconto em qualquer promoção OTA: **15%**

#### Contexto: Feriados nacionais

Gaps dentro de ±1 dia de feriados são marcados com `is_holiday = true` e `holiday_name`. Aparecem com badge ⭐ na tabela e como item de prioridade 0 nas ações expandidas. Datas estratégicas têm alta ocupação regional — ação imediata é essencial.

### `primary_action` — hierarquia de prioridade

Ordem de decisão para o campo `primary_action` (usado no gráfico de distribuição):

```
1. reduce_min_stay  — min_stay bloqueando o gap
2. review_pmin_cs   — pmin de proprietário ativo
3. reduce_pmin_rm   — pmin de RM acima de P25
4. reduce_price     — preço acima de P25
5. ota_discount     — sugerir promoções OTA
6. monitor          — gapper ativo, preço ok
7. check_system     — sem dados de concorrentes
```

O campo `actions[]` contém **todas** as situações identificadas, incluindo contexto de feriado e gapper ativo.

---

## Como Reproduzir

### 1. Pré-requisitos

- Python 3.9+
- Node.js 18+
- Acesso ao Claude Code com MCPs configurados:
  - `Data_Lake_Airbnb_PRD` (Sirius + GCP)
  - `Nekt` (Nekt trusted tables)
- Vercel CLI (`npm i -g vercel`) e autenticado (`vercel login`)

### 2. Exportar dados brutos

Execute as queries SQL acima no Claude Code usando os MCPs, com `output_format='csv_link'`, e baixe os arquivos para a pasta `hackthon/`:

```bash
# Baixar os CSV exports gerados pelos MCPs
curl -L -o gapper_status_raw.csv "<URL_GCP_EXPORT>"
curl -L -o competitor_prices_raw.csv "<URL_SIRIUS_EXPORT>"
curl -L -o current_prices_raw.csv "<URL_SIRIUS_EXPORT>"

# Para dados de Maio–Julho:
curl -L -o gapper_status_may_jul.csv "<URL_GCP_EXPORT>"
curl -L -o competitor_prices_may_jul.csv "<URL_SIRIUS_EXPORT>"
curl -L -o current_prices_may_jul.csv "<URL_SIRIUS_EXPORT>"
```

### 3. Gerar JSONs

```bash
cd hackthon

# 1. Gera upcoming_gaps.json com dados de Abr–Jul 2026
python scripts/build_full_upcoming_gaps.py

# 2. Enriquece com cidade/estado/categoria
python scripts/build_metadata.py

# 3. Enriquece com preço mínimo (requer min_prices.csv exportado do Sheets)
python scripts/update_min_prices.py

# 4. Recalcula recomendações finais com toda a lógica (deve rodar por último)
python scripts/build_recommendations.py

# [Opcional] Gera apenas Abril
python scripts/build_upcoming_gaps.py
```

### 4. Dados históricos (Out/2025–Mar/2026)

Para regenerar os dados históricos (`gaps.json`, `summary.json`, etc.), consulte `scripts/generate_data.py` com as queries SQL via Nekt MCP.

### 5. Deploy

```bash
cd orphan-dashboard
npm install
npm run build

# Deploy para produção
vercel --prod

# Associar ao domínio canônico
vercel alias <deployment-url> orphan-dashboard.vercel.app
```

---

## Configuração Técnica

### Stack
- **Framework:** Next.js 14 (App Router, Static Export)
- **UI:** Tailwind CSS v3 + Lucide React
- **Gráficos:** Recharts
- **Deploy:** Vercel (free tier)

### Tailwind v3 (importante)

O projeto usa Tailwind **v3**, não v4. O `globals.css` usa:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```
Com variáveis HSL para o tema dark:
```css
:root { --background: 0 0% 3.9%; --foreground: 0 0% 98%; /* ... */ }
```

### TypeScript

`tsconfig.json`:
```json
{
  "compilerOptions": {
    "target": "es2015",
    "downlevelIteration": true
  }
}
```
`downlevelIteration: true` é necessário para spread de `Set<string>` no TypeScript.

### Vercel

Projeto linkado como: `tiagoclemente-szs-projects/orphan-dashboard`

---

## Estrutura dos Dados

### `upcoming_gaps.json`

Cada registro representa um gap de 1-2 noites:

```typescript
{
  id: string                    // "{id_seazone}_{gap_start}"
  property_code: string         // id_seazone (ex: "AAF378")
  gap_start: string             // "2026-04-15"
  gap_end: string               // "2026-04-16"
  gap_nights: number            // 1 ou 2
  seazone_base_price: number|null    // Preço base Stays (R$)
  seazone_airbnb_price: number|null  // base × 1.19
  potential_revenue: number          // base × gap_nights
  competitor_p25: number|null   // P25 concorrentes Airbnb
  competitor_p50: number|null   // P50 (mediana)
  competitor_p75: number|null   // P75
  n_competitors: number         // Qtd concorrentes na amostra
  price_vs_market: "above_p75"|"above_p50"|"at_market"|"below_p25"|null
  price_diff_pct: number|null   // % diferença vs P50
  gapper_status: number         // 0=sem gapper, 1=Calendário, 2=Período
  gapper_origin: string         // ex: "Gapper - Calendário"
  min_stay_applied: number|null // Estadia mínima atual
  primary_action: string        // "reduce_price"|"ota_discount"|"monitor"|"check_system"
  action_label: string          // Label resumido da primary_action
  actions: RecommendationAction[] // Todas as ações identificadas, ordenadas por prioridade
  city: string                  // Cidade (de listing_category.csv ou sapron)
  state: string                 // UF (ex: "SC", "RJ")
  category: string              // Categoria completa GCP
  category_short: string        // Ex: "JR-2Q", "SUP-3Q", "MASTER-4Q"
  min_price: number|null        // Preço mínimo ativo para a data do gap (R$)
  min_price_origin: string|null // "RM" ou "Proprietario"
  min_price_infinite: boolean   // true se pmin com fim >= 2027 (pmin indefinido)
  is_holiday: boolean           // true se gap_start está dentro de ±1 dia de feriado nacional
  holiday_name: string|null     // Nome do feriado mais próximo
}

// RecommendationAction
{
  type: string     // "reduce_min_stay" | "review_pmin_cs" | "reduce_pmin_rm" |
                   // "reduce_price" | "ota_discount" | "monitor" | "check_system" |
                   // "holiday_priority" | "gapper_active"
  label: string    // Texto da ação
  detail: string   // Detalhe com valores específicos (preços, percentuais, instruções)
  priority: number // 0=feriado(contexto) · 1=bloqueador crítico · 2=preço · 3=OTA · 4=contexto
}
```

---

## Atualização Diária (Preços Mínimos)

Os preços mínimos mudam diariamente. Para manter o dashboard atualizado:

```bash
# 1. Exportar aba de preços mínimos do Google Sheets como CSV
#    (Arquivo → Fazer download → CSV — selecionar a aba correta antes)
#    Salvar como hackthon/min_prices.csv

# 2. Atualizar preços mínimos e recomendações + deploy
cd hackthon
python scripts/update_min_prices.py
python scripts/build_recommendations.py
cd orphan-dashboard && vercel --prod
```

> **Nota:** `min_prices.csv` não deve ser commitado no repositório (dados sensíveis). Está no `.gitignore`.

---

## Pendências / Próximos Passos

- [x] **Preços mínimos:** Integrados via exportação manual do Google Sheets (`min_prices.csv`). Origem RM vs Proprietário exibida na linha expandida, com aviso para contatar CS quando necessário.
- [ ] **Atualização automática de preços mínimos:** Integrar via rube.app ou similar para eliminar exportação manual diária.
- [ ] **Descontos OTA ativos:** Não há tabela acessível no warehouse com descontos OTA configurados por imóvel (early bird, última hora, Genius). Necessário acesso à API Stays ou integração via planilha.
- [ ] **P10 concorrentes:** Não disponível nos CSVs atuais. Requer re-query do Sirius com `APPROX_PERCENTILE(price, 0.10)`.
- [ ] **Atualização periódica completa:** Considerar GitHub Actions para atualização diária dos dados de concorrentes e gaps.
- [ ] **Mais meses:** `gaps_bi` cobre até Jul/2026. Verificar disponibilidade para Ago–Out/2026.
