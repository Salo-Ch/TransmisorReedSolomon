import streamlit as st
import reed_solomon
import canal
import random
import time
from base_7 import base_7

st.set_page_config(
    layout="wide"
)

st.title("Transmisor Reed-Solomon")
st.subheader("Por Salo-Ch")
st.markdown("**_Todo el código fue escrito por mí._**")

st.divider()


semilla = st.number_input("Semilla para el RNG:", step=1)
random.seed(semilla)

st.divider()

codificar = False

st.header("1. Capturar")

modo_mensaje = st.radio("Modo de Codificación", ["Codificación estándar", "Codificación extendida (todo valor Unicode válido menor a 7^3)", "Enviar letras aleatorias"])
st.session_state.ascii = modo_mensaje == "Codificación extendida (todo valor Unicode válido menor a 7^3)"
mensajes_aleatorios = modo_mensaje == "Enviar letras aleatorias"


if not "mensaje" in st.session_state:
    st.session_state.mensaje = ""

mensaje = st.session_state.mensaje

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
            pendiente += reed_solomon.nums_a_letra(m, st.session_state.ascii)
        
        st.text("Mensaje a enviar:")
        st.text(pendiente)
    if st.button("Capturar"):
        st.session_state.mensaje = pendiente
        mensaje = pendiente
    if mensaje != "":
        codificar = True
with col1_2:
    st.text("");
    if pendiente != "":
        valido = True
        for m in pendiente:
            if not reed_solomon.es_caracter_valido(m, st.session_state.ascii):
                valido = False
                break
        if valido:
            st.success("Mensaje válido.")
        else:
            st.error("Mensaje inválido, los caracteres inválidos se mostrarán como huecos.")



st.divider()

st.header("2. Codificar:")

l_por_linea = st.slider("Letras por línea:", 1, 10, 5)

col2_1, col2_2 = st.columns(2)

with col2_1:
    st.subheader("2.1 Convertir a base 7:")
    st.write("Mensaje convertido:")
    M = reed_solomon.convertir_texto(mensaje, st.session_state.ascii)
    st.session_state.convertido = M
    texto = ""

    for i in range(len(mensaje)):
        letra = mensaje[i]
        if letra == " ":
            letra = "'&nbsp;&nbsp;'"
        m = M[i]
        texto += "**" + letra + " &mdash;**&nbsp;&nbsp;"
        if m is None:
            texto += "inválido"
        else:
            for n in m:
                texto += str(n.valor) + " "
        texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
        if i % l_por_linea == l_por_linea - 1:
            texto += "\n\n"
    st.markdown(texto)

with col2_2:
    st.subheader("2.2 Codificar con Reed-Solomon:")
    st.write("Mensaje codificado:")
    C = reed_solomon.codificar(M)
    texto = ""

    for i in range(len(mensaje)):
        letra = mensaje[i].upper()
        if letra == " ":
            letra = "'&nbsp;&nbsp;'"

        c = C[i]
        
        texto += "**" + letra + " &mdash;**&nbsp;&nbsp;"
        if c is None:
            texto += "inválido"
        else:
            for n in c:
                texto += str(n.valor) + " "
        texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
        if i % l_por_linea == l_por_linea - 1:
            texto += "\n\n"
    st.markdown(texto)

if st.button("Enviar"):
    st.session_state.codificado = C

st.divider()

if st.session_state.get("reenviar") == True:
    random.seed(st.session_state.semilla_override)

st.header("3. Canal")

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

            st.session_state.probabilidad = st.slider("Probabilidad:", 0.0, 0.2, step=0.01)
            
            if "codificado" in st.session_state:
                aleatorio = random.random()
                R = canal.enviar_ruido_probabilistico(st.session_state.codificado, st.session_state.probabilidad, aleatorio)
            else:
                R = []
        case "Ráfaga":
            st.subheader("Ruido Probabilístico")
            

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

    if st.button("Pasar"):
        st.session_state.con_ruido = R
        st.session_state.reenviar = False
    if st.session_state.get("reenviar"):
        st.session_state.con_ruido = R

st.divider()

st.header("4. Recibir")

col4_1, col4_2 = st.columns(2)

with col4_1:
    st.write("Datos recibidos:")
    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        texto = ""
        for i in range(len(R)):
            for n in R[i]:
                if n is None:
                    continue
                texto += str(n.valor) + "&nbsp;"
            texto += "&nbsp;&nbsp;&nbsp;&nbsp;"
            if i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
        st.write(texto)

with col4_2:
    st.write("Datos convertidos, sin corregir:")
    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        C = reed_solomon.decodificar(R, False)
        st.session_state.sin_corregir = C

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
            if i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
        st.write(texto)

        st.write("Datos convertidos, decodificados, sin corregir:")
        st.subheader(reed_solomon.decodificar_texto(R, st.session_state.ascii, False))
        st.write("Lugares donde aparece un tache son letras que tuvieron un error en transporte.")

st.divider()

st.header("5. Corregir")

col5_1, col5_2 = st.columns(2)

rerun = False

with col5_1:
    st.write("Ahora vamos a intentar corregir los datos recibidos.")
    st.text("Datos recibidos corregidos:")
    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        C = reed_solomon.corregir_todo(R)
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
            if i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
        st.write(texto)

    if "Error" in texto:
            st.text("Podemos ver que hay errores todavía, por lo que habrá que pedir que lo vuelvan a mandar.")
    
            reenvios_maximos = st.number_input("Reenvíos máximos:", 0, 10000, value=1000)
    
            if st.button("Pedir reenvío"):
                st.session_state.intentos = 1
                st.session_state.reenviar = True
    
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
    st.text("Datos convertidos decodificados:")
    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        C = reed_solomon.decodificar(R, True)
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
            if i % l_por_linea == l_por_linea - 1:
                texto += "\n\n"
        st.write(texto)
            
    
    

st.divider()

st.header("6. Decodificar")

col6_1, col6_2 = st.columns(2)

with col6_1:
    st.text("Datos recibidos decodificados y convertidos:")
    if "con_ruido" in st.session_state:
        R = st.session_state.con_ruido
        texto = reed_solomon.decodificar_texto(R, st.session_state.ascii, True)
        st.subheader(texto)
        
        if rerun:
            st.session_state.intentos += 1
            time.sleep(0.01)
            st.rerun()

st.divider()

st.header("7. Resumen Estadístico")

if "convertido" in st.session_state and "sin_corregir" in st.session_state and "corregido" in st.session_state:
    col7_1, col7_2 = st.columns(2)

    with col7_1:

        if st.session_state.probabilidad != -1:
            st.write(f"p = {st.session_state.probabilidad}")

        entrada = st.session_state.convertido
        sin_corregir = st.session_state.sin_corregir
        corregido = st.session_state.corregido

        # st.write(entrada)
        # st.write(sin_corregir)
        # st.write(corregido)

        sin_error = un_error = mas_errores = 0
        for i in range(len(corregido)):
            if entrada[i] != sin_corregir[i]:
                if entrada[i] != corregido[i]:
                    mas_errores += 1
                else:
                    un_error += 1
            else:
                sin_error += 1

        for i in range(len(corregido)):
            errores = 0
            for j in range(3):
                errores = 0
                if corregido[i] is None 
        

        datos_tabla = [ {
            "Sin error": f"{sin_error / len(corregido) * 100}%",
            "Un error (se corrige)": f"{un_error / len(corregido) * 100}%",
            "Dos o más errores": f"{mas_errores / len(corregido) * 100}%"
        } ]

        st.table(datos_tabla)
