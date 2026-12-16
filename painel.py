import ast
import warnings

painel_code = '''import json
import requests
import streamlit as st
import streamlit.components.v1 as components

# 1. CONFIGURAÇÃO DA PÁGINA
st.set_page_config(page_title="Painel Central - Biomassa", page_icon="🔥", layout="wide")

# 2. LIGAÇÃO AO FIREBASE
FIREBASE_URL = "https://caldeiras-99-default-rtdb.europe-west1.firebasedatabase.app"
CAMINHO_FIREBASE = f"{FIREBASE_URL}/painel_biomassa.json"

# ==============================================================================
# FILTRO DE MÁQUINAS OCULTAS (IGNORA ACENTOS E MAIÚSCULAS)
# ==============================================================================
MAQUINAS_OCULTAS = [
    "ROT-PREP", "Rotativa Preparação",
    "ROT-TINT", "Rotativa Tinturaria",
    "ROT-ACAB", "Rotativa Acabamentos", "Rotativa dos Acabamentos",
    "KUST 1", "Kuster 1",
    "KUST 3", "Kuster 3",
    "TERM 3", "Termofixação 3",
    "M.L.6", "ENR 1", "Enrolador 1",
    "ENR 2", "Enrolador 2",
    "ENR-TINT", "Enrolador Tinturaria",
]

TERMOS_OCULTOS = [
    "ROTATIVA",
    "ROT-", "ENR 1", "Enrolador 1",
    "ENR 2", "Enrolador 2",
    "ENR-TINT", "Enrolador Tinturaria",
]

# ==============================================================================
# NOMES COMPLETOS PARA EXIBIÇÃO NO DISPLAY (CÓDIGO DO ZSQL02 -> NOME COMPLETO)
# ==============================================================================
NOMES_COMPLETOS = {
    # Acabamentos
    "RAM 1": "Râmula 1",
    "RAM 2": "Râmula 2",
    "RAM 3": "Râmula 3",
    "RAM 5": "Râmula 5",
    "RAM.5": "Râmula 5",
    "RAM 6": "Râmula 6",
    "RAM.6": "Râmula 6",
    "RAM 7": "Râmula 7",
    "RAM.7": "Râmula 7",
    "SANF 2": "Sanfor 2",
    "SANF 3": "Sanfor 3",
    "CALAND": "Calandra",
    "ESM.6": "Esmeril 6",
    "ESM 6": "Esmeril 6",
    "ESM.7": "Esmeril 7",
    "ESM 7": "Esmeril 7",
    "POLI 2": "Polmerizador 2",
    "BIC 5": "BIC 5",
    "THIES 1": "Thies 1",
    "THIES 2": "Thies 2",

    # Preparação
    "SEC 33": "Secadeira 33",
    "GAS 1": "Gaseadeira 1",
    "GAS 2": "Gaseadeira 2",
    "ENR 1": "Enrolador 1",
    "ENR 2": "Enrolador 2",
    "OPER.EXT": "Operações Externas",
    "LP2I": "LP2I",
    "LP2II": "LP2II",
    "LP3I": "LP3I",
    "LP3II": "LP3II",
    "LP5": "LP5",
    "ROT-PREP": "Rotativa Preparação",

    # Tinturaria
    "ESC 1": "Gigger 1",
    "ESC 2": "Gigger 2",
    "ENR-TINT": "Enrolador Tinturaria",
    "PAD 2": "PAD Steam 2",
    "TERM 3": "Termofixação 3",
    "KUST 1": "Kuster 1",
    "KUST 3": "Kuster 3",
    "M.L.6": "M.L.6",
    "ROT-TINT": "Rotativa Tinturaria",
}

# ==============================================================================
# DEFINIÇÃO DAS 3 COLUNAS DE SETORES (ESQUERDA -> CENTRO -> DIREITA)
# ==============================================================================
ORDEM_SETORES_COLUNAS = ["Preparação", "Acabamentos", "Tinturaria"]

SETORES_MAQUINAS = {
    "Preparação": [
        "LP3I", "LP3II", "LP2I", "LP2II", "LP5",
        "SEC 33", "Secadeira 33",
        "GAS 1", "Gaseadeira 1",
        "GAS 2", "Gaseadeira 2",
        "ENR 1", "Enrolador 1",
        "ENR 2", "Enrolador 2",
        "OPER.EXT", "Operações Externas",
        "ROT-PREP", "Rotativa Preparação",
    ],
    "Acabamentos": [
        "RAM 1", "Râmula 1",
        "RAM 2", "Râmula 2",
        "RAM 3", "Râmula 3",
        "RAM 5", "RAM.5", "Râmula 5",
        "RAM 6", "RAM.6", "Râmula 6",
        "RAM 7", "RAM.7", "Râmula 7",
        "ESM.6", "ESM 6", "Esmeril 6",
        "ESM.7", "ESM 7", "Esmeril 7",
        "BIC 5",
        "POLI 2", "Polmerizador 2",
        "SANF 2", "Sanfor 2",
        "SANF 3", "Sanfor 3",
        "CALAND", "Calandra",
        "THIES 1", "Thies 1",
        "THIES 2", "Thies 2",
    ],
    "Tinturaria": [
        "ESC 1", "Gigger 1",
        "ESC 2", "Gigger 2",
        "ENR-TINT", "Enrolador Tinturaria",
        "M.L.6",
        "PAD 2", "Pad Steam 2",
        "TERM 3", "Termofixação 3",
        "KUST 1", "Kuster 1",
        "KUST 3", "Kuster 3",
        "ROT-TINT", "Rotativa Tinturaria",
    ],
}

# Pesos de Vapor
PESO_VAPOR = {
    "LP5": 5, "Secadeira 33": 5, "SEC 33": 5, "PAD 2": 4,
    "Gigger 1": 4, "ESC 1": 4,
    "Enrolador 1": 1, "ENR 1": 1, "Enrolador 2": 1, "ENR 2": 1,
    "Calandra": 2, "CALAND": 2,
}

# ==============================================================================
# REMOVE MARGENS DO STREAMLIT PARA O PAINEL OCUPAR 100% DO ECRÃ
# ==============================================================================
st.markdown(
    """
    <style>
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        background-color: #0f1117 !important;
    }
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    footer {
        display: none !important;
    }
    .block-container,
    [data-testid="stMainBlockContainer"] {
        padding: 0 !important;
        margin: 0 !important;
        max-width: 100% !important;
        width: 100% !important;
    }
    [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    section[data-testid="stMain"] iframe,
    [data-testid="stElementContainer"] iframe,
    .main iframe {
        width: 100vw !important;
        height: 100vh !important;
        height: 100dvh !important;
        border: none !important;
        display: block !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def carregar_snapshot_inicial():
    """Carrega um snapshot inicial no servidor para abertura instantânea."""
    try:
        resp = requests.get(CAMINHO_FIREBASE, timeout=4)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


CONFIG_FRONTEND = {
    "firebaseUrl": CAMINHO_FIREBASE,
    "pollMs": 2000,
    "maquinasOcultas": MAQUINAS_OCULTAS,
    "termosOcultos": TERMOS_OCULTOS,
    "nomesCompletos": NOMES_COMPLETOS,
    "ordemSetores": ORDEM_SETORES_COLUNAS,
    "setoresMaquinas": SETORES_MAQUINAS,
    "pesoVapor": PESO_VAPOR,
    "initialData": carregar_snapshot_inicial(),
}

HTML_PAINEL = r"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
:root {
    --bg-app: #0f1117;
    --bg-panel: #161a24;
    --bg-panel-alt: #1b202d;
    --border-subtle: rgba(148, 163, 184, 0.20);
    --text-main: #f1f5f9;
    --text-muted: #94a3b8;

    /* Variáveis de densidade (padrão: compacto) */
    --card-min-w: 245px;
    --card-radius: 5px;
    --card-gap: 7px;
    --header-pad: 4px 8px;
    --header-font: 13.5px;
    --pill-font: 9.5px;
    --pill-pad: 1px 6px;
    --body-pad: 5px 8px 6px 8px;
    --tempo-font: 13px;
    --energia-font: 10px;
    --faixa-h: 4px;
}

body.density-normal {
    --card-min-w: 310px;
    --card-gap: 9px;
    --header-pad: 7px 10px;
    --header-font: 15px;
    --pill-font: 10.5px;
    --pill-pad: 2px 8px;
    --body-pad: 8px 11px 9px 11px;
    --tempo-font: 14.5px;
    --energia-font: 11px;
    --faixa-h: 5px;
}

body.density-grande {
    --card-min-w: 430px;
    --card-gap: 11px;
    --header-pad: 9px 12px;
    --header-font: 16.5px;
    --pill-font: 11px;
    --pill-pad: 2px 9px;
    --body-pad: 11px 14px 12px 14px;
    --tempo-font: 16px;
    --energia-font: 12px;
    --faixa-h: 6px;
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

html, body {
    width: 100%;
    height: 100%;
    background: var(--bg-app);
    color: var(--text-main);
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    overflow: hidden;
    user-select: none;
}

#app {
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 100vh;
    height: 100dvh;
    overflow: hidden;
}

/* ==========================================================================
   TOPBAR (CARGA REAL + FILTROS + DENSIDADE + SOM + RESET)
   ========================================================================== */
.topbar {
    flex-shrink: 0;
    background: var(--bg-panel);
    border-bottom: 1px solid var(--border-subtle);
    padding: 6px 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    z-index: 20;
}

.topbar-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
}

.brand-group {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}

.brand-title {
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.2px;
    white-space: nowrap;
}

.stats-group {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}

.stat-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 700;
    background: rgba(70, 130, 180, 0.14);
    border: 1px solid rgba(70, 130, 180, 0.35);
    padding: 3px 9px;
    border-radius: 5px;
    white-space: nowrap;
}

.stat-chip-verde {
    background: rgba(0, 168, 63, 0.18);
    border-color: rgba(0, 168, 63, 0.50);
    color: #00E676;
}

.vapor-bar {
    width: 110px;
    height: 9px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.16);
}

.vapor-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.35s ease, background-color 0.35s ease;
}

.alerta-inline {
    background: rgba(255, 82, 82, 0.22);
    color: #FF8A80;
    border: 1px solid #FF5252;
    padding: 3px 8px;
    border-radius: 5px;
    font-size: 11.5px;
    font-weight: 800;
    animation: pulse-alerta 1.2s ease-in-out infinite;
}

@keyframes pulse-alerta {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.55; }
}

/* Barra de controlos e filtros */
.controls-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    padding-top: 4px;
    border-top: 1px solid rgba(148, 163, 184, 0.12);
}

.control-group {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px;
}

.control-label {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--text-muted);
    margin-right: 2px;
}

.sep-v {
    width: 1px;
    height: 18px;
    background: rgba(148, 163, 184, 0.22);
    margin: 0 4px;
}

.btn-pill {
    appearance: none;
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: #232836;
    color: #cbd5e1;
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.15s, border-color 0.15s, color 0.15s;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    white-space: nowrap;
}

.btn-pill:hover {
    background: #2d374b;
    border-color: #3b82f6;
    color: #ffffff;
}

.btn-pill.active {
    background: #1f538d;
    border-color: #60a5fa;
    color: #ffffff;
}

.btn-pill.sound-on {
    background: rgba(0, 168, 63, 0.25);
    border-color: #00E676;
    color: #00E676;
}

.btn-pill.btn-hidden-count {
    background: rgba(255, 193, 7, 0.18);
    border-color: rgba(255, 193, 7, 0.55);
    color: #FFD54F;
}

.btn-pill.btn-reset:hover {
    background: rgba(239, 68, 68, 0.22);
    border-color: #ef4444;
    color: #fca5a5;
}

/* Popover de máquinas ocultas */
.hidden-menu-wrap {
    position: relative;
}

.hidden-popover {
    position: absolute;
    top: calc(100% + 6px);
    right: 0;
    min-width: 240px;
    max-height: 300px;
    overflow-y: auto;
    background: #1a1f2c;
    border: 1px solid rgba(148, 163, 184, 0.35);
    border-radius: 7px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.55);
    padding: 8px;
    z-index: 100;
    display: none;
}

.hidden-popover.open {
    display: block;
}

.hidden-popover-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    font-weight: 800;
    color: var(--text-muted);
    text-transform: uppercase;
    padding-bottom: 6px;
    margin-bottom: 6px;
    border-bottom: 1px solid var(--border-subtle);
}

.hidden-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    padding: 5px 6px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 600;
}

.hidden-item:hover {
    background: rgba(255, 255, 255, 0.06);
}

/* ==========================================================================
   ÁREA PRINCIPAL: 3 COLUNAS ARRASTÁVEIS COM SCROLL INDEPENDENTE
   ========================================================================== */
.workspace {
    flex: 1;
    min-height: 0;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    padding: 8px 10px 6px 10px;
    gap: 6px;
}

.columns-container {
    flex: 1;
    min-height: 0;
    display: flex;
    align-items: stretch;
    width: 100%;
    overflow: hidden;
}

.sector-col {
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 6px;
    overflow: hidden;
    transition: background 0.15s;
}

.sector-col.minimized {
    flex: 0 0 42px !important;
    width: 42px !important;
    min-width: 42px !important;
    max-width: 42px !important;
    cursor: pointer;
    background: rgba(70, 130, 180, 0.10);
    border-color: rgba(70, 130, 180, 0.35);
    align-items: center;
    padding: 8px 4px;
    gap: 10px;
}

.sector-col.minimized:hover {
    background: rgba(70, 130, 180, 0.20);
}

.sector-min-strip {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    gap: 12px;
    width: 100%;
    height: 100%;
}

.sector-min-title {
    writing-mode: vertical-rl;
    transform: rotate(180deg);
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #5DA9E9;
}

.sector-min-count {
    font-size: 11px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 999px;
    background: rgba(0, 168, 63, 0.22);
    color: #00E676;
    border: 1px solid rgba(0, 168, 63, 0.55);
}

/* Divisória arrastável entre colunas */
.splitter {
    flex: 0 0 10px;
    cursor: col-resize;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    z-index: 10;
    touch-action: none;
}

.splitter::before {
    content: "";
    width: 3px;
    height: 46px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.28);
    transition: background 0.15s, height 0.15s, width 0.15s;
}

.splitter:hover::before,
.splitter.dragging::before {
    background: #3b82f6;
    height: 75%;
    width: 4px;
}

.splitter.disabled {
    flex: 0 0 6px;
    cursor: default;
    pointer-events: none;
}

.splitter.disabled::before {
    display: none;
}

/* Cabeçalho fixo de cada setor */
.sector-header {
    flex-shrink: 0;
    border-top: 3px solid #4682B4;
    background: rgba(70, 130, 180, 0.14);
    padding: 6px 8px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
}

.sector-header.ativo {
    border-top-color: #00A83F;
}

.sector-header-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-bottom: 4px;
}

.sector-nome {
    color: #5DA9E9;
    font-size: 13.5px;
    font-weight: 800;
    letter-spacing: 0.7px;
    text-transform: uppercase;
}

.btn-min-sector {
    appearance: none;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(15, 17, 23, 0.45);
    color: #cbd5e1;
    width: 22px;
    height: 22px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 800;
    line-height: 1;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}

.btn-min-sector:hover {
    background: #1f538d;
    border-color: #60a5fa;
    color: #ffffff;
}

.sector-badges {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
}

.badge {
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    letter-spacing: 0.2px;
    white-space: nowrap;
}

.badge-ligada { background: rgba(0, 168, 63, 0.22); color: #00E676; border: 1px solid rgba(0, 168, 63, 0.55); }
.badge-manut  { background: rgba(255, 234, 0, 0.18); color: #FFEA00; border: 1px solid rgba(255, 234, 0, 0.50); }
.badge-setup  { background: rgba(255, 152, 0, 0.20); color: #FFB74D; border: 1px solid rgba(255, 152, 0, 0.55); }
.badge-parada { background: rgba(150, 150, 150, 0.18); color: #BDBDBD; border: 1px solid rgba(150, 150, 150, 0.40); }
.badge-piscar { background: rgba(255, 215, 0, 0.25); color: #FFD700; border: 1px solid #FFD700; }

/* Corpo rolável independente de cada coluna */
.sector-body {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 8px;
    scrollbar-width: thin;
    scrollbar-color: #3b4252 transparent;
}

.sector-body::-webkit-scrollbar {
    width: 6px;
}

.sector-body::-webkit-scrollbar-thumb {
    background: #3b4252;
    border-radius: 999px;
}

/* Grid fluido: 1 ou 2+ cards lado a lado conforme a largura da coluna e densidade */
.cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, var(--card-min-w)), 1fr));
    gap: var(--card-gap);
    align-items: start;
}

.divisor-coluna {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 10px 0 7px 0;
    color: #9E9E9E;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.7px;
    text-transform: uppercase;
}

.divisor-coluna::before,
.divisor-coluna::after {
    content: "";
    flex: 1;
    border-top: 1px dashed #475569;
}

.vazio-ligada {
    text-align: center;
    font-size: 11.5px;
    color: #94a3b8;
    padding: 8px;
    border: 1px dashed #334155;
    border-radius: 5px;
    margin-bottom: 6px;
}

/* ==========================================================================
   CARDS DE MÁQUINA (ESTILO ZSQL02 + COMPACTO EM 2 LINHAS + EXPANSÃO AO CLICAR)
   ========================================================================== */
@keyframes zsql-blink-header {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.20; }
}

@keyframes zsql-blink-borda {
    0%, 100% { box-shadow: 0 0 0 2px #8c8c8c; }
    50% { box-shadow: 0 0 14px 3px #FFD700; }
}

.zsql-card {
    border: 1px solid #8c8c8c;
    border-radius: var(--card-radius);
    overflow: hidden;
    cursor: pointer;
    transition: transform 0.12s ease, box-shadow 0.15s ease;
    position: relative;
}

.zsql-card:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
}

.zsql-card.pinned {
    outline: 2px solid #38bdf8;
    outline-offset: -1px;
}

.zsql-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    color: #FFFFFF;
    font-weight: 800;
    font-size: var(--header-font);
    padding: var(--header-pad);
    letter-spacing: 0.15px;
}

.zsql-header-name {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    display: flex;
    align-items: center;
    gap: 4px;
}

.zsql-header-pill {
    font-size: var(--pill-font);
    font-weight: 800;
    padding: var(--pill-pad);
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    white-space: nowrap;
    flex-shrink: 0;
}

.hpill-ligada   { background: #00E676; color: #003314; }
.hpill-arranque { background: #FFEA00; color: #004D1A; box-shadow: 0 0 6px rgba(255, 234, 0, 0.75); }
.hpill-parando  { background: #FF5252; color: #FFFFFF; border: 1px solid #FFD700; }
.hpill-parada   { background: rgba(255, 255, 255, 0.22); color: #F0F0F0; }
.hpill-manut    { background: #FFEA00; color: #4D3800; }
.hpill-setup    { background: #FF9800; color: #FFFFFF; }

.zsql-faixa-amarela { height: var(--faixa-h); width: 100%; background: #FFEA00; }
.zsql-faixa-laranja { height: var(--faixa-h); width: 100%; background: #FF9800; }

.zsql-body {
    padding: var(--body-pad);
    color: #0D2359;
}

.zsql-main-line {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
}

.zsql-energia {
    font-size: var(--energia-font);
    font-weight: 800;
    text-transform: uppercase;
    padding: 1px 6px;
    border-radius: 4px;
    background: rgba(13, 35, 89, 0.12);
    white-space: nowrap;
}

.zsql-tempo {
    font-size: var(--tempo-font);
    font-weight: 800;
    color: #1F356B;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
}

.zsql-sub-meta {
    display: none;
    margin-top: 4px;
    font-size: 11px;
    font-weight: 700;
    color: #334155;
    justify-content: space-between;
}

body.density-grande .zsql-sub-meta {
    display: flex;
}

/* Faixa expandida ao clicar no card */
.zsql-details {
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed rgba(13, 35, 89, 0.25);
    display: flex;
    flex-direction: column;
    gap: 5px;
    font-size: 11.5px;
    font-weight: 700;
    color: #1e293b;
}

.zsql-details-info {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;
}

.zsql-details-actions {
    display: flex;
    gap: 6px;
}

.card-action-btn {
    flex: 1;
    appearance: none;
    border: 1px solid rgba(15, 23, 42, 0.28);
    background: rgba(15, 23, 42, 0.10);
    color: #0f172a;
    font-family: inherit;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
    transition: background 0.15s, color 0.15s;
}

.card-action-btn:hover {
    background: #1f538d;
    border-color: #1f538d;
    color: #ffffff;
}

.card-action-btn.pinned-active {
    background: #0284c7;
    border-color: #0369a1;
    color: #ffffff;
}

/* Cores ZSQL02 */
.zsql-verde {
    background: #EAF8FC;
    border: 2px solid #009938;
    box-shadow: 0 2px 8px rgba(0, 153, 56, 0.22);
}
.zsql-verde .zsql-header { background: #007A00; }

.zsql-vermelho {
    background: #D9D9D9;
    opacity: 0.85;
}
.zsql-vermelho .zsql-header { background: #800000; }

.zsql-setup {
    background: #FFF3E0;
    border: 1.5px solid #FF9800;
}
.zsql-setup .zsql-header { background: #800000; }

.zsql-manutencao {
    background: #FFFDE7;
    border: 1.5px solid #E6C200;
}
.zsql-manutencao .zsql-header { background: #800000; }

.piscando {
    opacity: 1 !important;
    animation: zsql-blink-borda 1s linear infinite;
}
.piscando .zsql-header {
    animation: zsql-blink-header 1s linear infinite;
}

/* ==========================================================================
   LISTA ULTRA-COMPACTA E RECOLHÍVEL DE PARADAS FIXAS
   ========================================================================== */
.paradas-box {
    margin-top: 10px;
    border: 1px solid rgba(148, 163, 184, 0.20);
    border-radius: 5px;
    background: rgba(15, 17, 23, 0.45);
    overflow: hidden;
}

.paradas-toggle {
    width: 100%;
    appearance: none;
    border: none;
    background: rgba(128, 0, 0, 0.28);
    color: #e2e8f0;
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 800;
    padding: 6px 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    transition: background 0.15s;
}

.paradas-toggle:hover {
    background: rgba(128, 0, 0, 0.45);
}

.paradas-list {
    display: flex;
    flex-direction: column;
}

.parada-row-wrap {
    border-top: 1px solid rgba(148, 163, 184, 0.12);
    cursor: pointer;
}

.parada-row-wrap.pinned {
    border-left: 3px solid #38bdf8;
    background: rgba(56, 189, 248, 0.08);
}

.parada-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 5px 9px;
    font-size: 12px;
    color: #cbd5e1;
    transition: background 0.12s;
}

.parada-row:hover {
    background: rgba(255, 255, 255, 0.06);
}

.parada-name {
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 6px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.parada-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #b91c1c;
    flex-shrink: 0;
}

.parada-right {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
}

.parada-energia {
    font-size: 9.5px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 3px;
    background: rgba(148, 163, 184, 0.16);
    color: #94a3b8;
    text-transform: uppercase;
}

.parada-tempo {
    font-size: 11.5px;
    font-weight: 700;
    color: #94a3b8;
    font-variant-numeric: tabular-nums;
}

.parada-details {
    padding: 6px 9px 7px 9px;
    background: rgba(0, 0, 0, 0.25);
    border-top: 1px dashed rgba(148, 163, 184, 0.18);
    display: flex;
    flex-direction: column;
    gap: 5px;
    font-size: 11px;
    color: #cbd5e1;
}

.parada-details .card-action-btn {
    border-color: rgba(148, 163, 184, 0.30);
    background: rgba(255, 255, 255, 0.08);
    color: #f1f5f9;
}

.parada-details .card-action-btn:hover {
    background: #1f538d;
    border-color: #60a5fa;
}

/* Secção Outros (se existir máquina não mapeada) */
.outros-bar {
    flex-shrink: 0;
    max-height: 150px;
    overflow-y: auto;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 6px;
    padding: 6px 8px;
    background: rgba(255, 255, 255, 0.02);
}

/* ==========================================================================
   RODAPÉ FIXO (RELÓGIO ZSQL02 + ESTADO DO PULSO)
   ========================================================================== */
.footer-zsql {
    flex-shrink: 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    background: #0B0B0B;
    color: #FFFFFF;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
    border-top: 1px solid #262a34;
}

.footer-left {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    color: #cbd5e1;
}

.footer-right {
    display: flex;
    align-items: center;
    gap: 10px;
}

.led-online {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #9cff9c, #00c800 60%, #006600);
    box-shadow: 0 0 6px #00e600;
    display: inline-block;
}

.led-online.warn {
    background: radial-gradient(circle at 35% 35%, #ffe082, #ff9800 60%, #b26a00);
    box-shadow: 0 0 6px #ff9800;
}

/* Toast de alertas */
.toast {
    position: fixed;
    bottom: 48px;
    right: 16px;
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #38bdf8;
    border-left: 4px solid #00E676;
    border-radius: 6px;
    padding: 9px 13px;
    font-size: 12.5px;
    font-weight: 700;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.5);
    z-index: 200;
    opacity: 0;
    transform: translateY(10px);
    pointer-events: none;
    transition: opacity 0.2s, transform 0.2s;
}

.toast.show {
    opacity: 1;
    transform: translateY(0);
}

.toast.warn {
    border-left-color: #FF5252;
}

/* ==========================================================================
   RESPONSIVO TELEMÓVEL (1 COLUNA, SCROLL NORMAL, SEM DIVISÓRIAS)
   ========================================================================== */
@media (max-width: 820px) {
    #app {
        overflow-y: auto;
        -webkit-overflow-scrolling: touch;
    }

    .topbar {
        position: sticky;
        top: 0;
    }

    .workspace {
        overflow: visible;
        flex: none;
        padding: 8px;
    }

    .columns-container {
        flex-direction: column;
        overflow: visible;
        gap: 10px;
    }

    .sector-col {
        flex: none !important;
        width: 100% !important;
        overflow: visible;
    }

    .sector-col.minimized {
        flex: none !important;
        width: 100% !important;
        min-width: 100% !important;
        max-width: 100% !important;
        flex-direction: row;
        padding: 8px 12px;
    }

    .sector-min-strip {
        flex-direction: row;
        justify-content: space-between;
        height: auto;
    }

    .sector-min-title {
        writing-mode: horizontal-tb;
        transform: none;
    }

    .sector-body {
        overflow: visible;
        flex: none;
    }

    .splitter {
        display: none !important;
    }

    .sep-v {
        display: none;
    }
}
</style>
</head>
<body class="density-compacto">
<div id="app">
    <header class="topbar">
        <div class="topbar-row">
            <div class="brand-group">
                <div class="brand-title">🔥 Central de Comando: Caldeira Biomassa</div>
            </div>
            <div class="stats-group">
                <div class="stat-chip stat-chip-verde" id="stat-ligadas">🟢 Ligadas: -- / --</div>
                <div class="stat-chip" title="Carga real total de vapor da fábrica (ignora filtros visuais)">
                    <span id="stat-vapor-txt">Vapor: 0 Pts</span>
                    <div class="vapor-bar"><div class="vapor-fill" id="stat-vapor-fill" style="width:0%; background:#00E676;"></div></div>
                </div>
                <span class="alerta-inline" id="alerta-vapor" style="display:none;">⚠️ CARGA ALTA — PREPARE A FORNALHA</span>
            </div>
        </div>

        <div class="controls-row">
            <div class="control-group">
                <span class="control-label">Estado:</span>
                <button class="btn-pill" data-filter-estado="todas">Todas</button>
                <button class="btn-pill" data-filter-estado="ligadas">🟢 Só Ligadas</button>
                <button class="btn-pill" data-filter-estado="piscando">🔔 A Piscar</button>
                <button class="btn-pill" data-filter-estado="atencao">🟡 Manut./Setup</button>

                <span class="sep-v"></span>
                <span class="control-label">Energia:</span>
                <button class="btn-pill" data-filter-energia="todas">Todas</button>
                <button class="btn-pill" data-filter-energia="VAPOR">Vapor</button>
                <button class="btn-pill" data-filter-energia="GAS">Gás</button>
                <button class="btn-pill" data-filter-energia="TERMOFLUIDO">Termofluido</button>
            </div>

            <div class="control-group">
                <span class="control-label">Vista:</span>
                <button class="btn-pill" data-density="compacto">Compacto</button>
                <button class="btn-pill" data-density="normal">Normal</button>
                <button class="btn-pill" data-density="grande">Grande</button>

                <span class="sep-v"></span>
                <div class="hidden-menu-wrap" id="hidden-menu-wrap" style="display:none;">
                    <button class="btn-pill btn-hidden-count" id="btn-hidden-menu">👁️ Ocultas (0)</button>
                    <div class="hidden-popover" id="hidden-popover"></div>
                </div>

                <button class="btn-pill" id="btn-sound" title="Ativar/desativar alertas sonoros (Arranque e Vapor > 20 Pts)">🔇 Som OFF</button>
                <button class="btn-pill btn-reset" id="btn-reset" title="Restaurar colunas, densidade e filtros padrão">↺ Resetar layout</button>
            </div>
        </div>
    </header>

    <main class="workspace">
        <div class="columns-container" id="columns-container"></div>
        <div class="outros-bar" id="outros-bar" style="display:none;"></div>
    </main>

    <footer class="footer-zsql">
        <div class="footer-left">
            <span id="footer-sync">ZSQL02 | SINCRONIZAÇÃO: LISBOA</span>
            <span id="footer-pulso">🟢 Último pulso: -- | A piscar: 0</span>
        </div>
        <div class="footer-right">
            <span id="relogio-zsql">--</span>
            <span class="led-online" id="led-online"></span>
        </div>
    </footer>
</div>

<div class="toast" id="toast"></div>

<script>
const CFG = __CONFIG_JSON__;
const STORAGE_KEY = "painel_biomassa_layout_v1";

// ============================================================================
// NORMALIZAÇÃO E MAPAS ESTÁTICOS
// ============================================================================
function normalizarTexto(texto) {
    return String(texto || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .trim()
        .toUpperCase()
        .replace(/\s+/g, " ");
}

function escapeHtml(str) {
    return String(str || "")
        .replace(/&/g, "&" + "amp;")
        .replace(/</g, "&" + "lt;")
        .replace(/>/g, "&" + "gt;")
        .replace(/"/g, "&" + "quot;");
}

const OCULTAS_SET = new Set((CFG.maquinasOcultas || []).map(normalizarTexto));
const TERMOS_OCULTOS = (CFG.termosOcultos || []).map(normalizarTexto).filter(Boolean);

const MAPA_NOMES = {};
Object.entries(CFG.nomesCompletos || {}).forEach(([k, v]) => {
    MAPA_NOMES[normalizarTexto(k)] = v;
});

const MAPA_SETOR = {};
Object.entries(CFG.setoresMaquinas || {}).forEach(([setor, lista]) => {
    lista.forEach(item => {
        MAPA_SETOR[normalizarTexto(item)] = setor;
    });
});

const MAPA_PESO_VAPOR = {};
Object.entries(CFG.pesoVapor || {}).forEach(([k, v]) => {
    MAPA_PESO_VAPOR[normalizarTexto(k)] = v;
});

function obterEstadoBase(m) {
    return normalizarTexto(m.estado_base || "VERMELHO");
}

function obterNomeCompleto(m) {
    const cod = normalizarTexto(m.codigo);
    const maq = normalizarTexto(m.maquina);
    if (MAPA_NOMES[cod]) return MAPA_NOMES[cod];
    if (MAPA_NOMES[maq]) return MAPA_NOMES[maq];
    return String(m.maquina || m.codigo || "--").trim();
}

function obterIdMaquina(m) {
    return normalizarTexto(m.codigo || m.maquina || obterNomeCompleto(m));
}

function deveOcultarCodigo(m) {
    const cod = normalizarTexto(m.codigo);
    const maq = normalizarTexto(m.maquina);
    const comp = normalizarTexto(obterNomeCompleto(m));
    if (OCULTAS_SET.has(cod) || OCULTAS_SET.has(maq) || OCULTAS_SET.has(comp)) {
        return true;
    }
    for (const termo of TERMOS_OCULTOS) {
        if (cod.includes(termo) || maq.includes(termo) || comp.includes(termo)) {
            return true;
        }
    }
    return false;
}

function identificarSetor(m) {
    const cod = normalizarTexto(m.codigo);
    const maq = normalizarTexto(m.maquina);
    const comp = normalizarTexto(obterNomeCompleto(m));
    return MAPA_SETOR[cod] || MAPA_SETOR[maq] || MAPA_SETOR[comp] || "Outros";
}

function obterPesoVapor(m) {
    const candidatos = [obterNomeCompleto(m), m.maquina, m.codigo];
    for (const c of candidatos) {
        const chave = normalizarTexto(c);
        if (chave in MAPA_PESO_VAPOR) return MAPA_PESO_VAPOR[chave];
    }
    return 2;
}

// ============================================================================
// RELÓGIO SINCRONIZADO COM LISBOA / ZSQL02
// ============================================================================
const fmtLisbonParts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Europe/Lisbon",
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
    hourCycle: "h23"
});

function parseLisbonWallToUtcMs(y, mo, d, h, mi, s) {
    const utcGuess = Date.UTC(y, mo - 1, d, h, mi, s);
    const parts = Object.fromEntries(
        fmtLisbonParts.formatToParts(new Date(utcGuess)).map(p => [p.type, p.value])
    );
    const shownAsUtc = Date.UTC(
        Number(parts.year), Number(parts.month) - 1, Number(parts.day),
        Number(parts.hour), Number(parts.minute), Number(parts.second)
    );
    return utcGuess - (shownAsUtc - utcGuess);
}

function parseInicioMs(inicioStr) {
    const s = String(inicioStr || "").trim();
    let m = s.match(/^(\d{2})\/(\d{2})\/(\d{4})\s+(\d{2}):(\d{2}):(\d{2})$/);
    if (m) {
        return parseLisbonWallToUtcMs(
            Number(m[3]), Number(m[2]), Number(m[1]),
            Number(m[4]), Number(m[5]), Number(m[6])
        );
    }
    m = s.match(/^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2}):(\d{2})$/);
    if (m) {
        return parseLisbonWallToUtcMs(
            Number(m[1]), Number(m[2]), Number(m[3]),
            Number(m[4]), Number(m[5]), Number(m[6])
        );
    }
    return null;
}

function formatInicioCurto(inicioStr) {
    const s = String(inicioStr || "").trim();
    let m = s.match(/^(\d{2})\/(\d{2})\/(\d{4})\s+(\d{2}):(\d{2})/);
    if (m) return `${m[3]}-${m[2]}-${m[1]} ${m[4]}:${m[5]}`;
    m = s.match(/^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})/);
    if (m) return `${m[1]}-${m[2]}-${m[3]} ${m[4]}:${m[5]}`;
    return "--";
}

function calcularOffsetZsqlMs(dados) {
    try {
        const rel = dados && dados.relogio_zsql;
        const fbTs = dados && dados.firebase_ts;
        if (rel && typeof fbTs === "number") {
            const m = String(rel).match(/^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2}):(\d{2})$/);
            if (m) {
                const zsqlUtc = parseLisbonWallToUtcMs(
                    Number(m[1]), Number(m[2]), Number(m[3]),
                    Number(m[4]), Number(m[5]), Number(m[6])
                );
                return zsqlUtc - fbTs;
            }
        }
    } catch (_) {}
    return 0;
}

function formatDuracao(totalSeg) {
    const seg = Math.max(0, Math.floor(totalSeg));
    const dias = Math.floor(seg / 86400);
    const restoDia = seg % 86400;
    const horas = Math.floor(restoDia / 3600);
    const minutos = Math.floor((restoDia % 3600) / 60);
    const segundos = restoDia % 60;
    const hh = String(horas).padStart(2, "0");
    const mm = String(minutos).padStart(2, "0");
    const ss = String(segundos).padStart(2, "0");
    return dias > 0 ? `${dias}d ${hh}h ${mm}m ${ss}s` : `${hh}h ${mm}m ${ss}s`;
}

// ============================================================================
// ESTADO PERSISTENTE (localStorage) + ESTADO DE SESSÃO
// ============================================================================
function estadoPadrao() {
    const paradasOpen = {};
    const minimizedSectors = {};
    CFG.ordemSetores.forEach(s => {
        paradasOpen[s] = false;
        minimizedSectors[s] = false;
    });
    return {
        colWidths: [33.33, 33.34, 33.33],
        density: "compacto",
        filterEstado: "todas",
        filterEnergia: "todas",
        pinned: [],
        hiddenUI: [],
        minimizedSectors,
        paradasOpen
    };
}

function carregarEstadoUI() {
    const base = estadoPadrao();
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return base;
        const saved = JSON.parse(raw);
        if (Array.isArray(saved.colWidths) && saved.colWidths.length === CFG.ordemSetores.length) {
            base.colWidths = saved.colWidths.map(Number);
        }
        if (["compacto", "normal", "grande"].includes(saved.density)) base.density = saved.density;
        if (["todas", "ligadas", "piscando", "atencao"].includes(saved.filterEstado)) base.filterEstado = saved.filterEstado;
        if (["todas", "VAPOR", "GAS", "TERMOFLUIDO"].includes(saved.filterEnergia)) base.filterEnergia = saved.filterEnergia;
        if (Array.isArray(saved.pinned)) base.pinned = saved.pinned;
        if (Array.isArray(saved.hiddenUI)) base.hiddenUI = saved.hiddenUI;
        if (saved.minimizedSectors && typeof saved.minimizedSectors === "object") {
            base.minimizedSectors = { ...base.minimizedSectors, ...saved.minimizedSectors };
        }
        if (saved.paradasOpen && typeof saved.paradasOpen === "object") {
            base.paradasOpen = { ...base.paradasOpen, ...saved.paradasOpen };
        }
    } catch (_) {}
    return base;
}

let uiState = carregarEstadoUI();
let expandedCardId = null;
let soundEnabled = false; // Sempre começa em Mudo (🔇)
let audioCtx = null;
let latestData = CFG.initialData || null;
let offsetZsqlMs = calcularOffsetZsqlMs(latestData);
let lastPayloadHash = "";
let prevBlinkingGreen = new Set();
let prevCargaAlta = false;
let lastCargaAlertTime = 0;
let firstPollProcessed = false;
let toastTimer = null;

function salvarEstadoUI() {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(uiState));
    } catch (_) {}
}

// ============================================================================
// ALERTAS SONOROS (WEB AUDIO API — ZERO FICHEIROS EXTERNOS)
// ============================================================================
function garantirAudioCtx() {
    if (!audioCtx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === "suspended") {
        audioCtx.resume();
    }
}

function tocarTom(freq, inicioOffset, duracao, tipo = "sine", volume = 0.14) {
    if (!audioCtx) return;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = tipo;
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime + inicioOffset);
    gain.gain.setValueAtTime(0.0001, audioCtx.currentTime + inicioOffset);
    gain.gain.exponentialRampToValueAtTime(volume, audioCtx.currentTime + inicioOffset + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + inicioOffset + duracao);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(audioCtx.currentTime + inicioOffset);
    osc.stop(audioCtx.currentTime + inicioOffset + duracao + 0.02);
}

function tocarSomArranque() {
    if (!soundEnabled) return;
    garantirAudioCtx();
    tocarTom(660, 0.00, 0.14, "triangle", 0.15);
    tocarTom(880, 0.16, 0.22, "triangle", 0.16);
}

function tocarSomCargaAlta() {
    if (!soundEnabled) return;
    garantirAudioCtx();
    tocarTom(520, 0.00, 0.14, "sawtooth", 0.12);
    tocarTom(520, 0.20, 0.14, "sawtooth", 0.12);
    tocarTom(740, 0.40, 0.24, "sawtooth", 0.14);
}

function mostrarToast(msg, isWarn = false) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.className = "toast show" + (isWarn ? " warn" : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
        el.classList.remove("show");
    }, 4500);
}

// ============================================================================
// ORDENAÇÃO E FILTRAGEM
// ============================================================================
function compararMaquinas(a, b) {
    const pinA = uiState.pinned.includes(obterIdMaquina(a)) ? 0 : 1;
    const pinB = uiState.pinned.includes(obterIdMaquina(b)) ? 0 : 1;
    if (pinA !== pinB) return pinA - pinB;

    const mapaPrio = {
        "VERDE": 0,
        "AMARELO_MANUTENCAO": 1,
        "AMARELO_SETUP": 2,
        "VERMELHO": 3
    };
    const pA = mapaPrio[obterEstadoBase(a)] ?? 2;
    const pB = mapaPrio[obterEstadoBase(b)] ?? 2;
    if (pA !== pB) return pA - pB;

    const piscA = a.piscando ? 0 : 1;
    const piscB = b.piscando ? 0 : 1;
    if (piscA !== piscB) return piscA - piscB;

    return obterNomeCompleto(a).localeCompare(obterNomeCompleto(b), "pt", { numeric: true, sensitivity: "base" });
}

function passaNosFiltros(m) {
    const id = obterIdMaquina(m);
    if (uiState.hiddenUI.includes(id)) return false;

    const estado = obterEstadoBase(m);
    if (uiState.filterEstado === "ligadas" && estado !== "VERDE") return false;
    if (uiState.filterEstado === "piscando" && !m.piscando) return false;
    if (uiState.filterEstado === "atencao" && estado !== "AMARELO_MANUTENCAO" && estado !== "AMARELO_SETUP") return false;

    if (uiState.filterEnergia !== "todas") {
        const en = normalizarTexto(m.energia || "VAPOR");
        if (en !== uiState.filterEnergia) return false;
    }

    return true;
}

// ============================================================================
// RENDERIZAÇÃO DE CARDS E PARADAS
// ============================================================================
function montarDetalhesHtml(m, isPinned, inicioStr, energia, pesoVapor) {
    const id = obterIdMaquina(m);
    const dataCurta = formatInicioCurto(inicioStr);
    const isVapor = normalizarTexto(energia) === "VAPOR";
    const pesoTxt = isVapor ? `Vapor: ${pesoVapor} Pts` : "Sem consumo de vapor";
    return `
        <div class="zsql-details" onclick="event.stopPropagation()">
            <div class="zsql-details-info">
                <span>📅 ${escapeHtml(dataCurta)}</span>
                <span>🔥 ${escapeHtml(pesoTxt)}</span>
            </div>
            <div class="zsql-details-actions">
                <button class="card-action-btn ${isPinned ? "pinned-active" : ""}" data-action="pin" data-id="${escapeHtml(id)}">
                    ${isPinned ? "📌 Fixada" : "📌 Fixar"}
                </button>
                <button class="card-action-btn" data-action="hide" data-id="${escapeHtml(id)}">
                    👁️ Ocultar
                </button>
            </div>
        </div>
    `;
}

function montarCardHtml(m, agoraUtcMs) {
    const id = obterIdMaquina(m);
    const nome = obterNomeCompleto(m);
    const estado = obterEstadoBase(m);
    const piscando = Boolean(m.piscando);
    const energia = m.energia || "VAPOR";
    const inicioStr = m.inicio || "";
    const inicioMs = parseInicioMs(inicioStr);
    const tempoStr = inicioMs !== null ? formatDuracao((agoraUtcMs - inicioMs) / 1000) : "Desconhecido";
    const dataCurta = formatInicioCurto(inicioStr);
    const peso = obterPesoVapor(m);
    const isPinned = uiState.pinned.includes(id);
    const isExpanded = expandedCardId === id;

    let classeCor = "zsql-setup";
    let faixaHtml = '<div class="zsql-faixa-laranja"></div>';
    let pillHtml = '<span class="zsql-header-pill hpill-setup">Setup</span>';

    if (estado === "VERDE") {
        classeCor = "zsql-verde";
        faixaHtml = "";
        pillHtml = piscando
            ? '<span class="zsql-header-pill hpill-arranque">▲ Arranque</span>'
            : '<span class="zsql-header-pill hpill-ligada">● Ligada</span>';
    } else if (estado === "VERMELHO") {
        classeCor = "zsql-vermelho";
        faixaHtml = "";
        pillHtml = piscando
            ? '<span class="zsql-header-pill hpill-parando">▼ Parando</span>'
            : '<span class="zsql-header-pill hpill-parada">Parada</span>';
    } else if (estado === "AMARELO_MANUTENCAO") {
        classeCor = "zsql-manutencao";
        faixaHtml = '<div class="zsql-faixa-amarela"></div>';
        pillHtml = '<span class="zsql-header-pill hpill-manut">Manutenção</span>';
    }

    const tooltip = `${nome} | Início: ${dataCurta} | Energia: ${energia}` +
        (normalizarTexto(energia) === "VAPOR" ? ` | Peso Vapor: ${peso} Pts` : "");

    return `
        <div class="zsql-card ${classeCor} ${piscando ? "piscando" : ""} ${isPinned ? "pinned" : ""}"
             data-card-id="${escapeHtml(id)}" title="${escapeHtml(tooltip)}">
            <div class="zsql-header">
                <span class="zsql-header-name">${isPinned ? "📌 " : ""}${escapeHtml(nome)}</span>
                ${pillHtml}
            </div>
            ${faixaHtml}
            <div class="zsql-body">
                <div class="zsql-main-line">
                    <span class="zsql-energia">${escapeHtml(energia)}</span>
                    <span class="zsql-tempo" data-timer-ms="${inicioMs !== null ? inicioMs : ""}">⏱️ ${tempoStr}</span>
                </div>
                <div class="zsql-sub-meta">
                    <span>📅 ${escapeHtml(dataCurta)}</span>
                    <span>${normalizarTexto(energia) === "VAPOR" ? `🔥 ${peso} Pts` : ""}</span>
                </div>
                ${isExpanded ? montarDetalhesHtml(m, isPinned, inicioStr, energia, peso) : ""}
            </div>
        </div>
    `;
}

function montarLinhaParadaHtml(m, agoraUtcMs) {
    const id = obterIdMaquina(m);
    const nome = obterNomeCompleto(m);
    const energia = m.energia || "VAPOR";
    const inicioStr = m.inicio || "";
    const inicioMs = parseInicioMs(inicioStr);
    const tempoStr = inicioMs !== null ? formatDuracao((agoraUtcMs - inicioMs) / 1000) : "--";
    const dataCurta = formatInicioCurto(inicioStr);
    const peso = obterPesoVapor(m);
    const isPinned = uiState.pinned.includes(id);
    const isExpanded = expandedCardId === id;

    const tooltip = `${nome} (Parada) | Desde: ${dataCurta} | Energia: ${energia}` +
        (normalizarTexto(energia) === "VAPOR" ? ` | Peso Vapor: ${peso} Pts` : "");

    const detalhes = isExpanded ? `
        <div class="parada-details" onclick="event.stopPropagation()">
            <div class="zsql-details-info">
                <span>📅 Desde: ${escapeHtml(dataCurta)}</span>
                <span>🔥 ${normalizarTexto(energia) === "VAPOR" ? `Vapor: ${peso} Pts` : "Sem consumo de vapor"}</span>
            </div>
            <div class="zsql-details-actions">
                <button class="card-action-btn ${isPinned ? "pinned-active" : ""}" data-action="pin" data-id="${escapeHtml(id)}">
                    ${isPinned ? "📌 Fixada" : "📌 Fixar"}
                </button>
                <button class="card-action-btn" data-action="hide" data-id="${escapeHtml(id)}">
                    👁️ Ocultar
                </button>
            </div>
        </div>
    ` : "";

    return `
        <div class="parada-row-wrap ${isPinned ? "pinned" : ""}" data-card-id="${escapeHtml(id)}" title="${escapeHtml(tooltip)}">
            <div class="parada-row">
                <span class="parada-name">
                    <span class="parada-dot"></span>
                    ${isPinned ? "📌 " : ""}${escapeHtml(nome)}
                </span>
                <span class="parada-right">
                    <span class="parada-energia">${escapeHtml(energia)}</span>
                    <span class="parada-tempo" data-timer-ms="${inicioMs !== null ? inicioMs : ""}" data-timer-plain="1">${tempoStr}</span>
                </span>
            </div>
            ${detalhes}
        </div>
    `;
}

// ============================================================================
// RENDERIZAÇÃO GERAL DO PAINEL (COM PRESERVAÇÃO DE SCROLL)
// ============================================================================
function aplicarEstiloBotoes() {
    document.body.className = `density-${uiState.density}`;

    document.querySelectorAll("[data-filter-estado]").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.filterEstado === uiState.filterEstado);
    });
    document.querySelectorAll("[data-filter-energia]").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.filterEnergia === uiState.filterEnergia);
    });
    document.querySelectorAll("[data-density]").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.density === uiState.density);
    });

    const btnSound = document.getElementById("btn-sound");
    btnSound.textContent = soundEnabled ? "🔊 Som ON" : "🔇 Som OFF";
    btnSound.classList.toggle("sound-on", soundEnabled);
}

function atualizarMenuOcultas(todasMaquinas) {
    const wrap = document.getElementById("hidden-menu-wrap");
    const btn = document.getElementById("btn-hidden-menu");
    const pop = document.getElementById("hidden-popover");

    const mapNomes = {};
    todasMaquinas.forEach(m => { mapNomes[obterIdMaquina(m)] = obterNomeCompleto(m); });

    const listaOcultas = uiState.hiddenUI.filter(id => id in mapNomes);
    if (listaOcultas.length === 0) {
        wrap.style.display = "none";
        pop.classList.remove("open");
        return;
    }

    wrap.style.display = "block";
    btn.textContent = `👁️ Ocultas (${listaOcultas.length})`;

    pop.innerHTML = `
        <div class="hidden-popover-header">
            <span>Ocultas no ecrã</span>
            <button class="btn-pill" id="btn-restore-all" style="padding:1px 6px; font-size:10.5px;">Restaurar todas</button>
        </div>
        ${listaOcultas.map(id => `
            <div class="hidden-item">
                <span>${escapeHtml(mapNomes[id])}</span>
                <button class="btn-pill" data-restore-id="${escapeHtml(id)}" style="padding:2px 7px; font-size:10.5px;">Mostrar</button>
            </div>
        `).join("")}
    `;
}

function calcularFlexColunas() {
    const setores = CFG.ordemSetores;
    let somaAtivas = 0;
    setores.forEach((s, i) => {
        if (!uiState.minimizedSectors[s]) somaAtivas += uiState.colWidths[i];
    });
    return setores.map((s, i) => {
        if (uiState.minimizedSectors[s]) return 0;
        return somaAtivas > 0 ? (uiState.colWidths[i] / somaAtivas) * 100 : 33.33;
    });
}

function aplicarLargurasNoDom() {
    const flexes = calcularFlexColunas();
    const cols = document.querySelectorAll(".sector-col[data-sector]");
    cols.forEach(col => {
        const s = col.dataset.sector;
        const i = CFG.ordemSetores.indexOf(s);
        if (i !== -1 && !uiState.minimizedSectors[s]) {
            col.style.flex = `1 1 ${flexes[i].toFixed(2)}%`;
        }
    });
}

function renderizarPainel() {
    aplicarEstiloBotoes();

    const container = document.getElementById("columns-container");
    const outrosBar = document.getElementById("outros-bar");

    if (!latestData || !latestData.maquinas) {
        container.innerHTML = `<div class="vazio-ligada" style="width:100%; margin:auto;">Aguardando dados do monitor local...</div>`;
        return;
    }

    // Guarda o scroll de cada coluna antes de atualizar o HTML
    const scrolls = {};
    document.querySelectorAll(".sector-body[data-sector-body]").forEach(el => {
        scrolls[el.dataset.sectorBody] = el.scrollTop;
    });

    const agoraUtcMs = Date.now() + offsetZsqlMs;

    let maquinas = Array.isArray(latestData.maquinas)
        ? latestData.maquinas
        : Object.values(latestData.maquinas);

    // 1. Remove máquinas ocultas no código (regras fixas)
    maquinas = maquinas.filter(m => !deveOcultarCodigo(m));

    // 2. MÉTRICAS REAIS DA FÁBRICA (IGNORA FILTROS VISUAIS E OCULTAS NA UI)
    const totalLigadasReal = maquinas.filter(m => obterEstadoBase(m) === "VERDE").length;
    const cargaVaporReal = maquinas.reduce((acc, m) => {
        if (obterEstadoBase(m) === "VERDE" && normalizarTexto(m.energia) === "VAPOR") {
            return acc + obterPesoVapor(m);
        }
        return acc;
    }, 0);
    const qtdPiscandoReal = maquinas.filter(m => Boolean(m.piscando)).length;

    document.getElementById("stat-ligadas").textContent = `🟢 Ligadas: ${totalLigadasReal} / ${maquinas.length}`;
    document.getElementById("stat-vapor-txt").textContent = `Vapor: ${cargaVaporReal} Pts`;
    const pctVapor = Math.min(Math.round((cargaVaporReal / 30) * 100), 100);
    const corBarra = cargaVaporReal > 20 ? "#FF5252" : (cargaVaporReal >= 14 ? "#FFB74D" : "#00E676");
    const fillEl = document.getElementById("stat-vapor-fill");
    fillEl.style.width = `${pctVapor}%`;
    fillEl.style.backgroundColor = corBarra;
    document.getElementById("alerta-vapor").style.display = cargaVaporReal > 20 ? "inline-flex" : "none";

    const fonte = String(latestData.relogio_fonte || "lisboa").toUpperCase();
    document.getElementById("footer-sync").textContent = `ZSQL02 | SINCRONIZAÇÃO: ${fonte}`;
    document.getElementById("footer-pulso").textContent =
        `🟢 Último pulso: ${latestData.atualizado_em || "--"} | A piscar: ${qtdPiscandoReal}`;

    atualizarMenuOcultas(maquinas);

    // 3. Agrupa por setor (mantendo contagens reais por setor nos badges)
    const gruposReais = { "Outros": [] };
    const gruposVisiveis = { "Outros": [] };
    CFG.ordemSetores.forEach(s => {
        gruposReais[s] = [];
        gruposVisiveis[s] = [];
    });

    maquinas.forEach(m => {
        const setor = identificarSetor(m);
        gruposReais[setor].push(m);
        if (passaNosFiltros(m)) {
            gruposVisiveis[setor].push(m);
        }
    });

    const flexes = calcularFlexColunas();
    const htmlPartes = [];

    CFG.ordemSetores.forEach((setor, idx) => {
        const listaReal = gruposReais[setor];
        const listaVis = gruposVisiveis[setor].slice().sort(compararMaquinas);

        const qtdLigadas = listaReal.filter(m => obterEstadoBase(m) === "VERDE").length;
        const qtdManut = listaReal.filter(m => obterEstadoBase(m) === "AMARELO_MANUTENCAO").length;
        const qtdSetup = listaReal.filter(m => obterEstadoBase(m) === "AMARELO_SETUP").length;
        const qtdParada = listaReal.filter(m => obterEstadoBase(m) === "VERMELHO").length;
        const qtdPiscar = listaReal.filter(m => Boolean(m.piscando)).length;

        const isMin = Boolean(uiState.minimizedSectors[setor]);

        if (isMin) {
            htmlPartes.push(`
                <section class="sector-col minimized" data-sector="${escapeHtml(setor)}" data-restore-sector="${escapeHtml(setor)}" title="Clique para expandir ${escapeHtml(setor)}">
                    <div class="sector-min-strip">
                        <span class="btn-min-sector">+</span>
                        <span class="sector-min-count">${qtdLigadas}</span>
                        <span class="sector-min-title">${escapeHtml(setor)}</span>
                    </div>
                </section>
            `);
        } else {
            const badges = [`<span class="badge badge-ligada">🟢 ${qtdLigadas}</span>`];
            if (qtdManut > 0) badges.push(`<span class="badge badge-manut">🟡 ${qtdManut}</span>`);
            if (qtdSetup > 0) badges.push(`<span class="badge badge-setup">🟠 ${qtdSetup}</span>`);
            badges.push(`<span class="badge badge-parada">🔴 ${qtdParada}</span>`);
            if (qtdPiscar > 0) badges.push(`<span class="badge badge-piscar">🔔 ${qtdPiscar}</span>`);

            // Separação de grupos dentro da coluna:
            // 1) Ligadas / Arranque (VERDE)
            // 2) Manutenção, Setup e Parando (VERMELHO a piscar) -> sempre visíveis em cards compactos!
            // 3) Paradas fixas (VERMELHO sem piscar) -> lista 1-linha recolhível
            const ligadas = listaVis.filter(m => obterEstadoBase(m) === "VERDE");
            const destaqueAtencao = listaVis.filter(m => {
                const est = obterEstadoBase(m);
                return est === "AMARELO_MANUTENCAO" || est === "AMARELO_SETUP" || (est === "VERMELHO" && Boolean(m.piscando));
            });
            const paradasFixas = listaVis.filter(m => obterEstadoBase(m) === "VERMELHO" && !m.piscando);

            let corpoHtml = "";

            if (ligadas.length > 0) {
                corpoHtml += `<div class="cards-grid">${ligadas.map(m => montarCardHtml(m, agoraUtcMs)).join("")}</div>`;
            } else if (uiState.filterEstado === "todas" || uiState.filterEstado === "ligadas") {
                corpoHtml += `<div class="vazio-ligada">Nenhuma máquina ligada${uiState.filterEnergia !== "todas" ? " neste filtro" : ""}</div>`;
            }

            if (destaqueAtencao.length > 0) {
                if (ligadas.length > 0) {
                    corpoHtml += `<div class="divisor-coluna">Manutenção / Setup / Parando</div>`;
                }
                corpoHtml += `<div class="cards-grid">${destaqueAtencao.map(m => montarCardHtml(m, agoraUtcMs)).join("")}</div>`;
            }

            if (paradasFixas.length > 0) {
                const aberta = Boolean(uiState.paradasOpen[setor]);
                corpoHtml += `
                    <div class="paradas-box">
                        <button class="paradas-toggle" data-toggle-paradas="${escapeHtml(setor)}">
                            <span>🔴 Paradas (${paradasFixas.length})</span>
                            <span>${aberta ? "▾ Ocultar" : "▸ Mostrar"}</span>
                        </button>
                        ${aberta ? `<div class="paradas-list">${paradasFixas.map(m => montarLinhaParadaHtml(m, agoraUtcMs)).join("")}</div>` : ""}
                    </div>
                `;
            }

            if (!corpoHtml) {
                corpoHtml = `<div class="vazio-ligada">Sem máquinas correspondentes ao filtro</div>`;
            }

            htmlPartes.push(`
                <section class="sector-col" data-sector="${escapeHtml(setor)}" style="flex: 1 1 ${flexes[idx].toFixed(2)}%;">
                    <div class="sector-header ${qtdLigadas > 0 ? "ativo" : ""}">
                        <div class="sector-header-top">
                            <span class="sector-nome">${escapeHtml(setor)}</span>
                            <button class="btn-min-sector" data-min-sector="${escapeHtml(setor)}" title="Minimizar setor">−</button>
                        </div>
                        <div class="sector-badges">${badges.join("")}</div>
                    </div>
                    <div class="sector-body" data-sector-body="${escapeHtml(setor)}">
                        ${corpoHtml}
                    </div>
                </section>
            `);
        }

        // Divisória arrastável entre colunas adjacentes
        if (idx < CFG.ordemSetores.length - 1) {
            const nextSetor = CFG.ordemSetores[idx + 1];
            const desabilitada = isMin || Boolean(uiState.minimizedSectors[nextSetor]);
            htmlPartes.push(
                `<div class="splitter ${desabilitada ? "disabled" : ""}" data-splitter-idx="${idx}" title="Arraste para redimensionar colunas (duplo clique para equilibrar)"></div>`
            );
        }
    });

    container.innerHTML = htmlPartes.join("");

    // Secção Outros (se surgir alguma máquina não mapeada)
    const outrosVis = gruposVisiveis["Outros"].slice().sort(compararMaquinas);
    if (outrosVis.length > 0) {
        outrosBar.style.display = "block";
        outrosBar.innerHTML = `
            <div class="divisor-coluna" style="margin-top:0;">Outros (${outrosVis.length})</div>
            <div class="cards-grid">${outrosVis.map(m => montarCardHtml(m, agoraUtcMs)).join("")}</div>
        `;
    } else {
        outrosBar.style.display = "none";
    }

    // Restaura o scroll de cada coluna
    document.querySelectorAll(".sector-body[data-sector-body]").forEach(el => {
        const s = el.dataset.sectorBody;
        if (s in scrolls) el.scrollTop = scrolls[s];
    });
}

// ============================================================================
// POLLING FIREBASE (2s) + DETEÇÃO DE ALERTAS SONOROS
// ============================================================================
function verificarAlertas(dados) {
    if (!dados || !dados.maquinas) return;
    let maquinas = Array.isArray(dados.maquinas) ? dados.maquinas : Object.values(dados.maquinas);
    maquinas = maquinas.filter(m => !deveOcultarCodigo(m));

    const novasPiscandoVerde = new Set();
    const arranquesNovos = [];

    let cargaVapor = 0;
    maquinas.forEach(m => {
        const est = obterEstadoBase(m);
        const id = obterIdMaquina(m);
        if (est === "VERDE" && m.piscando) {
            novasPiscandoVerde.add(id);
            if (firstPollProcessed && !prevBlinkingGreen.has(id)) {
                arranquesNovos.push(obterNomeCompleto(m));
            }
        }
        if (est === "VERDE" && normalizarTexto(m.energia) === "VAPOR") {
            cargaVapor += obterPesoVapor(m);
        }
    });

    if (firstPollProcessed) {
        if (arranquesNovos.length > 0) {
            tocarSomArranque();
            mostrarToast(`🟢 ARRANQUE: ${arranquesNovos.join(", ")}`, false);
        }
        const cargaAltaAgora = cargaVapor > 20;
        const agora = Date.now();
        if (cargaAltaAgora && (!prevCargaAlta || agora - lastCargaAlertTime > 60000)) {
            tocarSomCargaAlta();
            mostrarToast(`⚠️ CARGA ALTA DE VAPOR: ${cargaVapor} Pts`, true);
            lastCargaAlertTime = agora;
        }
        prevCargaAlta = cargaAltaAgora;
    } else {
        prevCargaAlta = cargaVapor > 20;
        firstPollProcessed = true;
    }

    prevBlinkingGreen = novasPiscandoVerde;
}

async function buscarFirebase() {
    const led = document.getElementById("led-online");
    try {
        const resp = await fetch(CFG.firebaseUrl, { cache: "no-store" });
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        const dados = await resp.json();
        led.classList.remove("warn");

        if (dados) {
            offsetZsqlMs = calcularOffsetZsqlMs(dados);
            verificarAlertas(dados);

            const novoHash = JSON.stringify({
                maquinas: dados.maquinas,
                atualizado_em: dados.atualizado_em,
                relogio_fonte: dados.relogio_fonte
            });

            if (novoHash !== lastPayloadHash) {
                latestData = dados;
                lastPayloadHash = novoHash;
                renderizarPainel();
            }
        }
    } catch (_) {
        led.classList.add("warn");
    }
}

// ============================================================================
// TICK DE 1 SEGUNDO (RELÓGIO ZSQL02 + CRONÓMETROS IN-PLACE SEM REBUILD)
// ============================================================================
function atualizarRelogioECronometros() {
    const agoraUtcMs = Date.now() + offsetZsqlMs;

    const partes = Object.fromEntries(
        fmtLisbonParts.formatToParts(new Date(agoraUtcMs)).map(p => [p.type, p.value])
    );
    document.getElementById("relogio-zsql").textContent =
        `${partes.day}-${partes.month}-${partes.year} ${partes.hour}:${partes.minute}:${partes.second}`;

    document.querySelectorAll("[data-timer-ms]").forEach(el => {
        const ms = Number(el.dataset.timerMs);
        if (!ms) return;
        const txt = formatDuracao((agoraUtcMs - ms) / 1000);
        el.textContent = el.dataset.timerPlain ? txt : `⏱️ ${txt}`;
    });
}

// ============================================================================
// ARRASTE DAS DIVISÓRIAS DE COLUNA (POINTER EVENTS)
// ============================================================================
let dragState = null;

document.addEventListener("pointerdown", e => {
    const splitter = e.target.closest(".splitter");
    if (!splitter || splitter.classList.contains("disabled")) return;

    const idx = Number(splitter.dataset.splitterIdx);
    const container = document.getElementById("columns-container");
    const rect = container.getBoundingClientRect();

    // Soma real das larguras das colunas não minimizadas
    const minColsCount = CFG.ordemSetores.filter(s => uiState.minimizedSectors[s]).length;
    const availWidth = rect.width - (minColsCount * 42) - 20;
    if (availWidth <= 0) return;

    splitter.setPointerCapture(e.pointerId);
    splitter.classList.add("dragging");

    dragState = {
        idx,
        startX: e.clientX,
        availWidth,
        startWLeft: uiState.colWidths[idx],
        startWRight: uiState.colWidths[idx + 1],
        splitter
    };
});

document.addEventListener("pointermove", e => {
    if (!dragState) return;
    const dx = e.clientX - dragState.startX;
    const deltaPct = (dx / dragState.availWidth) * 100;

    const somaPar = dragState.startWLeft + dragState.startWRight;
    const minW = 16;
    let novoLeft = dragState.startWLeft + deltaPct;
    novoLeft = Math.max(minW, Math.min(somaPar - minW, novoLeft));
    const novoRight = somaPar - novoLeft;

    uiState.colWidths[dragState.idx] = novoLeft;
    uiState.colWidths[dragState.idx + 1] = novoRight;
    aplicarLargurasNoDom();
});

document.addEventListener("pointerup", () => {
    if (!dragState) return;
    dragState.splitter.classList.remove("dragging");
    dragState = null;
    salvarEstadoUI();
});

document.addEventListener("dblclick", e => {
    const splitter = e.target.closest(".splitter");
    if (!splitter) return;
    uiState.colWidths = [33.33, 33.34, 33.33];
    salvarEstadoUI();
    aplicarLargurasNoDom();
    mostrarToast("↔️ Largura das colunas equilibrada");
});

// ============================================================================
// DELEGAÇÃO DE CLIQUES (FILTROS, DENSIDADE, CARDS, PIN, OCULTAR, RESET)
// ============================================================================
document.addEventListener("click", e => {
    // 1. Filtros de Estado
    const btnEstado = e.target.closest("[data-filter-estado]");
    if (btnEstado) {
        uiState.filterEstado = btnEstado.dataset.filterEstado;
        salvarEstadoUI();
        renderizarPainel();
        return;
    }

    // 2. Filtros de Energia
    const btnEnergia = e.target.closest("[data-filter-energia]");
    if (btnEnergia) {
        uiState.filterEnergia = btnEnergia.dataset.filterEnergia;
        salvarEstadoUI();
        renderizarPainel();
        return;
    }

    // 3. Densidade
    const btnDensity = e.target.closest("[data-density]");
    if (btnDensity) {
        uiState.density = btnDensity.dataset.density;
        salvarEstadoUI();
        aplicarEstiloBotoes();
        return;
    }

    // 4. Botão Som
    if (e.target.closest("#btn-sound")) {
        soundEnabled = !soundEnabled;
        if (soundEnabled) {
            garantirAudioCtx();
            tocarTom(780, 0, 0.10, "sine", 0.10);
            mostrarToast("🔊 Alertas sonoros ativados (Arranque e Carga > 20 Pts)");
        } else {
            mostrarToast("🔇 Alertas sonoros silenciados");
        }
        aplicarEstiloBotoes();
        return;
    }

    // 5. Resetar Layout
    if (e.target.closest("#btn-reset")) {
        localStorage.removeItem(STORAGE_KEY);
        uiState = estadoPadrao();
        expandedCardId = null;
        document.getElementById("hidden-popover").classList.remove("open");
        renderizarPainel();
        mostrarToast("↺ Layout restaurado para o padrão");
        return;
    }

    // 6. Menu de máquinas ocultas
    if (e.target.closest("#btn-hidden-menu")) {
        document.getElementById("hidden-popover").classList.toggle("open");
        return;
    }
    if (e.target.closest("#btn-restore-all")) {
        uiState.hiddenUI = [];
        salvarEstadoUI();
        renderizarPainel();
        return;
    }
    const btnRestoreOne = e.target.closest("[data-restore-id]");
    if (btnRestoreOne) {
        const id = btnRestoreOne.dataset.restoreId;
        uiState.hiddenUI = uiState.hiddenUI.filter(x => x !== id);
        salvarEstadoUI();
        renderizarPainel();
        return;
    }
    if (!e.target.closest("#hidden-menu-wrap")) {
        document.getElementById("hidden-popover").classList.remove("open");
    }

    // 7. Minimizar / Restaurar setor
    const btnMin = e.target.closest("[data-min-sector]");
    if (btnMin) {
        const s = btnMin.dataset.minSector;
        const ativos = CFG.ordemSetores.filter(x => !uiState.minimizedSectors[x]);
        if (ativos.length <= 1) {
            mostrarToast("Pelo menos 1 setor precisa ficar aberto.", true);
            return;
        }
        uiState.minimizedSectors[s] = true;
        salvarEstadoUI();
        renderizarPainel();
        return;
    }
    const stripRestore = e.target.closest("[data-restore-sector]");
    if (stripRestore) {
        const s = stripRestore.dataset.restoreSector;
        uiState.minimizedSectors[s] = false;
        salvarEstadoUI();
        renderizarPainel();
        return;
    }

    // 8. Recolher / Expandir lista de Paradas
    const btnParadas = e.target.closest("[data-toggle-paradas]");
    if (btnParadas) {
        const s = btnParadas.dataset.toggleParadas;
        uiState.paradasOpen[s] = !uiState.paradasOpen[s];
        salvarEstadoUI();
        renderizarPainel();
        return;
    }

    // 9. Ações internas do card (Fixar / Ocultar)
    const btnAction = e.target.closest("[data-action]");
    if (btnAction) {
        const action = btnAction.dataset.action;
        const id = btnAction.dataset.id;
        if (action === "pin") {
            if (uiState.pinned.includes(id)) {
                uiState.pinned = uiState.pinned.filter(x => x !== id);
            } else {
                uiState.pinned.push(id);
            }
        } else if (action === "hide") {
            if (!uiState.hiddenUI.includes(id)) uiState.hiddenUI.push(id);
            if (expandedCardId === id) expandedCardId = null;
        }
        salvarEstadoUI();
        renderizarPainel();
        return;
    }

    // 10. Clique num card ou linha parada (abre/fecha detalhes)
    const cardEl = e.target.closest("[data-card-id]");
    if (cardEl) {
        const id = cardEl.dataset.cardId;
        expandedCardId = expandedCardId === id ? null : id;
        renderizarPainel();
        return;
    }
});

// ============================================================================
// ARRANQUE
// ============================================================================
if (latestData) {
    lastPayloadHash = JSON.stringify({
        maquinas: latestData.maquinas,
        atualizado_em: latestData.atualizado_em,
        relogio_fonte: latestData.relogio_fonte
    });
    verificarAlertas(latestData);
}

renderizarPainel();
atualizarRelogioECronometros();
setInterval(atualizarRelogioECronometros, 1000);
setInterval(buscarFirebase, CFG.pollMs);
buscarFirebase();
</script>
</body>
</html>
"""

config_json_seguro = json.dumps(CONFIG_FRONTEND, ensure_ascii=False).replace("</", "<\\/")
html_final = HTML_PAINEL.replace("__CONFIG_JSON__", config_json_seguro)

components.html(html_final, height=900, scrolling=False)
'''

# Validate Python syntax strictly (turning SyntaxWarnings into errors)
with warnings.catch_warnings():
    warnings.simplefilter("error")
    ast.parse(painel_code)
    compile(painel_code, "painel.py", "exec")

# Verify no unescaped triple quotes inside HTML_PAINEL and check line count
lines = painel_code.splitlines()
assert len(lines) > 800

with open("painel.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write(painel_code)

with open("painel.py", "w", encoding="utf-8", newline="\n") as f:
    f.write(painel_code)

print(f"OK! Linhas: {len(lines)}, Bytes: {len(painel_code.encode('utf-8'))}")
