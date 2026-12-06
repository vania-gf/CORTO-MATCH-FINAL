# Importamos las librerias que utilizaremos en nuestros códigos
import pandas as pd # para poder trabajar con nuestros datos en las tablas
import random # nos permite elegir un corto al azar en nuestro juego
import streamlit as st # hace que podamos crear e interactuar con aplicaciones web
from streamlit_option_menu import option_menu # nos permite crear menús interactivos dentro de nuestra página
from openpyxl import load_workbook # hace que podamos abrir,cargar y modificar un archivo excel
import streamlit.components.v1 as components #Para visualizar los mapitas 

# Configuramos el nombre de la página. Indicamos el nombre y el ícono elegido
st.set_page_config(page_title="CORTOMATCH",page_icon="🎬", layout="wide")

#Configuramos el menú vertical y los títulos, ya que contamos con dos secciones. Tambien especificamos los colores que manejaremos en nuestra página para una mayor personalización.
with st.sidebar:
    opciones = option_menu("Menú: ",['MATCH', '¡CORTEN!'] , 
        icons=['film','joystick'], menu_icon="gear-fill", default_index=0,
        styles={ # Nos permite cambiar los colores del menú
            "container": {"background-color": "#08183A"},
            "menu-title": {"color":"#FECDD3"},
            "menu-icon":{"color": "#FECDD3"},
            "icon":{"color":"#08183A"},
            "nav-link":{"color": "#9FB2D0"},
            "nav-link-selected":{"background-color": "#FECDD3", "color": "#08183A"},
        }
                          )

#Leemos los datos de nuestra base de excel
    datos= pd.read_excel("BASEDEDATOS.xlsx")
# Quitamos los espacios invisibles que podrían haber al inicio o final de los nombres de nuestras columnas
    datos.columns = datos.columns.str.strip()

# Indicamos el título de la ventana principal y personalizamos el color, tamaño, ubicación. 
#Del mismo modo, personalizamos la frase de bienvenida que va debajo del título e imagen.
if opciones == 'MATCH':
    
    st.markdown("<h1 style='text-align: center; font-size: 95px;color: #FBCED5'>CORTOMATCH</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;font-size: 20px;'>¡Bienvenido a la plataforma de recomendación de cortometrajes! Encuentra el corto ideal para tu tiempo libre.</p>", unsafe_allow_html=True)
    st.image("cortomatch_banner_muy_delgado.png")

#Cálculamos los minutos y el intervalo de cada cortometraje
# Debido a que nuestros datos de la columna "Intervalo" fueron tomadas como fechas
#calculamos los intervalos desde la columna de "Duración".
    lista_minutos = []
    lista_intervalos_contados = []
# Añadimos el bucle for, ya que permite repetir un bloque de código por cada elemento de los datos de Duración.
    for duracion in datos["Duración"]: 
        texto = str(duracion)
        numero = int(texto.split()[0])
        lista_minutos.append(numero)
# Recurrimos a condicionales para controlar qué bloques de código se ejecutaran cuando los intervalos coincidan con el rango establecido.
        if numero <=10:
            lista_intervalos_contados.append("2-10")
        elif numero <=20:
            lista_intervalos_contados.append("11-20")
        elif numero <=30:
            lista_intervalos_contados.append("21-30")
        else: 
            lista_intervalos_contados.append("31-41")
# Guardamos las listas como columnas 
    datos["minutos"] = lista_minutos
    datos["intervalos"] = lista_intervalos_contados

# Creamos una columna de dialogos y los clasificamos en tres tipos
#ya que nuestra columna contenia textos un poco largos y no se adecuaban a lo que queriamos
#mostrar en nuestra barra de filtrado final
    lista_especificaciones_limpias = []
# Establecemos bucle for para los datos de Especificaciones. Se revisaran las condiciones(if, eleif, else) en cada vuelta del bucle.
    for texto in datos["Especificaciones"]:
        texto_minuscula = str(texto).lower() 
        texto_minuscula = texto_minuscula.replace(" ", " ") # se quitan espacios dobles

    # Establecemos las condiciones del blucle
        if "no contiene" in texto_minuscula or "sin diálogos" in texto_minuscula:
            lista_especificaciones_limpias.append("Sin diálogos")
        elif "narración" in texto_minuscula:
            lista_especificaciones_limpias.append("Con narración")
        else:
            lista_especificaciones_limpias.append("Con diálogos")

#Guardamos la lista nueva como una columna en nuestra tabla
    datos["dialogo_limpio"]=lista_especificaciones_limpias

