import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# --- Configuración de la Página ---
st.set_page_config(page_title="Generador de Citas", page_icon="🚚")

st.title("🚚 Generador de Citas WhatsApp")
st.write("Sube tu archivo Excel o CSV para generar el mensaje.")

# --- Cargar Archivo ---
uploaded_file = st.file_uploader("Elige un archivo", type=['csv', 'xlsx'])

if uploaded_file is not None:
    try:
        # Detectar tipo de archivo
        if uploaded_file.name.endswith('.csv'):
            try:
                df = pd.read_csv(uploaded_file)
            except:
                df = pd.read_csv(uploaded_file, sep=';')
        else:
            df = pd.read_excel(uploaded_file)

        # Limpiar columnas
        df.columns = df.columns.str.strip()

        # --- Lógica del Negocio ---
        
        # Filtrar V1 (buscando en la última columna)
        col_vuelta = df.columns[-1]
        df = df[df.iloc[:, -1].astype(str).str.strip() == 'V1']

        if df.empty:
            st.error("No se encontraron filas con 'V1'.")
        else:
            # Preparar fechas
            manana = datetime.now() + timedelta(days=1)
            fecha_manana = manana.strftime("%d-%m-%Y")

            # Construir mensaje
            mensaje_final = []
            mensaje_final.append(f"*Hola equipo de valorados, muy buenas tardes.*")
            mensaje_final.append(f"*A continuación la citación para el día de mañana {fecha_manana}:*")
            mensaje_final.append("") 

            # Agrupar
            if 'ORIGEN' in df.columns:
                grupos = df.groupby('ORIGEN')
            else:
                grupos = df.groupby(df.columns[0])

            for origen, datos in grupos:
                mensaje_final.append(f"📍 *ORIGEN: {origen}*")
                
                for index, row in datos.iterrows():
                    conductor = str(row.get('CONDUCTOR', 'S/D')).title()
                    asistente = row.get('ASISTENTE')
                    patente = str(row.get('PATENTE', 'S/D')).upper()
                    hora_carga_str = str(row.get('HORA CARGA', '00:00'))

                    if pd.isna(asistente) or str(asistente).strip() == '' or str(asistente) == 'nan':
                        asistente_str = "Sin Asistente"
                    else:
                        asistente_str = str(asistente).title()

                    # Calcular hora
                    try:
                        hora_obj = pd.to_datetime(hora_carga_str, format='%H:%M:%S').time()
                    except:
                        try:
                            hora_obj = pd.to_datetime(hora_carga_str, format='%H:%M').time()
                        except:
                            hora_obj = None

                    hora_presentacion = "E/R"
                    hora_carga_fmt = hora_carga_str
                    
                    if hora_obj:
                        dt_full = datetime.combine(datetime.today(), hora_obj)
                        dt_presentacion = dt_full - timedelta(hours=1)
                        hora_presentacion = dt_presentacion.strftime("%H:%M")
                        hora_carga_fmt = dt_full.strftime("%H:%M")

                    bloque = (
                        f"🚚 *{conductor} / {asistente_str} / {patente}*\n"
                        f"🕒 Presentación MERSAN: {hora_presentacion} hrs | Carga: {hora_carga_fmt} hrs"
                    )
                    mensaje_final.append(bloque)
                    mensaje_final.append("")

            mensaje_final.append("Que tengan un excelente descanso! 🌙")
            
            # --- Resultado ---
            texto_completo = "\n".join(mensaje_final)
            
            st.success("✅ Mensaje Generado Exitosamente")
            
            # Caja de texto con botón de copiar integrado
            st.text_area("Copia el mensaje de aquí:", value=texto_completo, height=300)
            
            st.info("Tip: En el celular, mantén presionado el texto de arriba para seleccionar todo y copiar.")

    except Exception as e:
        st.error(f"Error al leer el archivo: {e}")