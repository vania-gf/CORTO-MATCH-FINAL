# Importamos las librerias que utilizaremos en nuestros códigos
import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import streamlit.components.v1 as components
from openpyxl import load_workbook

# Configuramos el nombre de la página
st.set_page_config(
    page_title="CORTOMATCH",
    page_icon="🎬",
    layout="wide"
)

### Opción 1: Menú vertical y título
with st.sidebar:
    opciones = option_menu("Menú: ",['MATCH', '¡CORTEN!'] , 
        icons=['film','joystick'], menu_icon="gear-fill", default_index=0,
        styles={
            "container": {"background-color": "#08183A"},
            "menu-title": {"color":"#FECDD3"},
            "menu-icon":{"color": "#FECDD3"},
            "icon":{"color":"#08183A"},
            "nav-link":{"color": "#9FB2D0"},
            "nav-link-selected":{"background-color": "#FECDD3", "color": "#08183A"},
        }
                          )
# Indicamos el título de la página y personalizamos el color, tamaño, ubicación. Del mismo modo, personalizamos la frase de bienvenida que va debajo del título
if opciones == 'MATCH':
    st.markdown("<h1 style='text-align: center; font-size: 250 px;color: #FBCED5'>CORTOMATCH</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;font-size: 18px;'>¡Bienvenido a la plataforma de recomendación de cortometrajes! Encuentra el corto ideal para tu tiempo libre, sin dejar historias a la mitad.</p>", unsafe_allow_html=True)

#Filtro
    datos= pd.read_excel("BASEDEDATOS.xlsx")
#Se quitan espacios invisibles de los nombres de las columnas
    datos.columns = datos.columns.str.strip()

#Cálculamos los minutos y el intervalo de cada corto
    lista_minutos = []
    lista_intervalos_calculados = []
#ANADIDO
    for duracion in datos["Duración"]:
        texto = str(duracion)
        numero = int(texto.split()[0])
        lista_minutos.append(numero)

        if numero <=10:
            lista_intervalos_calculados.append("2-10")
        elif numero <=20:
            lista_intervalos_calculados.append("11-20")
        elif numero <=30:
            lista_intervalos_calculados.append("21-30")
        else: 
            lista_intervalos_calculados.append("31-41")

    datos["minutos"] = lista_minutos
    datos["intervalos"] = lista_intervalos_calculados
# Creamos columna de dialogos limpia 
    lista_dialogos_limpios = []

    for texto in datos["Especificaciones"]:
        texto_minuscula = str(texto).lower()
        texto_minuscula = texto_minuscula.replace(" ", " ") # se quitan espacios dobles

        if "no contiene" in texto_minuscula or "sin diálogos" in texto_minuscula:
            lista_dialogos_limpios.append("Sin diálogos")
        elif "narración" in texto_minuscula:
            lista_dialogos_limpios.append("Con narración")
        else:
            lista_dialogos_limpios.append("Con diálogos")

#Guardamos la lista nueva como una columna en nuestra tabla
    datos["dialogo_limpio"]=lista_dialogos_limpios

# Links de Disney+ 
    hoja = load_workbook("BASEDEDATOS.xlsx").active 

    encabezados = []
    for celda in hoja[1]:
        encabezados.append(str(celda.value).strip())

    posicion_link = encabezados.index("Link plataforma")

    lista_links = []
    for fila in hoja.iter_rows(min_row=2):
        celda = fila[posicion_link]
        link = ""
        if celda.hyperlink is not None and celda.hyperlink.target is not None: 
            link = str(celda.hyperlink.target)
        elif celda.value is not None: 
            link = str(celda.value)
        lista_links.append(link.strip())

    if len(lista_links) == len(datos):
        datos["Link plataforma"] = lista_links

# SECCIÓN MATCH
    if opciones == "MATCH":         
        lista_genero = ["Cualquiera", "Drama", "Fantasía","Comedia", "Ciencia ficción", "Romance", "Documental", "La aventura de crecer", "Terror", "Deportes", "Supervivencia", "Baile", "Animación", "Musical", "Acción y aventura", "Crimen", "Animales y naturaleza", "Parodia", "Cine negro", "Amistad", "Héroes y heroínas"]
        lista_intervalos =["2-10","11-20","21-30","31-41"]
        lista_edades =["Cualquiera", "0+", "7+", "10+", "12+"]
        lista_dialogos =["Cualquiera", "Con diálogos","Sin diálogos", "Con narración"]
        lista_categorias = ["Cualquiera"] + list(datos["Categoria"].unique())

#FORMULARIO DE FILTRADO
    with st.form("filtro_cortos"):
        col1, col2, col3 = st.columns(3)
        with col1:
            intervalo_seleccionado = st.selectbox("**Tiempo disponible (min)**", lista_intervalos)
        with col2:
            genero_seleccionado = st.selectbox("**Género preferido**", lista_genero)
        with col3:
            edad_seleccionada = st.selectbox("**Clasificación por edad**", lista_edades)
    
        col4, col_5 = st.columns(2)
        with col4:
            dialogo_elegido = st.selectbox("**Especificaciones**", lista_dialogos)
        with col_5:
            categoria_elegida = st.selectbox("**Categoría**", lista_categorias)

        boton_buscar = st.form_submit_button("**RECOMENDAR CORTOS**", use_container_width=True)

