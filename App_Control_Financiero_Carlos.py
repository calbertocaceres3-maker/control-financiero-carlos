
import streamlit as st
import pandas as pd
import os
from datetime import datetime

FILE_NAME = "datos_financieros.csv"

st.set_page_config(page_title="Control Diario - Carlos", layout="centered")

st.title("💰 Control Financiero Diario")
st.write("Ingresá fecha, tipo, monto y detalle. Todo lo demás se calcula solo.")

# Crear archivo si no existe
if not os.path.exists(FILE_NAME):
    df_init = pd.DataFrame(columns=["Fecha","Tipo","Detalle","Monto"])
    df_init.to_csv(FILE_NAME, index=False)

# Cargar datos
df = pd.read_csv(FILE_NAME)

# Formulario de carga
with st.form("form_movimiento"):
    fecha = st.date_input("Fecha", datetime.today())
    tipo = st.selectbox("Tipo", ["Ingreso", "Gasto"])
    detalle = st.text_input("Detalle")
    monto = st.number_input("Monto", step=1000.0)
    submitted = st.form_submit_button("Guardar")

    if submitted:
        if tipo == "Gasto":
            monto = -abs(monto)
        else:
            monto = abs(monto)

        nuevo = pd.DataFrame([[fecha, tipo, detalle, monto]], 
                             columns=["Fecha","Tipo","Detalle","Monto"])
        df = pd.concat([df, nuevo], ignore_index=True)
        df.to_csv(FILE_NAME, index=False)
        st.success("Movimiento guardado correctamente")

# Mostrar datos
if not df.empty:
    df["Saldo Acumulado"] = df["Monto"].cumsum()
    st.subheader("Resumen General")
    ingresos = df[df["Tipo"]=="Ingreso"]["Monto"].sum()
    gastos = df[df["Tipo"]=="Gasto"]["Monto"].sum()
    saldo = df["Saldo Acumulado"].iloc[-1]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Ingresos", f"${ingresos:,.0f}")
    col2.metric("Total Gastos", f"${gastos:,.0f}")
    col3.metric("Saldo Actual", f"${saldo:,.0f}")

    st.subheader("Evolución del Saldo")
    st.line_chart(df["Saldo Acumulado"])

    st.subheader("Movimientos")
    st.dataframe(df.sort_values("Fecha", ascending=False))

    # ALERTA SIMPLE
    if saldo < 0:
        st.error("⚠ Atención: Estás en saldo negativo.")
    elif saldo < ingresos * 0.2:
        st.warning("⚠ Tu saldo es menor al 20% de tus ingresos acumulados.")

