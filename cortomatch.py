# python -m venv .venv
# pip install Streamlit
# pip install streamlit_option_menu
# pip install streamlit.components.v1
# python -m streamlit hello
# python -m streamlit run PC4_trio.py


import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import streamlit.components.v1 as components

st.set_page_config(
    page_title="CORTOMATCH",
    page_icon="🎬",
    layout="wide"
)

st.markdown("<h1 style='text-align: center; font-size: 100 px;color: blue'>CORTOMATCH</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;font-size: 18px;'>¡Bienvenido a la plataforma de recomendación de cortometrajes! Encuentra el cortometraje ideal para tu tiempo libre sin dejar historias a la mitad.</p>", unsafe_allow_html=True)
st.divider()

### Opción 1: Menú vertical y título
with st.sidebar:
    opciones = option_menu("Selecciona una sección: ",['MATCH', 'DINÁMICA'] , 
        icons=['0-circle','1-circle'], menu_icon="filetype-py", default_index=0)

#Filtro
datos= pd.read_excel("BASE DE DATOS.xlsx")
#Se quitan espacios invisibles de los nombres de las columnas
datos.columns = datos.columns.str.strip()
#Creación de una columna para los diálogos
lista_dialogos_limpios=[]
#ANADIDO
datos["minutos"] = datos["Duración"].str.extract(r"(\d+)")[0].astype(float)

# Intervalos calculados (la columna "Intervalo" del Excel está dañada)
datos["intervalos"] = pd.cut(
    datos["minutos"],
    bins=[0, 10, 20, 30, 100],
    labels=["2-10", "11-20", "21-30", "31-41"]
).astype(str)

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

#MENÚS DESPLEGABLES
lista_generos =["Cualquiera"]
for fila_genero in datos["Género"]:
  generos_separados =str(fila_genero).split(",")
  for g in generos_separados:
    genero_limpio =g.strip()
    if genero_limpio not in lista_generos and genero_limpio != "" and genero_limpio != "nan":
      lista_generos.append(genero_limpio)
        
lista_intervalos =["2-10","11-20","21-30","31-41"]
lista_edades =["Cualquiera", "0+", "7+", "10+", "12+"]
lista_dialogos =["Cualquiera", "Con diálogos","Sin diálogos", "Con narración"]
lista_categorias = ["Cualquiera"] + list(datos["Categoria"].unique())

#FORMULARIO DE FILTRADO
st.subheader("Encuentra tu cortometraje ideal")
with st.form("filtro_cortos"):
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

#RESULTADOS DE BÚSQUEDA
if boton_buscar: 
    cortos=datos[datos["intervalos"] == intervalo_seleccionado]
    resultado = cortos

    if genero_seleccionado != "Cualquiera":
        resultado = resultado[resultado["Género"].str.contains(genero_seleccionado, case=False, na=False)]
    if edad_seleccionada != "Cualquiera":
        resultado = resultado[resultado["Clasificación por edad"] == edad_seleccionada]
    if dialogo_elegido != "Cualquiera":
        resultado = resultado[resultado["dialogo_limpio"] == dialogo_elegido]
    if categoria_elegida != "Cualquiera":
        resultado = resultado[resultado["Categoria"] == categoria_elegida]

    if len(resultado) > 0:
        st.success(f"¡Encontramos **{len(resultado)}** cortometrajes exactos para ti!")
        mostrar_df = resultado
    else: 
        st.warnign(f"No hubo coincidencia exacta con todos los filtros, pero aquí tienes **{len(cortos)}** opciones de{intervalo_seleccionado} min:")
        mostrar_df = cortos
        
    for indice, corto in mostrar_df.head(10).iterrows():
        with st.container(border=True):
            col1, col2 = st.columns([1, 3])
            
            with col1: 
                url_portada = str(corto["Portada"]).strip()
                if url_portada.startswith("http"):
                    st.image(url_portada, use_container_width=True)
                else:
                    st.into("Sin portada")
            
            with col2: 
                st.markdown(f"###{corto["Títulos"]}({corto["Duración"]})")
                st.markdown(
                    f"**Intervalo:**'{corto["intervalos"]}min' |"
                    f"**Edad:**'{corto["Clasificación por edad"]}' |"
                    f"**Categoría:**'{corto["Categoria"]}' |"
                    f"**Estreno:**'{corto["Fecha de estreno"]}"
                )
                st.markdown(f"**Género:**{corto["Género"]} | **Especificaciones:**{corto['Especificaciones']}")
                st.write(f"**Sinopsis:** {corto['Sinopsis']}")

                link = str(corto["Link plataforma"]).strip()
                if link.startswith("http"):
                    st.link_button("Ver en Disney+", link)
                    
                with st.expander("Ver ficha técnica completa"):
                    st.write(f"Dirección:**{corto['Dirección']}")
                    st.write(f"Elenco:**{corto['Elenco']}")
                    st.write(f"Banda sonora:**{corto['Banda sonora']}")
                    st.write(f"País:**{corto['País']}")
                    st.write(f"Premios:**{corto['Premios']}")
st.divider()
#GRÁFICOS ESTADÍSTICOS 
st.subheader("Estadísticas Generales del Catálogo")