#RESULTADOS DE BÚSQUEDA
    if boton_buscar: 
    # Cortos dentro del tiempo elegido
        cortos_tiempo=datos[datos["intervalos"] == intervalo_seleccionado]
    # Preferencias que haya elegido la persona
        cantidad_preferencias = 0
        if genero_seleccionado != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if edad_seleccionada != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if dialogo_elegido != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if categoria_elegida != "Cualquiera":
           cantidad_preferencias = cantidad_preferencias + 1

    # Le damos puntos a cada corto según coincida con las preferencias 
        lista_puntaje = []
        lista_cantidad_coincidencias = []
        lista_motivos = []

        for indice, corto in cortos_tiempo.iterrows():
            puntaje = 0 
            coincidencias = 0 
            motivos = ""

            if genero_seleccionado != "Cualquiera":
                if genero_seleccionado.lower() in str(corto["Género"]).lower():
                    puntaje = puntaje + 3
                    coincidencias = coincidencias + 1
                    motivos = motivos + "género, "

            if edad_seleccionada != "Cualquiera":
                if str(corto["Clasificación por edad"]).strip() == edad_seleccionada:
                    puntaje = puntaje + 2
                    coincidencias = coincidencias + 1
                    motivos = motivos + "edad, "

            if dialogo_elegido != "Cualquiera":
                if corto["dialogo_limpio"] == dialogo_elegido:
                    puntaje = puntaje + 2 
                    coincidencias = coincidencias + 1 
                    motivos = motivos + "diálogos, "

            if categoria_elegida != "Cualquiera":
                if str(corto["Categoria"]).strip() == categoria_elegida: 
                    puntaje = puntaje + 1 
                    coincidencias = coincidencias + 1 
                    motivos = motivos + "categoría, "

            lista_puntaje.append(puntaje)
            lista_cantidad_coincidencias.append(coincidencias)
            lista_motivos.append(motivos)

        resultado = cortos_tiempo.copy()
        resultado["puntaje"] = lista_puntaje
        resultado["coincidencias"] = lista_cantidad_coincidencias
        resultado["motivos"] = lista_motivos

    # Mezclamos al azar y luego ordenamos de mator a mejor puntuación  (si hay empateno, no saldrá siempre el mismo)
        resultado= resultado.sample(frac=1)
        resultado = resultado.sort_values("puntaje", ascending=False)

    # Nos quedamos con las 3 mejores recomendaciones 
        top3 = resultado.head(3)
    # Mensajes
        if len(top3) == 0:
            st.info("No hay cortometrajes para ese tiempo. Prueba con otro intervalo.")
        else: 
            st.subheader("Tus 3 mejores opciones")

            if cantidad_preferencias == 0:
                st.info("No elegiste preferencias, así que te mostramos 3 sugerencias al azar para tu tiempo disponible.")
            elif top3["puntaje"].max()== 0:
                st.warning("No hubo MATCH, pero estas son 3 sugerencias para ti.")

        #Mostrar cada corto 

            numero = 0
            for indice, corto in top3.iterrows():
                numero = numero + 1

                titulo = corto["Títulos"]
                minutos = corto["minutos"]
                edad = corto["Clasificación por edad"]
                categoria = corto["Categoria"]
                estreno = corto["Fecha de estreno"]
                genero = corto["Género"]
                especificaciones = corto["dialogo_limpio"]
                sinopsis = corto["Sinopsis"]
                cantidad = corto["coincidencias"]
                motivos = str(corto["motivos"])
                motivos = motivos[:-2]

           # Puntuación:
                puntuacion = corto["Puntuación"]
                numero_puntuacion = pd.to_numeric(puntuacion, errors="coerce")
                if pd.isnull(numero_puntuacion):
                    texto_puntuación = "Sin puntuación"
                else: 
                    texto_puntuación = "⭐" + str(int(numero_puntuacion)) + "/10"
            
                with st.container(border=True):
                    c1, c2, = st.columns([1, 3])

                    with c1:
                        url_portada = str(corto["Portada"]).strip()
                        if url_portada.startswith("http"):
                            st.markdown(
                                f"<img src='{url_portada}' style='width: 100%; aspect-ratio: 2 / 3; object-fit: contain; background-color:#f0f2f6; border-radius: 8px; '>",
                                unsafe_allow_html=True
                            )
                        else:
                            st.into("Sin portada")
            
                with c2: 
                    st.markdown(f"# **{titulo}**")

                    st.markdown(
                        f"**Duración:** {minutos} min' |"
                        f"**Edad:** {edad} |"
                        f"**Categoría:** {categoria} |"
                        f"**Estreno:** {estreno}"
                    )
                    st.markdown(f"**Género:** {genero} | **Diálogos:** {especificaciones}")
                    st.write(f"**Sinopsis:** {sinopsis}")

                    link = str(corto["Link plataforma"]).strip()
                    if link.startswith("http"):
                        st.link_button("Ver en Disney+", link)
                    
                    with st.expander("Ver ficha técnica completa"):
                        st.write(f"**Dirección:** {corto['Dirección']}")
                        st.write(f"**Elenco:** {corto['Elenco']}")
                        st.write(f"**Banda sonora:** {corto['Banda sonora']}")
                        st.write(f"**País:** {corto['País']}")
                        st.write(f"**Premios:** {corto['Premios']}")
    st.divider()