# Carga el archivo de excel y selecciona la primera hoja del archivo para leer sus celdas
# Sacamos los links de los cortos en Disney+
# Openpyxl nos permite sacar la dirección de cada corto.
    hoja = load_workbook("BASEDEDATOS.xlsx").active 
    encabezados = []
    for celda in hoja[1]:
        encabezados.append(str(celda.value).strip())
        
# Indicamos la posición de los links en nuestra tabla 
    posicion_link = encabezados.index("Link plataforma")
# Creamos una lista para los links y recurrimos al buble for y a iter_rows, que recorre el archivo excel a partir de las fila 2 por (min_row=2) 
    lista_links = []
    for fila in hoja.iter_rows(min_row=2):
        celda = fila[posicion_link]
        link = ""
        if celda.hyperlink is not None and celda.hyperlink.target is not None: # Esta condición nos permite comprobar si la celda contiene un enlace que nos dirija a un sitio web.
            link = str(celda.hyperlink.target)
        elif celda.value is not None: 
            link = str(celda.value)  # si no hay una dirección, se usrá el texto de la celda
        lista_links.append(link.strip())
# Establecemos la condición que solo se reemplazara si la cantidad de links coincide con la 
#cantidad de filas de la tabla
    if len(lista_links) == len(datos):
        datos["Link plataforma"] = lista_links

# SECCIÓN MATCH
 # Configuramos las opciones disponibles para el sistema de recomendaciones.
    # Estas listas alimentan los filtros que utilizará el usuario
    # para encontrar cortometrajes según sus preferencias.

    lista_genero = ["Cualquiera", "Drama", "Fantasía", "Comedia", "Ciencia ficción", "Romance", "Documental", "La aventura de crecer", "Terror", "Deportes", "Supervivencia", "Baile", "Animación", "Musical", "Acción y aventura", "Crimen", "Animales y naturaleza", "Parodia", "Cine negro", "Amistad", "Héroes y heroínas"]

    # Intervalos de tiempo disponibles para realizar la búsqueda.
    lista_intervalos = ["2-10", "11-20", "21-30", "31-41"]

    # Clasificaciones de edad disponibles en el catálogo.
    lista_edades = ["Cualquiera", "0+", "7+", "10+", "12+"]

    # Preferencias relacionadas con las características de los diálogos.
    lista_dialogos = ["Cualquiera", "Con diálogos", "Sin diálogos", "Con narración"]

    # Obtenemos las técnicas existentes en el Excel sin repetir categorías.
    lista_tecnica = ["Cualquiera"] + list(datos["Técnica"].unique())

#Trabajos nuestro filtro de recomendaciones. 
#Establecemos 3 columnas para los primeros datos (tiempo disponible, género y rango de edad) y 2 columnas más para (especificaciones de los cortos y las categorías)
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
            tecnica_elegida = st.selectbox("**Ténica**", lista_tecnica)
# Incorporamos el botón de busqueda para la recomendación
        boton_buscar = st.form_submit_button("**RECOMENDAR CORTOS**", use_container_width=True)

#RESULTADOS DE BÚSQUEDA
# Esblecemos condicionales para los resultados de recomendación, solo si se presiona el botón 
    if boton_buscar: 
    # Para los cortos dentro del tiempo elegido. El tiempo es importante y obligatorio
    # solo se consideran los intervalos con los que contamos en nuestros datos
        cortos_tiempo=datos[datos["intervalos"] == intervalo_seleccionado]
    # Contamos cuántas preferencias eligió el usuario. No entran las opciones "Cualquiera"
        cantidad_preferencias = 0
        if genero_seleccionado != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if edad_seleccionada != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if dialogo_elegido != "Cualquiera":
            cantidad_preferencias = cantidad_preferencias + 1
        if tecnica_elegida != "Cualquiera":
           cantidad_preferencias = cantidad_preferencias + 1

    # Creamos un sistema de puntaje. 
    # Le damos puntos a cada corto si coincide con las preferencias seleccionadas por el usuario.
    # Creamos listas vacias para el conteo de los puntos, si las preferencias coinciden y cuáles
        lista_puntaje = []
        lista_cantidad_coincidencias = []
        lista_motivos = []
