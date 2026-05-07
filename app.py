import streamlit as st

st.set_page_config(
    page_title="Dashboard Ejecutivo | Seguros",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #F5F7FA;
    color: #333333;
}

/* Hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Portal ── */
.portal-hero {
    background: linear-gradient(135deg, #0B3C8C 0%, #1E5AA8 60%, #4A90E2 100%);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px 20px;
}
.portal-logo {
    font-size: 3.2rem; margin-bottom: 8px;
}
.portal-title {
    color: #FFFFFF;
    font-size: 2.4rem;
    font-weight: 700;
    text-align: center;
    letter-spacing: -0.5px;
    margin: 0;
}
.portal-subtitle {
    color: rgba(255,255,255,0.75);
    font-size: 1.05rem;
    font-weight: 300;
    text-align: center;
    margin-top: 8px;
    margin-bottom: 52px;
}
.portal-cards {
    display: flex;
    gap: 28px;
    flex-wrap: wrap;
    justify-content: center;
}
.portal-card {
    background: rgba(255,255,255,0.10);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 20px;
    padding: 44px 40px;
    width: 320px;
    cursor: pointer;
    transition: all 0.25s ease;
    text-align: center;
    text-decoration: none;
}
.portal-card:hover {
    background: rgba(255,255,255,0.18);
    transform: translateY(-4px);
    box-shadow: 0 20px 40px rgba(0,0,0,0.25);
}
.portal-card-icon { font-size: 2.8rem; margin-bottom: 16px; }
.portal-card-title {
    color: #FFFFFF;
    font-size: 1.3rem;
    font-weight: 600;
    margin-bottom: 10px;
}
.portal-card-desc {
    color: rgba(255,255,255,0.70);
    font-size: 0.88rem;
    line-height: 1.55;
}
.portal-divider {
    width: 60px; height: 3px;
    background: rgba(255,255,255,0.4);
    border-radius: 2px;
    margin: 16px auto;
}
.portal-footer {
    color: rgba(255,255,255,0.45);
    font-size: 0.78rem;
    margin-top: 56px;
    text-align: center;
}

/* ── Dashboard common ── */
.dash-header {
    background: linear-gradient(90deg, #0B3C8C, #1E5AA8);
    padding: 18px 40px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky; top: 0; z-index: 999;
}
.dash-header-title {
    color: white; font-size: 1.25rem; font-weight: 600; margin: 0;
}
.dash-header-back {
    color: rgba(255,255,255,0.8); font-size: 0.85rem;
    cursor: pointer; text-decoration: none;
}
.dash-body { padding: 28px 36px; background: #F5F7FA; min-height: calc(100vh - 64px); }

.metric-card {
    background: white;
    border-radius: 14px;
    padding: 22px 26px;
    box-shadow: 0 2px 12px rgba(11,60,140,0.07);
    border-left: 4px solid #0B3C8C;
}
.metric-label { color: #888; font-size: 0.78rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }
.metric-value { color: #0B3C8C; font-size: 1.9rem; font-weight: 700; margin: 4px 0; }
.metric-delta { font-size: 0.82rem; font-weight: 500; }
.metric-delta.pos { color: #16A34A; }
.metric-delta.neg { color: #DC2626; }

.section-title {
    font-size: 1rem; font-weight: 600; color: #0B3C8C;
    margin: 28px 0 14px;
    padding-bottom: 8px;
    border-bottom: 2px solid #E8EDF5;
}

.month-btn { display: inline-block; }

div[data-testid="stHorizontalBlock"] { gap: 16px !important; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0B3C8C !important;
}
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label { color: rgba(255,255,255,0.8) !important; font-size: 0.82rem !important; }

.upload-area {
    background: white; border-radius: 14px;
    padding: 20px; box-shadow: 0 2px 12px rgba(11,60,140,0.07);
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)


# ─── Session state navigation ─────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "portal"


# ─── Portal ───────────────────────────────────────────────────────────────────
if st.session_state.page == "portal":
    st.markdown("""
    <div class="portal-hero">
        <div class="portal-logo">🛡️</div>
        <h1 class="portal-title">Dashboard Ejecutivo</h1>
        <p class="portal-subtitle">Sistema de Gestión de Producción y Vencimientos · 2026</p>
        <div class="portal-cards">
            <div class="portal-card" id="card-prod">
                <div class="portal-card-icon">📊</div>
                <div class="portal-card-title">Dashboard de Producción</div>
                <div class="portal-divider"></div>
                <div class="portal-card-desc">
                    Análisis de Prima Neta, cumplimiento de presupuesto, 
                    ranking de agentes y desglose por ramo.
                </div>
            </div>
            <div class="portal-card" id="card-venc">
                <div class="portal-card-icon">📋</div>
                <div class="portal-card-title">Dashboard de Vencimientos</div>
                <div class="portal-divider"></div>
                <div class="portal-card-desc">
                    Pólizas próximas a vencer, estatus de renovaciones 
                    y proyección de primas en riesgo.
                </div>
            </div>
        </div>
        <p class="portal-footer">© 2026 · Sistema de Información Comercial · Uso Interno</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns([1.2, 1, 0.2, 1, 1.2])
    with col2:
        if st.button("📊  Producción", use_container_width=True, key="go_prod"):
            st.session_state.page = "produccion"
            st.rerun()
    with col4:
        if st.button("📋  Vencimientos", use_container_width=True, key="go_venc"):
            st.session_state.page = "vencimientos"
            st.rerun()

# ─── Sub-pages ────────────────────────────────────────────────────────────────
elif st.session_state.page == "produccion":
    from pages_modules.produccion import render
    render()

elif st.session_state.page == "vencimientos":
    from pages_modules.vencimientos import render
    render()
