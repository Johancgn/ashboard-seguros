import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .data_utils import (
    load_data, BUDGET, MONTH_NAMES, COLORS, PLOTLY_PALETTE,
    format_usd, delta_pct
)

# ─── Plotly layout defaults ────────────────────────────────────────────────────
LAYOUT = dict(
    font_family="Inter, sans-serif",
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=16, r=16, t=36, b=16),
    colorway=PLOTLY_PALETTE,
)


def render():
    # ── Back button ──────────────────────────────────────────────────────────
    st.markdown("""
    <style>
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 0 !important; max-width: 100% !important; }
    </style>
    """, unsafe_allow_html=True)

    # Header
    st.markdown("""
    <div style="background:linear-gradient(90deg,#0B3C8C,#1E5AA8);
         padding:16px 36px;display:flex;align-items:center;gap:20px;
         position:sticky;top:0;z-index:999;">
      <span style="color:white;font-size:1.3rem;">📊</span>
      <span style="color:white;font-size:1.2rem;font-weight:600;">Dashboard de Producción</span>
    </div>
    """, unsafe_allow_html=True)

    col_back, _ = st.columns([1, 9])
    with col_back:
        if st.button("← Portal", key="back_prod"):
            st.session_state.page = "portal"
            st.rerun()

    # ── Data upload ───────────────────────────────────────────────────────────
    with st.expander("📂  Cargar archivo de producción (.xlsx)", expanded=not bool(st.session_state.get("prod_bytes"))):
        uploaded = st.file_uploader("Selecciona el archivo PRODUCCION_2026.xlsx",
                                    type=["xlsx"], key="prod_upload")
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
          <p style="color:white;font-size:1rem;font-weight:600;margin:0;">🔍 Filtros</p>
        </div>
        """, unsafe_allow_html=True)

        sucursales = ["Todas"] + sorted(df_raw["SUCURSAL"].dropna().unique().tolist())
        sel_suc = st.selectbox("Sucursal", sucursales)

        ramos = ["Todos"] + sorted(df_raw["RAMO_LIDER"].dropna().unique().tolist())
        sel_ramo = st.selectbox("Ramo Líder", ramos)

        ejecutivos = ["Todos"] + sorted(df_raw["EJECUTIVO"].dropna().unique().tolist())
        sel_ejec = st.selectbox("Ejecutivo Comercial", ejecutivos)

        agentes = ["Todos"] + sorted(df_raw["AGENTE_CORTO"].dropna().unique().tolist())
        sel_agente = st.selectbox("Agente", agentes)

        dias = ["Todos"] + sorted([str(d) for d in df_raw["DIA"].dropna().unique()])
        sel_dia = st.selectbox("Día", dias)

    # ── Month navigation ──────────────────────────────────────────────────────
    if "sel_month" not in st.session_state:
        st.session_state["sel_month"] = 0  # 0 = Todo

    st.markdown("<div style='padding:0 36px;'>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.82rem;color:#888;font-weight:600;letter-spacing:0.5px;margin-bottom:6px;'>PERÍODO</p>", unsafe_allow_html=True)

    available_months = sorted(df_raw["MES"].dropna().unique().astype(int).tolist())
    month_cols = st.columns(13)
    btn_style_active   = "background:#0B3C8C;color:white;border-radius:8px;"
    btn_style_inactive = "background:white;color:#0B3C8C;border:1px solid #0B3C8C;border-radius:8px;"

    with month_cols[0]:
        if st.button("Todo", key="m_todo", use_container_width=True):
            st.session_state["sel_month"] = 0
    for i, (col, m) in enumerate(zip(month_cols[1:], range(1, 13))):
        with col:
            lbl = MONTH_NAMES[m][:3]
            disabled = m not in available_months
            if st.button(lbl, key=f"m_{m}", use_container_width=True, disabled=disabled):
                st.session_state["sel_month"] = m

    sel_month = st.session_state["sel_month"]

    # ── Apply filters ─────────────────────────────────────────────────────────
    df = df_raw.copy()
    if sel_month != 0:
        df = df[df["MES"] == sel_month]
    if sel_suc != "Todas":
        df = df[df["SUCURSAL"] == sel_suc]
    if sel_ramo != "Todos":
        df = df[df["RAMO_LIDER"] == sel_ramo]
    if sel_ejec != "Todos":
        df = df[df["EJECUTIVO"] == sel_ejec]
    if sel_agente != "Todos":
        df = df[df["AGENTE_CORTO"] == sel_agente]
    if sel_dia != "Todos":
        df = df[df["DIA"] == int(sel_dia)]

    # ── KPI metrics ───────────────────────────────────────────────────────────
    prima_neta = df["PRIMA NETA"].sum()
    polizas    = df["POLIZA"].nunique()
    agentes_n  = df["AGENTE_CORTO"].nunique()

    # Month-over-month delta
    if sel_month != 0 and sel_month > 1:
        df_prev = df_raw[df_raw["MES"] == sel_month - 1]
        if sel_suc != "Todas":
            df_prev = df_prev[df_prev["SUCURSAL"] == sel_suc]
        prev_prima = df_prev["PRIMA NETA"].sum()
        mom_delta = delta_pct(prima_neta, prev_prima)
    else:
        mom_delta = None

    # Budget
    if sel_month != 0:
        if sel_suc == "Todas":
            budget = sum(BUDGET.get(s, {}).get(sel_month, 0) for s in BUDGET)
        else:
            budget = BUDGET.get(sel_suc, {}).get(sel_month, 0)
        cumplimiento = (prima_neta / budget * 100) if budget else None
    else:
        budget, cumplimiento = None, None

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    k1, k2, k3, k4, k5 = st.columns(5)

    def kpi(col, label, value, delta=None, prefix=""):
        delta_html = ""
        if delta is not None:
            cls = "pos" if delta >= 0 else "neg"
            arrow = "▲" if delta >= 0 else "▼"
            delta_html = f'<div class="metric-delta {cls}">{arrow} {abs(delta):.1f}% vs mes anterior</div>'
        col.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{prefix}{value}</div>
          {delta_html}
        </div>
        """, unsafe_allow_html=True)

    with k1:
        kpi(k1, "Prima Neta", format_usd(prima_neta), delta=mom_delta)
    with k2:
        kpi(k2, "Pólizas Emitidas", f"{polizas:,}")
    with k3:
        kpi(k3, "Agentes Activos", str(agentes_n))
    with k4:
        if budget:
            kpi(k4, "Presupuesto", format_usd(budget))
        else:
            kpi(k4, "Presupuesto", "N/D (anual)")
    with k5:
        if cumplimiento is not None:
            cls = "pos" if cumplimiento >= 80 else "neg"
            arrow = "✅" if cumplimiento >= 100 else ("⚠️" if cumplimiento >= 60 else "❌")
            k5.markdown(f"""
            <div class="metric-card">
              <div class="metric-label">% Cumplimiento</div>
              <div class="metric-value" style="color:{'#16A34A' if cumplimiento>=80 else '#DC2626'}">
                {cumplimiento:.1f}%
              </div>
              <div class="metric-delta">{arrow} vs presupuesto mensual</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            kpi(k5, "% Cumplimiento", "Ver mes")

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown("<p class='section-title'>📈 Análisis de Producción</p>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    # Bar chart – production by period
    with c1:
        grp = "DIA" if sel_month != 0 else "MES"
        lbl = "Día" if sel_month != 0 else "Mes"
        bar_data = df.groupby(grp)["PRIMA NETA"].sum().reset_index()
        if grp == "MES":
            bar_data["MES_NOMBRE"] = bar_data["MES"].map(MONTH_NAMES)
            x_col = "MES_NOMBRE"
        else:
            x_col = grp
        fig = px.bar(bar_data, x=x_col, y="PRIMA NETA", title=f"Prima Neta por {lbl}",
                     color_discrete_sequence=[COLORS["primary"]])
        fig.update_layout(**LAYOUT, title_font_size=13, height=300)
        fig.update_traces(marker_line_width=0)
        fig.update_yaxes(tickprefix="$", tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)

    # Line chart – daily trend
    with c2:
        trend = df.groupby("FECHA_EMISION")["PRIMA NETA"].sum().reset_index()
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=trend["FECHA_EMISION"], y=trend["PRIMA NETA"],
            mode="lines+markers", line=dict(color=COLORS["secondary"], width=2),
            marker=dict(size=5, color=COLORS["primary"]),
            fill="tozeroy", fillcolor="rgba(74,144,226,0.08)"
        ))
        fig2.update_layout(**LAYOUT, title="Tendencia Diaria de Producción",
                           title_font_size=13, height=300)
        fig2.update_yaxes(tickprefix="$", tickformat=",.0f")
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)

    # Top 10 agents
    with c3:
        top10 = (df.groupby("AGENTE_CORTO")["PRIMA NETA"].sum()
                   .sort_values(ascending=True).tail(10).reset_index())
        fig3 = px.bar(top10, x="PRIMA NETA", y="AGENTE_CORTO", orientation="h",
                      title="Top 10 Agentes por Prima Neta",
                      color_discrete_sequence=[COLORS["accent"]])
        fig3.update_layout(**LAYOUT, title_font_size=13, height=340)
        fig3.update_xaxes(tickprefix="$", tickformat=",.0f")
        fig3.update_yaxes(title=None)
        st.plotly_chart(fig3, use_container_width=True)

    # Ramo Lider donut
    with c4:
        ramo_data = (df.groupby("RAMO_LIDER")["PRIMA NETA"].sum()
                       .sort_values(ascending=False).head(10).reset_index())
        fig4 = px.pie(ramo_data, values="PRIMA NETA", names="RAMO_LIDER",
                      title="Distribución por Ramo Líder",
                      color_discrete_sequence=PLOTLY_PALETTE, hole=0.42)
        fig4.update_layout(**LAYOUT, title_font_size=13, height=340,
                           legend=dict(font_size=10))
        fig4.update_traces(textinfo="percent+label", textfont_size=9)
        st.plotly_chart(fig4, use_container_width=True)

    c5, c6 = st.columns(2)

    # Movimiento
    with c5:
        mov = df.groupby("MOVIMIENTO")["PRIMA NETA"].sum().reset_index()
        fig5 = px.bar(mov.sort_values("PRIMA NETA", ascending=False),
                      x="MOVIMIENTO", y="PRIMA NETA",
                      title="Prima Neta por Tipo de Movimiento",
                      color_discrete_sequence=[COLORS["secondary"]])
        fig5.update_layout(**LAYOUT, title_font_size=13, height=300,
                           xaxis_tickangle=-25)
        fig5.update_yaxes(tickprefix="$", tickformat=",.0f")
        st.plotly_chart(fig5, use_container_width=True)

    # Cumplimiento por sucursal (month specific)
    with c6:
        if sel_month != 0:
            rows = []
            for suc, monthly in BUDGET.items():
                real = df[df["SUCURSAL"] == suc]["PRIMA NETA"].sum() if sel_suc == "Todas" else (
                    df["PRIMA NETA"].sum() if sel_suc == suc else 0)
                bud  = monthly.get(sel_month, 0)
                pct  = (real / bud * 100) if bud else 0
                rows.append({"Sucursal": suc, "Real": real, "Presupuesto": bud, "Cumplimiento %": pct})
            comp_df = pd.DataFrame(rows)
            fig6 = go.Figure()
            fig6.add_trace(go.Bar(name="Presupuesto", x=comp_df["Sucursal"],
                                  y=comp_df["Presupuesto"],
                                  marker_color="rgba(11,60,140,0.18)", marker_line_width=0))
            fig6.add_trace(go.Bar(name="Prima Neta Real", x=comp_df["Sucursal"],
                                  y=comp_df["Real"],
                                  marker_color=COLORS["primary"], marker_line_width=0))
            fig6.update_layout(**LAYOUT, title="Presupuesto vs Real por Sucursal",
                                title_font_size=13, height=300, barmode="overlay",
                                legend=dict(font_size=10))
            fig6.update_yaxes(tickprefix="$", tickformat=",.0f")
            st.plotly_chart(fig6, use_container_width=True)
        else:
            # Annual bar by sucursal
            suc_data = df.groupby("SUCURSAL")["PRIMA NETA"].sum().reset_index()
            fig6 = px.bar(suc_data.sort_values("PRIMA NETA", ascending=False),
                          x="SUCURSAL", y="PRIMA NETA", title="Prima Neta por Sucursal",
                          color_discrete_sequence=[COLORS["primary"]])
            fig6.update_layout(**LAYOUT, title_font_size=13, height=300)
            fig6.update_yaxes(tickprefix="$", tickformat=",.0f")
            st.plotly_chart(fig6, use_container_width=True)

    # ── Data table ────────────────────────────────────────────────────────────
    st.markdown("<p class='section-title'>📄 Detalle de Registros</p>", unsafe_allow_html=True)
    show_cols = ["FECHA_EMISION","SUCURSAL","RAMO_LIDER","AGENTE_CORTO","EJECUTIVO",
                 "MOVIMIENTO","POLIZA","PRIMA NETA","ASEGURADO"]
    st.dataframe(
        df[show_cols].rename(columns={
            "FECHA_EMISION": "Fecha Emisión", "RAMO_LIDER": "Ramo Líder",
            "AGENTE_CORTO": "Agente", "EJECUTIVO": "Ejecutivo Comercial",
            "PRIMA NETA": "Prima Neta ($)"
        }).sort_values("Prima Neta ($)", ascending=False),
        use_container_width=True, height=340
    )

    # ── PDF Report button ─────────────────────────────────────────────────────
    st.markdown("<p class='section-title'>📑 Exportar Informe</p>", unsafe_allow_html=True)
    if st.button("📄  Elaborar Informe PDF", use_container_width=False):
        pdf_bytes = _generate_pdf(df, prima_neta, polizas, agentes_n,
                                  budget, cumplimiento, sel_month, sel_suc, mom_delta)
        st.download_button("⬇️  Descargar PDF", data=pdf_bytes,
                           file_name=f"informe_produccion_{MONTH_NAMES.get(sel_month,'anual')}.pdf",
                           mime="application/pdf")

    st.markdown("</div>", unsafe_allow_html=True)


# ─── PDF generator ─────────────────────────────────────────────────────────────
def _generate_pdf(df, prima_neta, polizas, agentes_n, budget, cumplimiento,
                  sel_month, sel_suc, mom_delta):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.units import cm
    from io import BytesIO
    import datetime

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    corporate_blue = colors.HexColor("#0B3C8C")
    secondary_blue = colors.HexColor("#1E5AA8")
    light_blue     = colors.HexColor("#EBF2FF")

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                 textColor=corporate_blue, fontSize=18, spaceAfter=4)
    sub_style   = ParagraphStyle("sub",   parent=styles["Normal"],
                                 textColor=colors.HexColor("#888888"), fontSize=9)
    h2_style    = ParagraphStyle("h2",    parent=styles["Heading2"],
                                 textColor=corporate_blue, fontSize=12, spaceBefore=14, spaceAfter=6)
    body_style  = ParagraphStyle("body",  parent=styles["Normal"],
                                 fontSize=9, leading=14, textColor=colors.HexColor("#333333"))

    period = MONTH_NAMES.get(sel_month, "Acumulado Anual")
    sucursal_txt = sel_suc if sel_suc != "Todas" else "Todas las sucursales"

    story = [
        Paragraph("🛡️  Informe Ejecutivo de Producción", title_style),
        Paragraph(f"Período: {period}  ·  Sucursal: {sucursal_txt}  ·  Generado: {datetime.date.today()}", sub_style),
        HRFlowable(width="100%", thickness=2, color=corporate_blue, spaceAfter=16),
        Paragraph("1.  Resumen de Métricas Clave", h2_style),
    ]

    kpis = [
        ["Indicador", "Valor"],
        ["Prima Neta Total", format_usd(prima_neta)],
        ["Pólizas Emitidas", f"{polizas:,}"],
        ["Agentes Activos", str(agentes_n)],
        ["Presupuesto Mensual", format_usd(budget) if budget else "N/D"],
        ["% Cumplimiento",  f"{cumplimiento:.1f}%" if cumplimiento else "N/D"],
        ["Variación vs Mes Anterior", f"{mom_delta:+.1f}%" if mom_delta else "N/D"],
    ]
    tbl = Table(kpis, colWidths=[9*cm, 6*cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), corporate_blue),
        ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, light_blue]),
        ("GRID",        (0,0), (-1,-1), 0.5, colors.HexColor("#DDDDDD")),
        ("LEFTPADDING",  (0,0), (-1,-1), 10),
        ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ("TOPPADDING",   (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0), (-1,-1), 6),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 14))

    # Interpretación
    story.append(Paragraph("2.  Interpretación de Tendencias", h2_style))
    interp = []
    if cumplimiento:
        if cumplimiento >= 100:
            interp.append(f"✅ Se alcanzó el <b>{cumplimiento:.1f}%</b> del presupuesto asignado para {period}, superando la meta.")
        elif cumplimiento >= 80:
            interp.append(f"⚠️ El cumplimiento del <b>{cumplimiento:.1f}%</b> está dentro del rango aceptable pero aún hay brecha con el objetivo.")
        else:
            interp.append(f"❌ El cumplimiento del <b>{cumplimiento:.1f}%</b> está por debajo del umbral mínimo. Se recomienda revisión de estrategia comercial.")
    if mom_delta:
        if mom_delta > 0:
            interp.append(f"📈 La prima neta creció un <b>{mom_delta:.1f}%</b> respecto al mes anterior, mostrando tendencia positiva.")
        else:
            interp.append(f"📉 La prima neta decreció un <b>{abs(mom_delta):.1f}%</b> respecto al mes anterior.")

    top_ramo = df.groupby("RAMO_LIDER")["PRIMA NETA"].sum().idxmax() if not df.empty else "—"
    top_agente = df.groupby("AGENTE_CORTO")["PRIMA NETA"].sum().idxmax() if not df.empty else "—"
    interp.append(f"🏆 El ramo con mayor producción es <b>{top_ramo}</b> y el agente líder es <b>{top_agente}</b>.")

    for line in interp:
        story.append(Paragraph(f"• {line}", body_style))
        story.append(Spacer(1, 5))

    # Top agents table
    story.append(Spacer(1, 10))
    story.append(Paragraph("3.  Top 10 Agentes por Prima Neta", h2_style))
    top10 = (df.groupby("AGENTE_CORTO")["PRIMA NETA"].sum()
               .sort_values(ascending=False).head(10).reset_index())
    agent_rows = [["#", "Agente", "Prima Neta ($)"]]
    for i, row in top10.iterrows():
        agent_rows.append([str(i+1), row["AGENTE_CORTO"], f"${row['PRIMA NETA']:,.2f}"])
    atbl = Table(agent_rows, colWidths=[1.5*cm, 10*cm, 4.5*cm])
    atbl.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), secondary_blue),
        ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 8),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, light_blue]),
        ("GRID",        (0,0), (-1,-1), 0.5, colors.HexColor("#DDDDDD")),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(atbl)

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CCCCCC")))
    story.append(Paragraph("Documento generado automáticamente · Uso interno exclusivo",
                            ParagraphStyle("footer", parent=styles["Normal"],
                                           fontSize=7, textColor=colors.HexColor("#AAAAAA"),
                                           alignment=1)))

    doc.build(story)
    return buf.getvalue()
