import streamlit as st
import pandas as pd
import urllib.parse
from datetime import datetime
import os

# Configuración de la página
st.set_page_config(page_title="Control de Ventas", layout="centered")
st.title("🚀 Sistema de Ventas y Cobranza")

ARCHIVO = "ventas_db.csv"

# Cargar datos
if os.path.exists(ARCHIVO):
    df = pd.read_csv(ARCHIVO)
else:
    df = pd.DataFrame(columns=["Fecha", "Cliente", "Telefono", "Producto", "Total", "Abonado", "Saldo", "Esquema"])

# --- MENÚ LATERAL ---
menu = st.sidebar.selectbox("Seleccione una opción", ["Nueva Venta", "Registrar Abono", "Ver Inventario/Saldos"])

# --- OPCIÓN 1: NUEVA VENTA ---
if menu == "Nueva Venta":
    st.subheader("📝 Registrar Nueva Venta")
    with st.form("form_venta"):
        cliente = st.text_input("Nombre del Cliente")
        tel = st.text_input("WhatsApp (ej: 521...)")
        prod = st.text_input("Producto")
        total = st.number_input("Precio Total", min_value=0.0)
        pago = st.number_input("Anticipo", min_value=0.0)
        esquema = st.selectbox("Plan de pagos", ["Exhibición", "Semanal", "Quincenal", "Mensual"])
        
        btn_guardar = st.form_submit_button("Guardar Venta y Generar Recibo")
        
    if btn_guardar:
        saldo = total - pago
        nueva_fila = pd.DataFrame([[datetime.now().strftime("%d/%m/%Y"), cliente, tel, prod, total, pago, saldo, esquema]], 
                                  columns=df.columns)
        df = pd.concat([df, nueva_fila], ignore_index=True)
        df.to_csv(ARCHIVO, index=False)
        
        # Crear Link de WhatsApp
        msg = f"*🧾 COMPROBANTE*\n*Cliente:* {cliente}\n*Producto:* {prod}\n*Total:* ${total}\n*Abono:* ${pago}\n*Saldo:* ${saldo}"
        url = f"https://wa.me/{tel}?text={urllib.parse.quote(msg)}"
        st.success(f"Venta guardada. Saldo: ${saldo}")
        st.link_button("Enviar por WhatsApp 📲", url)

# --- OPCIÓN 2: ABONOS ---
elif menu == "Registrar Abono":
    st.subheader("💵 Registrar Abono")
    nombre_buscado = st.selectbox("Seleccione Cliente", df[df['Saldo'] > 0]['Cliente'].unique())
    monto_abono = st.number_input("Monto del Abono", min_value=0.0)
    
    if st.button("Aplicar Abono"):
        idx = df[df['Cliente'] == nombre_buscado].index[-1]
        df.at[idx, 'Abonado'] += monto_abono
        df.at[idx, 'Saldo'] -= monto_abono
        df.to_csv(ARCHIVO, index=False)
        st.success(f"Abono aplicado. Nuevo saldo: ${df.at[idx, 'Saldo']}")

# --- OPCIÓN 3: VER DATOS ---
elif menu == "Ver Inventario/Saldos":
    st.subheader("📊 Historial de Ventas")
    st.dataframe(df)