import streamlit as st
import reed_solomon
import canal
import random
import time
from base_7 import base_7
import ascii_art

st.set_page_config(
    layout="wide"
)

st.title("Transmisor Reed-Solomon")
st.subheader("Por Salo-Ch")
st.markdown("**_Todo el código fue escrito por mí._**")

st.divider()

colset1, colset2 = st.columns(2)
with colset1:
    semilla = st.number_input("Semilla para el RNG:", step=1)
    random.seed(semilla)
    st.write(" ");
    st.write(" ");
    st.write(" ");
with colset2:
    limitar_letras = st.checkbox("Limitar letras por línea", True)
    l_por_linea = -1
    if limitar_letras:
        l_por_linea = st.slider("Letras por línea:", 1, 10, 8)

st.divider()

codificar = False

st.header("1. Capturar")

modo_mensaje = st.radio("Modo de Codificación", [
    "Codificación estándar",
    "Codificación extendida (todo valor Unicode válido menor a 7^3)",
    "Enviar letras aleatorias",
    'Enviar imagen como "ASCII Art"'
    ])
ascii = \
    modo_mensaje == "Codificación extendida (todo valor Unicode válido menor a 7^3)" or \
    modo_mensaje == 'Enviar imagen como "ASCII Art"'
is_ascii_art = modo_mensaje == 'Enviar imagen como "ASCII Art"'
mensajes_aleatorios = modo_mensaje == "Enviar letras aleatorias"



if not "mensaje" in st.session_state:
    st.session_state.mensaje = ""

mensaje = st.session_state.mensaje

