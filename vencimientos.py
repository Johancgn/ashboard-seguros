import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .data_utils import (
    load_data, MONTH_NAMES, COLORS, PLOTLY_PALETTE, format_usd
)
import datetime

LAYOUT = dict(
    font_family="Inter, sans-serif",
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=16, r=16, t=36, b=16),
    colorway=PLOTLY_PALETTE,
)


def render():
    st.markdown("""
    <style>
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 0 !important; max-width: 100% !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:linear-gradient(90deg,#0B3C8C,#1E5AA8);
         padding:16px 36px;display:flex;align-items:center;gap:20px;
         position:sticky;top:0;z-index:999;">
      <span style="color:white;font-size:1.3rem;">📋</span>
      <span style="color:white;font-size:1.2rem;font-weight:600;">Dashboard de Vencimientos</span>
    </div>
    """, unsafe_allow_html=True)

    col_back, _ = st.columns([1, 9])
    with col_back:
        if st.button("← Portal", key="back_venc"):
            st.session_state.page = "portal"
            st.rerun()

    # ── Data upload ───────────────────────────────────────────────────────────
    with st.expander("📂  Cargar archivo de producción (.xlsx)", expanded=not bool(st.session_state.get("prod_bytes"))):
        uploaded = st.file_uploader("Selecciona el archivo PRODUCCION_2026.xlsx",
                                    type=["xlsx"], key="venc_upload")
        if uploaded:
            st.session_state["prod_bytes"] = uploaded.read()
            st.success("Archivo cargado correctamente.")

    if "prod_bytes" not in st.session_state:
        st.info("⬆️  Carga el archivo Excel para comenzar el análisis.")
        return

    df_raw = load_data(st.session_state["prod_bytes"])

    # ── Sidebar filters ───────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <div style="background:#0B3C8C;padding:20px 16px 10px;">
          <p style="color:white;font-size:1rem;font-weight:600;margin:0;">🔍 Filtros de Vencimiento</p>
        </div>
        """, unsafe_allow_html=True)

        today = datetime.date.today()
        default_end = today + datetime.timedelta(days=90)
        date_from = st.date_input("Vigencia Desde", value=today)
        date_to   = st.date_input("Vigencia Hasta", value=default_end)

        sucursales = ["Todas"] + sorted(df_raw["SUCURSAL"].dropna().unique().tolist())
        sel_suc = st.selectbox("Sucursal", sucursales, key="venc_suc")

        ramos = ["Todos"] + sorted(df_raw["RAMO_LIDER"].dropna().unique().tolist())
        sel_ramo = st.selectbox("Ramo Líder", ramos, key="venc_ramo")

        ejecutivos = ["Todos"] + sorted(df_raw["EJECUTIVO"].dropna().unique().tolist())
        sel_ejec = st.selectbox("Ejecutivo Comercial", ejecutivos, key="venc_ejec")

        agentes = ["Todos"] + sorted(df_raw["AGENTE_CORTO"].dropna().unique().tolist())
        sel_agente = st.selectbox("Agente", agentes, key="venc_agente")

    # ── Build vencimientos dataset ────────────────────────────────────────────
    df = df_raw[df_raw["FECHA_VIGENCIA_HASTA"].notna()].copy()
    df = df[(df["FECHA_VIGENCIA_HASTA"].dt.date >= date_from) &
            (df["FECHA_VIGENCIA_HASTA"].dt.date <= date_to)]

    if sel_suc    != "Todas":  df = df[df["SUCURSAL"]    == sel_suc]
    if sel_ramo   != "Todos":  df = df[df["RAMO_LIDER"]  == sel_ramo]
    if sel_ejec   != "Todos":  df = df[df["EJECUTIVO"]   == sel_ejec]
    if sel_agente != "Todos":  df = df[df["AGENTE_CORTO"]== sel_agente]

    # Estatus proxy
    def estatus(row):
        if row["MOVIMIENTO"] == "CANCELACION DE POLIZA":
            return "Cancelada"
        if row["MOVIMIENTO"] == "RENOVACION":
            return "Renovada"
        if row["MOVIMIENTO"] == "REHABILITACION":
            return "Rehabilitada"
        if row["FECHA_VIGENCIA_HASTA"].date() < today:
            return "Vencida"
        return "Vigente"

    df["ESTATUS"] = df.apply(estatus, axis=1)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    st.markdown("<div style='padding:0 36px;'>", unsafe_allow_html=True)
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    total_polizas  = df["POLIZA"].nunique()
    prima_riesgo   = df["PRIMA NETA"].sum()
    vencen_30      = df[df["FECHA_VIGENCIA_HASTA"].dt.date <= (today + datetime.timedelta(days=30))].shape[0]
    renovadas_pct  = (df[df["ESTATUS"] == "Renovada"].shape[0] / total_polizas * 100) if total_polizas else 0

    k1, k2, k3, k4 = st.columns(4)
    def kpi(col, label, value, note=""):
        col.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-delta" style="color:#888">{note}</div>
        </div>
        """, unsafe_allow_html=True)

    with k1: kpi(k1, "Pólizas por Vencer", f"{total_polizas:,}", f"Rango: {date_from} → {date_to}")
    with k2: kpi(k2, "Prima en Riesgo", format_usd(prima_riesgo), "Prima Neta acumulada")
    with k3: kpi(k3, "Vencen en 30 días", f"{vencen_30:,}", "⚡ Atención urgente")
    with k4: kpi(k4, "Tasa de Renovación", f"{renovadas_pct:.1f}%", "Renovadas / Total")

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown("<p class='section-title'>📅 Análisis de Vencimientos</p>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        daily = df.groupby("FECHA_VIGENCIA_HASTA")["PRIMA NETA"].sum().reset_index()
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=daily["FECHA_VIGENCIA_HASTA"], y=daily["PRIMA NETA"],
            marker_color=COLORS["primary"], marker_line_width=0
        ))
        fig1.update_layout(**LAYOUT, title="Prima en Vencimiento por Día", title_font_size=13, height=300)
        fig1.update_yaxes(tickprefix="$", tickformat=",.0f")
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        ramo_venc = df.groupby("RAMO_LIDER")["PRIMA NETA"].sum().sort_values(ascending=False).head(10).reset_index()
        fig2 = px.bar(ramo_venc, x="RAMO_LIDER", y="PRIMA NETA",
                      title="Vencimientos por Ramo Líder",
                      color_discrete_sequence=[COLORS["secondary"]])
        fig2.update_layout(**LAYOUT, title_font_size=13, height=300, xaxis_tickangle=-25)
        fig2.update_yaxes(tickprefix="$", tickformat=",.0f")
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        agente_venc = (df.groupby("AGENTE_CORTO")["PRIMA NETA"].sum()
                         .sort_values(ascending=True).tail(10).reset_index())
        fig3 = px.bar(agente_venc, x="PRIMA NETA", y="AGENTE_CORTO", orientation="h",
                      title="Top 10 Agentes – Prima en Vencimiento",
                      color_discrete_sequence=[COLORS["accent"]])
        fig3.update_layout(**LAYOUT, title_font_size=13, height=340)
        fig3.update_xaxes(tickprefix="$", tickformat=",.0f")
        fig3.update_yaxes(title=None)
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        est_data = df.groupby("ESTATUS").agg(
            Polizas=("POLIZA","nunique"),
            Prima=("PRIMA NETA","sum")
        ).reset_index()
        color_map = {"Vigente":"#0B3C8C","Renovada":"#16A34A",
                     "Vencida":"#DC2626","Cancelada":"#6B7280","Rehabilitada":"#D97706"}
        fig4 = px.pie(est_data, values="Polizas", names="ESTATUS",
                      title="Pólizas por Estatus",
                      color="ESTATUS",
                      color_discrete_map=color_map, hole=0.42)
        fig4.update_layout(**LAYOUT, title_font_size=13, height=340, legend=dict(font_size=10))
        fig4.update_traces(textinfo="percent+label", textfont_size=9)
        st.plotly_chart(fig4, use_container_width=True)

    # Timeline – next 30 days
    st.markdown("<p class='section-title'>⏰ Próximos Vencimientos (30 días)</p>", unsafe_allow_html=True)
    next30 = df[df["FECHA_VIGENCIA_HASTA"].dt.date <= (today + datetime.timedelta(days=30))]
    if not next30.empty:
        show_cols = ["FECHA_VIGENCIA_HASTA","SUCURSAL","RAMO_LIDER","AGENTE_CORTO",
                     "POLIZA","PRIMA NETA","ASEGURADO","ESTATUS"]
        st.dataframe(
            next30[show_cols].rename(columns={
                "FECHA_VIGENCIA_HASTA": "Vence",
                "RAMO_LIDER": "Ramo", "AGENTE_CORTO": "Agente",
                "PRIMA NETA": "Prima Neta ($)"
            }).sort_values("Vence"),
            use_container_width=True, height=300
        )
    else:
        st.info("No hay pólizas que venzan en los próximos 30 días con los filtros seleccionados.")

    # ── PDF ───────────────────────────────────────────────────────────────────
    st.markdown("<p class='section-title'>📑 Exportar Informe</p>", unsafe_allow_html=True)
    if st.button("📄  Elaborar Informe PDF de Vencimientos"):
        pdf_bytes = _generate_pdf(df, total_polizas, prima_riesgo, vencen_30,
                                  renovadas_pct, date_from, date_to, sel_suc)
        st.download_button("⬇️  Descargar PDF", data=pdf_bytes,
                           file_name="informe_vencimientos.pdf",
                           mime="application/pdf")

    st.markdown("</div>", unsafe_allow_html=True)