# Fila de g´raficos de barras
#ESTADISTICAS DEL CATALOGO
    st.markdown("<h2 style='text-align: center; font-size: 70px; color: #FECDD3;'>Estadísticas del catálogo CORTOMATCH</h2>", unsafe_allow_html=True)

    total_cortos = len(datos)
    duracion_promedio = round(datos["minutos"].mean(), 1)
    puntuaciones = pd.to_numeric(datos["Puntuación"], errors="coerce")
    puntuacion_promedio = round(puntuaciones.mean(), 1)

    a1, a2, a3 = st.columns(3)
    with a1: 
        with st.container(border=True):
            st.metric("Cortometrajes", total_cortos)
    with a2: 
        with st.container(border=True):
            st.metric("Duración promedio", f"{duracion_promedio} min")
    with a3: 
        with st.container(border=True):
            st.metric("Puntuación promedio", f"⭐ {puntuacion_promedio}/10")

    w1, w2, w3 = st.columns(3)
    with w1: 
            st.image("generos_seleccionados_sin_fondo.png")
    with w2: 
            st.image("duracion_intervalos_colores.png")
    with w3: 
            st.image("coleccion_periodos_sin_fondo.png")
# Gráficos circulares
    margen1, p1, p2, margen2 = st.columns([1, 2, 2, 1])
    with p1:
            st.image("distribucion_puntuaciones_sin_fondo.png")
    with p2: 
            st.image("para_cada_etapa_una_historia.png")

elif  opciones == '¡CORTEN!':
    st.markdown("<h1 style='text-align: center; font-size: 50 px; color: #FBCED5'>¡ADIVINA EL CORTO!</h1>", unsafe_allow_html=True)
    # Importamos la líbrería random
    import random

# Creamos una lista
    palabras_corto = ["Títulos"]

# Elegir palabra aleatoria de la lista creada previamente
palabra_secreta = random.choice(palabras_corto)

# Creamos una lista vacía para guardar los caracteres adivinados
letras_adivinadas = []

# Creamos dos variables donde se asignarán los intentos máximos y el número de intento en el que nos encontramos
intentos_maximos = 5
intentos = 0

# Con la función print() damos la bievenida al juego y le incamos al jugador cuántas letras debe adivinar.
print("¡Bienvenido al juego del Ahorcado!")
print("La palabra tiene", len(palabra_secreta), "letras.")

# Con el bucle while generamos iteraciones sobre los intentos que tiene el jugar tomando como punto límite los intentos máximos
while intentos < intentos_maximos:
    # Con el bucle for generamos una iteración de la letra adivinada según el contenido de la palabra secreta
    for letra in palabra_secreta:
        if letra in letras_adivinadas: # Evalúa si la letra actual ya ha sido adivinada
            print(letra, end=" ")
        else: # Si no se indica que esa letra aún está oculta
            print("_", end=" ")
    print()  # salto de línea

    intento = input("Adivina una letra: ")

    # Verifica que el jugador solo haya ingresado una caracter
    if len(intento) != 1:
        print("Por favor, ingresa una sola letra válida.")
        continue

    # Controla que el jugador no repita letras que ya ha probado
    if intento in letras_adivinadas:
        print("Ya adivinaste esa letra.")
        continue

    # Agrega la letra ingresada a la lista de letras ya jugadas
    letras_adivinadas.append(intento)

    # Si la letra está en la palabra, se felicita al jugador
    if intento in palabra_secreta:
        print("¡Bien hecho!")
    else: # Si no, se incrementa el contador de intentos fallidos, y se informa cuántos le quedan.
        intentos += 1
        print("Letra incorrecta. Te quedan", intentos_maximos - intentos, "intentos.")

    # Se asume inicialmente que el jugador sí ha adivinado toda la palabra.
    palabra_completa = True
    for letra in palabra_secreta: # Se recorre cada letra de la palabra secreta que el jugador debe adivinar.
        if letra not in letras_adivinadas: # Si alguna de las letras no ha sido adivinada aún, Se cambia el valor a False, porque la palabra aún no está completa
            palabra_completa = False
            break # Se usa break para salir del bucle inmediatamente, ya que con una sola letra faltante es suficiente para saber que no se ha ganado.

    if palabra_completa: # Si se logra adivinar la palabra, el juego se detendrá y se felicita al jugador
        print("¡Felicidades! Adivinaste la palabra:", palabra_secreta)
        break
else: # solo se ejecuta si el bucle termina de forma natural y no se logró adivinar la palabra y se agotó los intentos
    print("¡Has perdido!")
    print("La palabra era:", palabra_secreta)





