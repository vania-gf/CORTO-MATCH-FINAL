# python -m venv .venv
# pip install Streamlit
# pip install streamlit_option_menu
# pip install streamlit.components.v1
# python -m streamlit hello
# python -m streamlit run PC4_trio.py


import glob
import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import streamlit.components.v1 as components

### Opción 1: Menú vertical y título
with st.sidebar:
    opciones = option_menu("Selecciona una sección: ",['MATCH', 'DINÁMICA'] , 
        icons=['0-circle','1-circle'], menu_icon="filetype-py", default_index=0)

### Opción 2: Menú horizontal
#opciones_2 = option_menu(
  #  menu_title="Selecciona una sección: ", 
   # options=['Presentación', 'Experiencia', 'Gráficos'], 
  #  icons=['0-circle','1-circle', '2-circle'], 
  #  menu_icon="cast", default_index=0, orientation="horizontal")

st.set_page_config(
    page_title="CORTOMATCH",
    page_icon="🎬",
    layout="wide")
st.markdown("<h1 style='text-align: center; font-size: 100 px;color: blue'>CORTOMATCH</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;font-size: 18px;'>¡Bienvenido a la plataforma de recomendación de cortometrajes! Encuentra el cortometraje ideal para tu tiempo libre sin dejar historias a la mitad.</p>", unsafe_allow_html=True)
st.divider()

#Filtro

datos= pd.read_excel("BASE DE DATOS.xlsx")
#Se quitan espacios invisibles de los nombres de las columnas
datos.columns = datos.columns.str.strip()
#Creación de una columna para los diálogos
lista_dialogos_limpios=[]

for texto in datos["Especificaciones"]:
  texto_minuscula = str(texto).lower()

  if "no contiene" in texto_minuscula or "sin diálogos" in texto_minuscula:
    lista_dialogos_limpios.append("Sin diálogos")
  elif "narración" in texto_minuscula:
    lista_dialogos_limpios.append("Con narración")
  else:
    lista_dialogos_limpios.append("Con diálogos")

#Guardamos la lista nueva como una columna en nuestra tabla
datos["dialogo_limpio"]=lista_dialogos_limpios

st.subheader("Encuentra tu cortometraje ideal")

lista_generos =["Cualquiera"]
for fila_genero in datos["Género"]:
  generos_separados =str(fila_genero).split(",")
  for g in generos_separados:
    genero_limpio =g.strip()
    if genero_limpio not in lista_generos and genero_limpio !="":
      lista_generos.append(genero_limpio)
lista_intervalos =["2-5","6-10","11-20","21-41"]
lista_edades =["Cualquiera", "0+", "7+", "10+", "12+"]
lista_dialogos =["Cualquiera", "Con diálogos","Sin diálogos", "Con narración"]
lista_categorias = ["Cualquiera"] + list(datos["Categoría"].unique())
with st.form("barra_filtros"):
    col1, col2, col3 = st.columns(3)
    with col1:
        intervalo_seleccionado = st.selectbox("1. Tiempo disponible (min)", lista_intervalos)
    with col2:
        genero_seleccionado = st.selectbox("2. Género preferido", lista_generos)
    with col3:
        edad_seleccionada = st.selectbox("3. Clasificación por edad", lista_edades)
    col4, col_5 = st.columns(2)
    with col4:
        dialogo_elegido = st.selectbox("4. Preferencia de diálogos", lista_dialogos)
    with col_5:
        categoria_elegida = st.selectbox("5. Categoría", lista_categorias)

    boton_buscar = st.form_submit_button("Recomendar cortometrajes", use_container_width=True)