# iterrows() recorre fila por fila
        for indice, corto in cortos_tiempo.iterrows():
            puntaje = 0 
            coincidencias = 0 
            motivos = ""

            if genero_seleccionado != "Cualquiera":
                if genero_seleccionado.lower() in str(corto["Género"]).lower(): # lowe() nos permite ignorar mayúsculas y minúsculas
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

            if tecnica_elegida != "Cualquiera":
                if str(corto["Técnica"]).strip() == tecnica_elegida: 
                    puntaje = puntaje + 1 
                    coincidencias = coincidencias + 1 
                    motivos = motivos + "categoría, "

            lista_puntaje.append(puntaje)
            lista_cantidad_coincidencias.append(coincidencias)
            lista_motivos.append(motivos)
# Copiamos la tabla y añadimos las tres listas cmo columnas nuevas
# Copy() hace que no se modifiquen los datos de la tabla original
        resultado = cortos_tiempo.copy()
        resultado["puntaje"] = lista_puntaje
        resultado["coincidencias"] = lista_cantidad_coincidencias
        resultado["motivos"] = lista_motivos

    # Mezclamos al azar y luego ordenamos de mayor a menor puntuación  (si hay empate, no saldrá siempre el mismo)

        resultado= resultado.sample(frac=1)
        resultado = resultado.sort_values("puntaje", ascending=False)

    # Nos quedamos con las 3 mejores recomendaciones
    # Así ayudamos al usuario a decidir entre menos opciones pero que coinciden con sus preferencias
        top3 = resultado.head(3)
    # Establecemos mensajes según el resultado
        if len(top3) == 0:
            st.info("No ubicamos cortometrajes para ese tiempo. Prueba con otro intervalo.")
        else: 
            st.subheader("Tus 3 mejores opciones")

            if cantidad_preferencias == 0:
                st.info("No elegiste preferencias, así que te mostramos 3 sugerencias al azar para tu tiempo disponible.")
            elif top3["puntaje"].max()== 0:
                st.warning("No hubo MATCH, pero estas son 3 sugerencias para ti.")

        #Mostramos cada corto recomendado en una tarjeta 
            numero = 0 # el contador nos permite enumerar las opciones
            for indice, corto in top3.iterrows():
                numero = numero + 1
# Guardamos la información en variables 
                titulo = corto["Títulos"]
                minutos = corto["minutos"]
                edad = corto["Clasificación por edad"]
                tecnica = corto["Técnica"]
                estreno = corto["Fecha de estreno"]
                genero = corto["Género"]
                especificaciones = corto["dialogo_limpio"]
                sinopsis = corto["Sinopsis"]
                cantidad = corto["coincidencias"]
                motivos = str(corto["motivos"])
               
           # Puntuación:
                puntuacion = corto["Puntuación"]
                numero_puntuacion = pd.to_numeric(puntuacion, errors="coerce")
                if pd.isnull(numero_puntuacion):
                    texto_puntuación = "Sin puntuación"
                else: 
                    texto_puntuación = "⭐" + str(int(numero_puntuacion)) + "/10"
            #st.container crea una un marco alrededor de cada corto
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
                          # Mostramos un aviso cuando el cortometraje
                            # no tiene una imagen de portada disponible.
                            st.info("Sin portada")
            
                with c2: 
                    st.markdown(f"# **{titulo}**")
                    if cantidad_preferencias > 0 and cantidad > 0:
                        st.success(f"Coincide en {cantidad} de {cantidad_preferencias} preferencias: {motivos}")
                    # Añadimos los datos esenciales que deseamos que se observen en la recomendación de cada corto
                    st.markdown(
                        f"**Duración:** {minutos} min' |"
                        f"**Edad:** {edad} |"
                        f"**Técnica:** {tecnica} |"
                        f"**Estreno:** {estreno}"
                    )
                    st.markdown(f"**Género:** {genero} | **Diálogos:** {especificaciones}")
                    st.write(f"**Sinopsis:** {sinopsis}")
                #El botón solo aparecerá si el corto tiene un link correcto

                    link = str(corto["Link plataforma"]).strip()
                    if link.startswith("http"):
                        st.link_button("Ver en Disney+", link)
                # Indicamos que la ficha técnica se despliegue y contenga toda la información importante de cada corto.
                    with st.expander("Ver ficha técnica completa"):
                        st.write(f"**Dirección:** {corto['Dirección']}")
                        st.write(f"**Elenco:** {corto['Elenco']}")
                        st.write(f"**Banda sonora:** {corto['Banda sonora']}")
                        st.write(f"**País:** {corto['País']}")
                        st.write(f"**Premios:** {corto['Premios']}")
    st.divider()# incorporamos una división para añadir la información de los gráficos