pendiente = ""
if not is_ascii_art:
    col1_1, col1_2 = st.columns(2)
    with col1_1:
        if not mensajes_aleatorios:
            pendiente = st.text_input("Introduce tu mensaje: ")
        else:
            num_mensajes = st.number_input("Introduce el número de letras aleatorias a enviar:", value=100)
            pendiente = ""
            for i in range(num_mensajes):
                n = random.randint(0, 26)
                m = [base_7(n // 49), base_7(n // 7), base_7(n % 7)]
                pendiente += reed_solomon.nums_a_letra(m, ascii)
            
            st.text("Mensaje a enviar:")
            st.text(pendiente)
    with col1_2:
        st.text("");
        valido = True
        for m in pendiente:
            if not reed_solomon.es_caracter_valido(m, ascii):
                valido = False
                break
        if valido:
            st.success("Mensaje válido.")
        else:
            st.error("Mensaje inválido, los caracteres inválidos se mostrarán como huecos.")
else:
    col1_1, col1_2 = st.columns([1, 2])

    with col1_1:
        imagen = st.file_uploader("Sube una imagen", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=False)
        ancho = st.number_input("Ancho (px)", value=50)

        pendiente = ascii_art.convert_image_from_file(imagen, True, ancho)

        valido = True
        for m in pendiente:
            if not reed_solomon.es_caracter_valido(m, ascii):
                print(m, ord(m))
                valido = False
                break
        if valido:
            st.success("Mensaje válido.")
        else:
            st.error("Mensaje inválido, los caracteres inválidos se mostrarán como huecos.")

    with col1_2:
        st.code(pendiente, language=None)

    


if st.button("Capturar"):
    st.session_state.mensaje = pendiente
    mensaje = pendiente
    print("Mensaje capturado")
if mensaje != "":
    codificar = True


st.divider()

st.header("2. Codificar:")

col2_1, col2_2 = st.columns([2, 3])

with col2_1:
    st.subheader("2.1 Convertir a base 7:")
    
    M = reed_solomon.convertir_texto(mensaje, ascii)
    texto = ""

    for i in range(len(mensaje)):
        letra = mensaje[i]
        if letra == " ":
            letra = "'&nbsp;&nbsp;'"
        m = M[i]
        texto += "**" + letra + " &mdash;** "
        if m is None:
            texto += "inválido"
        else:
            for n in m:
                texto += str(n.valor) + " "
        texto += "&nbsp;&nbsp;&nbsp;"
        if limitar_letras and i % l_por_linea == l_por_linea - 1:
            texto += "\n\n"
    
    with st.expander("Mensaje convertido:", True):
        st.markdown(texto)

with col2_2:
    st.subheader("2.2 Codificar con Reed-Solomon:")
    
    C = reed_solomon.codificar(M)
    texto = ""

    for i in range(len(mensaje)):
        letra = mensaje[i].upper()
        if letra == " ":
            letra = "'&nbsp;&nbsp;'"

        c = C[i]
        
        texto += "**" + letra + " &mdash;** "
        if c is None:
            texto += "inválido"
        else:
            for n in c:
                texto += str(n.valor) + " "
        texto += "&nbsp;&nbsp;&nbsp;"
        if limitar_letras and i % l_por_linea == l_por_linea - 1:
            texto += "\n\n"
    
    with st.expander("Mensaje codificado:", True):
        st.markdown(texto)

if st.button("Enviar"):
    st.session_state.codificado = C
    print("Mensaje enviado")

st.divider()

if st.session_state.get("reenviar") == True:
    random.seed(st.session_state.semilla_override)

st.header("3. Canal")

st.write("El mensaje enviado ahora pasará por un canal, el cual puede introducir ruido y errores al mensaje.")

col3_1, col3_2 = st.columns(2)

with col3_1:
    radio = st.radio("Elige método de ruido:", ["Sin ruido", "Probabilístico", "Ráfaga", "Entrada Manual"])
with col3_2:
    R = []
    st.session_state.probabilidad = -1

    match radio:
        case "Sin ruido":
            st.subheader("Sin ruido")
            if "codificado" in st.session_state:
                R = st.session_state.codificado
        case "Probabilístico":
            st.subheader("Ruido Probabilístico")
            st.write("Cada número de cada bloque tendrá una probabilidad p de recibir un error e de 1 a 6.")

            st.session_state.probabilidad = st.slider("Probabilidad:", 0.0, 0.25, step=0.01)
            
            if "codificado" in st.session_state:
                aleatorio = random.random()
                R = canal.enviar_ruido_probabilistico(st.session_state.codificado, st.session_state.probabilidad, aleatorio)
            else:
                R = []
        case "Ráfaga":
            st.subheader("Ruido en Ráfaga")
            st.write("""Con todos los números de todos los bloques tomados en una sóla línea,
                una ráfaga empezando en la posición dada y de la longitud dada cambiará todos los 
                números en esa área por un error e de 1 a 6.""")

            if "codificado" in st.session_state:
                original = st.session_state.codificado
                pos_rafaga = st.slider("Inicio ráfaga:", 0, len(original) * 6 - 1)
                l_rafaga = st.slider("Longitud, ráfaga:", 0, len(original) * 6 - pos_rafaga)
                
                aleatorio = random.random()
                R = canal.enviar_con_rafaga(original, pos_rafaga, l_rafaga, aleatorio)
            else:
                R = []

        case "Entrada Manual":
            st.subheader("Ingresa Bloque Individual")
            subcols = st.columns(6)
            valores = [base_7(subcol.number_input(f"r_{i}", 0, 6)) for i, subcol in enumerate(subcols)]
            R = [valores]
    
    if not R == []:
        if st.button("Pasar"):
            st.session_state.con_ruido = R
            st.session_state.reenviar = False
            print("Mensaje pasado al receptor");
    if st.session_state.get("reenviar"):
        st.session_state.con_ruido = R

st.divider()

st.header("4. Recibir")

col4_1, col4_2 = st.columns([2, 1])

with col4_1:
    texto = ""

    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        texto = ""
        for i in range(len(R)):
            for n in R[i]:
                if n is None:
                    continue
                texto += str(n.valor) + "&nbsp;"
            texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
            if limitar_letras and i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
    
    with st.expander("Datos recibidos:", True):
        st.write(texto)

with col4_2:
    texto = ""

    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        C = reed_solomon.decodificar(R, False)

        texto = ""
        for i in range(len(C)):
            if C[i] is None:
                texto += "Error"
            else:
                for n in C[i]:
                    if n is None:
                        continue
                    texto += str(n.valor) + "&nbsp;"
            texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
            if limitar_letras and i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
    
    with st.expander("Datos convertidos, sin corregir:", True):
        st.write(texto)

if "con_ruido" in st.session_state:
    st.write("Datos convertidos, decodificados, sin corregir:")
    R = st.session_state.con_ruido
    C = reed_solomon.decodificar(R, False)
    texto = reed_solomon.desconvertir_texto(C, ascii, False)
    if not is_ascii_art:
        st.subheader(texto)
    else:
        st.code(texto, language=None)
    st.write("Lugares donde aparece un tache son letras que tuvieron un error en transporte.")

st.divider()

st.header("5. Corregir")

rerun = False

st.write("Ahora vamos a intentar corregir los datos recibidos.")

col5_1, col5_2 = st.columns([2, 1])

with col5_1:
    texto = ""

    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        C = reed_solomon.corregir_todo(R)
        st.session_state.corregido = C
        texto = ""
        for i in range(len(C)):
            if C[i] is None:
                texto += "Error"
            else:
                for n in C[i]:
                    if n is None:
                        continue
                    texto += str(n.valor) + "&nbsp;"
            texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
            if limitar_letras and i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
    
    with st.expander("Datos recibidos corregidos:", True):
        st.write(texto)

    if "Error" in texto:
            st.text("Podemos ver que hay errores todavía, por lo que habrá que pedir que lo vuelvan a mandar.")
    
            reenvios_maximos = st.number_input("Reenvíos máximos:", 0, 10000, value=1000)
    
            if st.button("Pedir reenvío"):
                st.session_state.intentos = 1
                st.session_state.reenviar = True
                print("Reenvío solicitado")
    
            if st.session_state.get("reenviar") == True:
                st.session_state.semilla_override = random.random()
                rerun = True
                st.text("Intento: " + str(st.session_state.intentos))
    
                if st.session_state.intentos > reenvios_maximos:
                    st.text("Se excedió el número máximo de reenvíos.")
                    st.session_state.reenviar = False
                    rerun = False
    
    elif st.session_state.get("reenviar") == True:
            st.session_state.reenviar = False
            st.text("Se reenvió " + str(st.session_state.intentos) + " veces.")


with col5_2:
    texto = ""

    if "con_ruido" in st.session_state:
        R = st.session_state.corregido
        C = reed_solomon.decodificar(R, False)
        texto = ""
        for i in range(len(C)):
            if C[i] is None:
                texto += "Error"
            else:
                for n in C[i]:
                    if n is None:
                        continue
                    texto += str(n.valor) + "&nbsp;"
            texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
            if limitar_letras and i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
    
    with st.expander("Datos convertidos decodificados:", True):
        st.write(texto)
            
    
    

st.divider()

st.header("6. Decodificar")

st.text("Datos recibidos decodificados y convertidos:")
if "con_ruido" in st.session_state:
    R = st.session_state.corregido
    C = reed_solomon.decodificar(R, False)
    texto = reed_solomon.desconvertir_texto(C, ascii, False)
    if not is_ascii_art:
        st.subheader(texto)
    else:
        st.code(texto, language=None)
    
    if rerun:
        st.session_state.intentos += 1
        time.sleep(0.01)
        st.rerun()

st.divider()

st.header("7. Resumen Estadístico")

if "codificado" in st.session_state and "con_ruido" in st.session_state and "corregido" in st.session_state:
    col7_1, col7_2 = st.columns(2)

    with col7_1:

        if st.session_state.probabilidad != -1:
            st.write(f"p = {st.session_state.probabilidad}")

        entrada = st.session_state.codificado
        sin_corregir = st.session_state.con_ruido
        corregido = st.session_state.corregido

        # st.write(entrada)
        # st.write(sin_corregir)
        # st.write(corregido)

        sin_error = un_error = mas_errores = 0
        # for i in range(len(corregido)):
        #     if entrada[i] != sin_corregir[i]:
        #         if entrada[i] != corregido[i]:
        #             mas_errores += 1
        #         else:
        #             un_error += 1
        #     else:
        #         sin_error += 1

        for i in range(len(sin_corregir)):
            errores = 0
            for j in range(6):
                if entrada[i][j] != sin_corregir[i][j]:
                    errores += 1
            if errores == 0:
                sin_error += 1
            elif errores == 1:
                un_error += 1
            else:
                mas_errores += 1
        

        datos_tabla = [ {
            "Sin error": f"{sin_error / len(corregido) * 100}%",
            "Un error (se corrige)": f"{un_error / len(corregido) * 100}%",
            "Dos o más errores": f"{mas_errores / len(corregido) * 100}%"
        } ]

        st.table(datos_tabla)
