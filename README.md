# 🛡️ Dashboard Ejecutivo de Producción y Vencimientos

Sistema interactivo de análisis comercial construido con **Streamlit** y **Plotly**.

---

## 📁 Estructura del proyecto

```
dashboard_seguros/
├── app.py                        ← Punto de entrada (Portal)
├── requirements.txt              ← Dependencias
└── pages_modules/
    ├── __init__.py
    ├── data_utils.py             ← Carga de datos, constantes, utilidades
    ├── produccion.py             ← Módulo Producción
    └── vencimientos.py           ← Módulo Vencimientos
```

---

## 🚀 Instalación y ejecución

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación

```bash
streamlit run app.py
```

La aplicación se abrirá automáticamente en `http://localhost:8501`

---

## 📊 Uso

1. Desde el **Portal** elige entre los dos dashboards.
2. **Carga el archivo Excel** `PRODUCCION_2026.xlsx` usando el botón de carga.
3. Usa los **filtros en la barra lateral** (Sucursal, Ramo Líder, Ejecutivo, Agente, Día).
4. Navega por **mes** usando los 12 botones temporales.
5. Genera un **informe PDF ejecutivo** con un clic.

---

## 💡 Presupuestos integrados

El sistema incluye los presupuestos 2026 para las 4 sucursales:
- **Cuenca**
- **Guayaquil**
- **Manta**
- **Quito**

---

## 🎨 Identidad visual

| Color             | Hex       | Uso                        |
|-------------------|-----------|----------------------------|
| Azul Corporativo  | `#0B3C8C` | Encabezados, botones clave |
| Azul Secundario   | `#1E5AA8` | Elementos de apoyo         |
| Azul Claro        | `#4A90E2` | Detalles, fills suaves     |
| Gris Oscuro       | `#333333` | Texto principal            |
| Blanco            | `#FFFFFF` | Fondo                      |

---

## 🔄 Actualización de datos

Simplemente carga un nuevo archivo `.xlsx` con la misma estructura.  
La aplicación procesa automáticamente el nuevo archivo y refresca todos los gráficos.

---

## 📋 Columnas requeridas en el Excel

El archivo debe contener la hoja **"Detalle Producción"** con al menos:

- `SUCURSAL`, `RAMO`, `AGENTE`, `EJECUTIVO COMERCIAL`
- `PRIMA NETA`, `POLIZA`, `ASEGURADO`
- `FECHA DE EMISION`, `VIGENCIA DESDE`, `VIGENCIA HASTA`
- `MOVIMIENTO`, `TIPO DE PRODUCCION`