# Fila de gráficos de barras
#ESTADISTICAS DEL CATALOGO
    st.markdown("<h2 style='text-align: center; font-size: 100 px; color: #FECDD3;'>Estadísticas del catálogo CORTOMATCH</h2>", unsafe_allow_html=True) # Añadimos el título de la sección

    total_cortos = len(datos)
    duracion_promedio = round(datos["minutos"].mean(), 1)
    puntuaciones = pd.to_numeric(datos["Puntuación"], errors="coerce")
    puntuacion_promedio = round(puntuaciones.mean(), 1)
# Ahora indicamos que la información general de nuestro catalogo aparezca en un contenedor con borde. De esta forma, se diferenciará la información más relevante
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

   # VISUALIZACIÓN DE LOS GRÁFICOS ESTADÍSTICOS DEL CATÁLOGO
     #Elegimos estas variables porque conectan directamente con el propósito de CORTOMATCH: ayudar a decidir qué ver según el tiempo real disponible y mostrar la identidad del catálogo.
     #El género importa porque define el tono o la emoción que busca el usuario en un momento dado; la duración es clave porque el usuario puede usar nuestra pagina en descansos breves o con mayor tiempo disponible 
     #y saber cuántos cortos caben en cada tramo de minutos ayuda a fijar expectativas.
     #Admemás, el periodo de estreno (desde 1929 hasta 2026) aporta valor cultural e histórico al evidenciar la evolución de los cortos de Disney, haciendo que explorar la página resulte más interesante.
        
    st.markdown("<p style='font-size: 100px; color: #FECDD3; text-align: center;'><b>Descubre qué vibra domina el catálogo: desde risas hasta mundos mágicos</b></p>", unsafe_allow_html=True)
    st.image("generos_representados_sin_fondo (2).png", use_container_width=True)
    st.caption("Muestra cuántos cortometrajes tiene cada género en el catálogo; animación y comedia concentran la mayor parte.")
    
    st.markdown("<p style='font-size: 100px; color: #FECDD3; text-align: center;'><b>⏳ ¿Poco tiempo o un break más largo? Mira cuántos cortos encajan en tu rutina</b></p>", unsafe_allow_html=True)
    st.image("duracion_intervalos_colores (1) (1).png", use_container_width=True)
    st.caption("Agrupa los cortos según su duración en minutos; la mayoría dura entre 2 y 10 minutos.")

    st.markdown("<p style='font-size: 100px; color: #FECDD3; text-align: center;'><b>🍿 Casi 100 años de historias en pocos minutos: mira en qué eras se estrenaron más títulos</b></p>", unsafe_allow_html=True) 
    st.image("coleccion_periodos_sin_fondo (1) (1).png", use_container_width=True)
    st.caption("Indica cuántos títulos se estrenaron en cada etapa histórica, desde 1929 hasta 2026.")

    # VISUALIZACIÓN DE LOS GRÁFICOS CIRCULARES
     #Consideramos relevantes la puntuación y la clasificación por edad porque orientan directamente la decisión del usuario según lo que valora o necesita al elegir un cortometraje.
     #La puntuación ayuda a identificar qué tan bien valorado está el catálogo en general (mostrando si predominan los títulos mejor calificados) y da confianza a quienes buscan algo de calidad asegurada.
     #Por su parte, la clasificación por edad es esencial para saber qué proporción del catálogo es apta para todo público o para públicos específicos, facilitando tanto a jóvenes como a padres o acompañantes elegir contenido adecuado y seguro en cuestión de segundos.
    
    st.markdown("<p style='font-size: 100px; color: #FECDD3; text-align: center;'><b>✨ ¿Vale la pena darle play? Descubre qué porcentaje de cortos alcanza las mejores notas</b></p>", unsafe_allow_html=True) 
    st.image("distribucion_puntuaciones_sin_fondo (1) (1).png", use_container_width=True)
    st.caption("Resume el porcentaje de cortometrajes según su rango de puntuación (de 0 a 10).")

    st.markdown("<p style='font-size: 100px; color: #FECDD3; text-align: center;'><b>🧸 Desde los más peques hasta públicos más grandes: así se reparte la edad recomendada en los cortos</b></p>", unsafe_allow_html=True) 
    st.image("grafico_clasificacion_sin_fondo.png", use_container_width=True)
    st.caption("Muestra el porcentaje de títulos por edad recomendada; la mayoría es apta para todo público (+0 años).")


    # PRIMER MAPA: DISTRIBUCIÓN DE CORTOMETRAJES POR PAÍSES
    # Incorporamos el mapa interactivo para identificar                                                                  
    # la procedencia geográfica de las producciones del catálogo.
    st.markdown(
        "<h2 style='text-align: center; font-size: 100 px; color: #FECDD3;'>"
        "🗺️ Distribución de cortometrajes por países</h2>",
        unsafe_allow_html=True
    )

    # Abrimos el archivo HTML generado previamente con el mapa.
    with open("mapa_cortossi.html", "r", encoding="utf-8") as mapa:
        html_content = mapa.read()

    # Insertamos el mapa interactivo dentro de Streamlit.
    components.html(html_content, height=600)

       # SEGUNDO MAPA: ESTUDIOS Y PRODUCTORAS AUDIOVISUALES
        # Presentamos la ubicación de los estudios de animación
    # y las productoras relacionadas con las producciones.
    st.markdown(
        "<h2 style='text-align: center; font-size: 100 px; color: #FECDD3;'>"
        "🎥 Estudios de animación y productoras audiovisuales</h2>",
        unsafe_allow_html=True
    )

    # Leemos el segundo archivo HTML que contiene el mapa.
    with open("mapa_compañías.html", "r", encoding="utf-8") as mapa:
        html_content = mapa.read()

    # Mostramos el mapa interactivo en la aplicación.
    components.html(html_content, height=600)


