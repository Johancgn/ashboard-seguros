import pandas as pd
import streamlit as st
from io import BytesIO

BUDGET = {
    "CUENCA":    {1:8768.84,  2:13868.36, 3:24829.41, 4:20140.19, 5:17654.90,
                  6:12895.35, 7:19765.05, 8:19202.35, 9:23610.21, 10:21804.86, 11:20656.00, 12:17185.98},
    "GUAYAQUIL": {1:18284.89, 2:15150.94, 3:21300.74, 4:60780.92, 5:45343.16,
                  6:22523.95, 7:38425.69, 8:38805.31, 9:39648.90, 10:31634.76, 11:40070.70, 12:45469.70},
    "MANTA":     {1:9112.97,  2:11490.26, 3:28052.09, 4:12705.32, 5:24697.46,
                  6:13339.27, 7:16376.93, 8:24169.71, 9:15452.42, 10:30112.41, 11:22610.72, 12:20735.30},
    "QUITO":     {1:484953.68,2:698658.60,3:590157.90,4:561392.83,5:641856.33,
                  6:683028.77,7:634541.45,8:651731.98,9:720046.79,10:1178614.27,11:714162.58,12:714109.02},
}

MONTH_NAMES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
               7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}

COLORS = {
    "primary":   "#0B3C8C",
    "secondary": "#1E5AA8",
    "accent":    "#4A90E2",
    "success":   "#16A34A",
    "danger":    "#DC2626",
    "gray":      "#6B7280",
    "bg":        "#F5F7FA",
    "white":     "#FFFFFF",
}

PLOTLY_PALETTE = ["#0B3C8C","#1E5AA8","#4A90E2","#7BB3F0","#B3D0F7","#2563EB","#1D4ED8","#3B82F6"]


@st.cache_data(show_spinner=False)
def load_data(file_bytes: bytes) -> pd.DataFrame:
    df = pd.read_excel(BytesIO(file_bytes), sheet_name="Detalle Producción")
    df.columns = df.columns.str.strip()
    df["FECHA_EMISION"]  = pd.to_datetime(df["FECHA DE EMISION"],  dayfirst=True, errors="coerce")
    df["FECHA_VIGENCIA_DESDE"] = pd.to_datetime(df["VIGENCIA DESDE"], dayfirst=True, errors="coerce")
    df["FECHA_VIGENCIA_HASTA"] = pd.to_datetime(df["VIGENCIA HASTA"], dayfirst=True, errors="coerce")
    df["MES"]  = df["FECHA_EMISION"].dt.month
    df["ANIO"] = df["FECHA_EMISION"].dt.year
    df["DIA"]  = df["FECHA_EMISION"].dt.day
    df["MES_NOMBRE"] = df["MES"].map(MONTH_NAMES)
    # Normalise SUCURSAL
    df["SUCURSAL"] = df["SUCURSAL"].str.strip().str.upper()
    # Short agent name
    df["AGENTE_CORTO"] = df["AGENTE"].str.split(" - ").str[-1].str.strip().str.title()
    df["AGENTE_CORTO"] = df["AGENTE_CORTO"].str[:45]
    # Ramo Lider = RAMO stripped
    df["RAMO_LIDER"] = df["RAMO"].str.strip().str.title()
    df["EJECUTIVO"] = df["EJECUTIVO COMERCIAL"].str.strip().str.upper()
    return df


def format_usd(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"${val/1_000_000:.2f}M"
    if abs(val) >= 1_000:
        return f"${val/1_000:.1f}K"
    return f"${val:,.0f}"


def delta_pct(current: float, prev: float) -> float | None:
    if prev and prev != 0:
        return (current - prev) / abs(prev) * 100
    return None