def _generate_pdf(df, total_polizas, prima_riesgo, vencen_30, renovadas_pct,
                  date_from, date_to, sel_suc):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.units import cm
    from io import BytesIO
    import datetime as dt

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    corp  = colors.HexColor("#0B3C8C")
    sec   = colors.HexColor("#1E5AA8")
    light = colors.HexColor("#EBF2FF")
    styles = getSampleStyleSheet()

    t_sty = ParagraphStyle("t", parent=styles["Title"], textColor=corp, fontSize=18, spaceAfter=4)
    s_sty = ParagraphStyle("s", parent=styles["Normal"], textColor=colors.HexColor("#888"), fontSize=9)
    h_sty = ParagraphStyle("h", parent=styles["Heading2"], textColor=corp, fontSize=12, spaceBefore=14, spaceAfter=6)
    b_sty = ParagraphStyle("b", parent=styles["Normal"], fontSize=9, leading=14, textColor=colors.HexColor("#333"))

    sucursal_txt = sel_suc if sel_suc != "Todas" else "Todas las sucursales"
    story = [
        Paragraph("🛡️  Informe Ejecutivo de Vencimientos", t_sty),
        Paragraph(f"Período: {date_from} → {date_to}  ·  Sucursal: {sucursal_txt}  ·  Generado: {dt.date.today()}", s_sty),
        HRFlowable(width="100%", thickness=2, color=corp, spaceAfter=16),
        Paragraph("1.  Resumen de Métricas", h_sty),
    ]

    kpis = [["Indicador","Valor"],
            ["Pólizas por Vencer", f"{total_polizas:,}"],
            ["Prima en Riesgo", format_usd(prima_riesgo)],
            ["Vencen en 30 días", f"{vencen_30:,}"],
            ["Tasa de Renovación", f"{renovadas_pct:.1f}%"]]

    tbl = Table(kpis, colWidths=[9*cm, 6*cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),corp), ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"), ("FONTSIZE",(0,0),(-1,-1),9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,light]),
        ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#DDD")),
        ("LEFTPADDING",(0,0),(-1,-1),10), ("RIGHTPADDING",(0,0),(-1,-1),10),
        ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 14))
    story.append(Paragraph("2.  Análisis e Interpretación", h_sty))

    interp = []
    if vencen_30 > 0:
        interp.append(f"⚡ Existen <b>{vencen_30}</b> pólizas con vencimiento en los próximos 30 días que requieren gestión urgente de renovación.")
    if renovadas_pct < 50:
        interp.append(f"⚠️ La tasa de renovación del <b>{renovadas_pct:.1f}%</b> está por debajo del 50%. Se recomienda activar campaña de retención.")
    elif renovadas_pct >= 80:
        interp.append(f"✅ La tasa de renovación del <b>{renovadas_pct:.1f}%</b> es saludable, superando el umbral del 80%.")
    top_ramo = df.groupby("RAMO_LIDER")["PRIMA NETA"].sum().idxmax() if not df.empty else "—"
    interp.append(f"🏆 El ramo con mayor prima en vencimiento es <b>{top_ramo}</b>.")
    interp.append(f"💰 La prima neta total en riesgo de no-renovación asciende a <b>{format_usd(prima_riesgo)}</b>.")

    for line in interp:
        story.append(Paragraph(f"• {line}", b_sty))
        story.append(Spacer(1, 5))

    # Top 10 vencimientos
    story.append(Spacer(1, 10))
    story.append(Paragraph("3.  Top 10 Pólizas por Prima en Vencimiento", h_sty))
    top10 = df.groupby(["POLIZA","AGENTE_CORTO","FECHA_VIGENCIA_HASTA"])["PRIMA NETA"].sum().reset_index()
    top10 = top10.sort_values("PRIMA NETA", ascending=False).head(10)
    rows = [["Póliza", "Agente", "Vence", "Prima Neta ($)"]]
    for _, r in top10.iterrows():
        rows.append([str(r["POLIZA"]), r["AGENTE_CORTO"][:30],
                     str(r["FECHA_VIGENCIA_HASTA"].date()), f"${r['PRIMA NETA']:,.2f}"])
    vtbl = Table(rows, colWidths=[2.5*cm, 7.5*cm, 3*cm, 3*cm])
    vtbl.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),sec), ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"), ("FONTSIZE",(0,0),(-1,-1),8),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,light]),
        ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#DDD")),
        ("LEFTPADDING",(0,0),(-1,-1),8), ("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),5), ("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    story.append(vtbl)
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CCC")))
    story.append(Paragraph("Documento generado automáticamente · Uso interno exclusivo",
                            ParagraphStyle("ft", parent=styles["Normal"],
                                           fontSize=7, textColor=colors.HexColor("#AAA"), alignment=1)))
    doc.build(story)
    return buf.getvalue()