# Desarrollo de la segunda sección 
# Espacio interactivo para que el usuario participe

elif opciones == '¡CORTEN!':
    st.markdown("<h1 style='text-align: center; font-size: 70px; color: #FBCED5'>¡ADIVINA EL CORTO!</h1>", unsafe_allow_html=True)
    st.write("Adivina el título del corto. Si no lo logras, **¡TE LO RECOMENDAMOS!**")

    # Creamos una cadena de texto con las letras del abecedario
    abc = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
    intentos_total= 5 
    
    # Creamos una lista con los títulos de los cortos. Solo consideramos los títulos hasta 20 letras para que el juego no sea tan complejo
    palabras_corto = []
    for titulo_datos in datos["Títulos"]:
        titulo_datos = str(titulo_datos).strip()
        if len(titulo_datos) <=20:
            palabras_corto.append(titulo_datos)
            
# Aplicamos st.session_state ya que permite guardar los datos del juego entre interacciones
    if "palabra_secreta" not in st.session_state:
        titulos_corto = []
        for titulo_datos in datos["Títulos"]:
            titulo_datos = str(titulo_datos).strip()
            if len(titulo_datos) <=20:
                titulos_corto.append(titulo_datos)
        st.session_state["palabra_secreta"] = random.choice(titulos_corto)
        # Indicamos que se elija una palabra secreta aleatoria de la lista creada
        st.session_state["letras_adivinadas"] = []
        # El número de intentos fallidos
        st.session_state["intentos"] = 0 
    
    palabra_secreta = st.session_state["palabra_secreta"]
    letras_adivinadas = st.session_state["letras_adivinadas"]
    intentos = st.session_state["intentos"]
    
    #Creamos una copia de las letras en mayusculas y sin tildes para que no haya problemas
    palabra_original = palabra_secreta.upper()
    palabra_limpia = palabra_original
    for con_tilde, sin_tilde in [("Á", "A"), ("É","E"), ("Í","I"), ("Ó","O"), ("Ú","U")]:
        palabra_limpia = palabra_limpia.replace(con_tilde, sin_tilde)
    
    #Contamos cúantas letras se debe adivinar 
    cantidad_letras = 0
    for letra in palabra_limpia:
        if letra in abc:
            cantidad_letras = cantidad_letras + 1

    #Comprobamos si el usuario ya adivinó todas las letras del título 
    
    palabra_completa = True 
    for letra in palabra_limpia: 
        if letra in abc and letra not in letras_adivinadas: 
            palabra_completa = False 
            break 
    #Vemos si el usuario completó o agotó sus intentos 
    juego_terminado = palabra_completa or intentos >= intentos_total 

    #Guardamos el estado del juego antes de que el usuario de sus intentos para identificar 
    #si la partida termina después de ese intento 

    estado_anterior = juego_terminado

    #Luego, creamos una caja de texto para que el usuario pueda ingresar una letra 
    #Y si el usuario ya adivinó el título o agotó sus intentos, utilizamos disbled para 
    #que el jugador no ingrese más letras. 
    intento = st.text_input("Adivina una letra:", max_chars=1, disabled = juego_terminado) 

    #Creamos un botón que nos permitirá cpmprobar la letra ingresar 
    if st.button("comprobar letra", disabled = juego_terminado): 

#Comvertimos la letra ingresada a mayúscula para que la diferencia entre mayúsculas y minúculas 
#a la comparación con las letras del título. 
        
        intento = intento.upper().strip() 

#Comprobamos que el usuario haya ingresado una letra válida 
        if len(intento) != 1 or intento not in abc: 
            st.warning("Por favor, ingresa una letra válida") 

#Y que la letra no haya sido utilizada anteriormente 
        elif intento in letras_adivinadas: 
            st.warning("Ya probaste esa letra")  

#Si la letras es válida y todavía no se ha utilizado, la agregamos a nustra lista de letras adicinadas 
        else: 
            letras_adivinadas.append(intento) 
    #Comprobamos si la letra ingresada pertenece pertenece al título del corto 
            
            if intento in palabra_limpia: 
                st.success("¡Bien hecho!") 
    #Si la letra no pertenece al título, aumentamos el número de intentod fallidos y 
    #guardamos el valor 
            
            else: 
                intentos = intentos + 1 
                st.session_state["intentos"] = intentos 
                st.error("¡Letra incorrecta!") 
        
    # Establecemos lo que se mostrará en pantalla
    letras_mostradas = []
    for i in range(len(palabra_limpia)):
        letra = palabra_limpia[i]
        if letra in abc and letra not in letras_adivinadas:
            letras_mostradas.append("_")
        else:
            letras_mostradas.append(palabra_original[i])
    palabra_mostrada = " ".join(letras_mostradas)
    
    palabra_completa = "_" not in letras_mostradas
    sin_intentos = intentos >= intentos_total
    juego_terminado = palabra_completa or sin_intentos

    #Se acuerdan de las variables estado_anterior que creamos más arriba? Pues, la utilizaremos 
    #para comparar el estado del juego antes y después del intento del usuario (lo que ya dije). 
    #Si ambos valores son diferentes, significa que el usuario acaba de ganar o perder la partida 
    #Por eso, usamos st.rerun() para volver a ejecutar el código y desactivar la caja de texto y 
    #el botón 

    if estado_anterior != juego_terminado: 
        st.rerun() 
        
    # Indicamos que se de una pista al usuario
    fila_corto = datos[datos["Títulos"].astype(str).str.strip() == palabra_secreta].iloc[0]
    st.caption(f"**Pista:** {fila_corto['Género']}")
    
    st.markdown(
        f"<div style='text-align: center; font-size: 34px; letter-spacing: 4px; white-space: pre-wrap; color:#FFCED4;'>{palabra_mostrada}</div>", unsafe_allow_html=True)
    st.write(f"El título tiene {cantidad_letras} letras. Te quedan {intentos_total - intentos} intentos.")
    
    # Al finalizar se muestra la recomendación del corto
    if juego_terminado:
        if palabra_completa:
            st.success(f"¡Felicidades! Adivinaste el título:{palabra_secreta}. Si aún no lo viste, aquí lo tienes.")
        else: 
            st.error(f"¡Has perdido! El corto era {palabra_secreta}. ¡Te lo recomendamos!")
    
        nombre_link = "Link"
        if "Link" not in datos.columns:
            nombre_link = "Link plataforma"
            link = str(fila_corto["Link plataforma"]).strip()
    
        with st.container(border=True):
            col1, col2 = st.columns([1,3])
            with col1:
                url_portada = str(fila_corto["Portada"]).strip()
                if url_portada.startswith("http"):
                    st.image(url_portada)
                else:
                    st.info("Sin portada")
            with col2:
                st.markdown(f"**{palabra_secreta}**")
                st.markdown(f"**Género:** {fila_corto['Género']}")
                st.write(f"**Sinopsis:** {fila_corto['Sinopsis']}")
                link = str(fila_corto[nombre_link]).strip()
                if link.startswith("http"):
                    st.link_button("Ver en Disney+", link) 
        #Creamos un botón para que el usuario pueda iniciar una nueva partida 
        if st.button("Volver a jugar"): #Creamos el botón 
            st.session_state["palabra_secreta"] = random.choice(palabras_corto) #Usamos otra vez el random.choice para que se escoga otro corto
            st.session_state["letras_adivinadas"] = [] #Tenemos que vaciar la lista de letras ya adivinadas 
            st.session_state["intentos"] = 0  #Tenemos que reestablecer a 0 los intentos para que haya otra vez 5 intentos 
            st.rerun() #Y con esto volvemos a ejecutar el programa 

