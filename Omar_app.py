
import streamlit as st
import sqlite3
import stripe 
import secrets 
import string 
import google.generativeai as genai

# ==========================================
# CONFIGURACIÓN DE PÁGINA Y ESTILO OSCURO
# ==========================================
try:
    st.set_page_config(
        page_title="Bejenado Training - Entrenador Personal",
        page_icon="logo.png",
        layout="centered",
        initial_sidebar_state="collasped"
    )
except Exception:
    st.set_page_config(
        page_title="Bejenado Training - Entrenador Personal",
        page_icon="⚡",
        layout="centered",
        initial_sidebar_state="collasped"
    )

# ==========================================
# 1. CONEXIÓN REAL A TU CUENTA DE STRIPE E IA
# ==========================================

stripe.api_key = "sk_test_51Uf0MVKk1lg9svrjnm357sZ8wZumzPxGSvQltpFbUkZtrlhnIg0bkvi3MTW5ZgzK9AOoGGnUqFNnVQOwZ80lPk3Y00sgkVWc5f"
ENLACES_PAGO_STRIPE = {
    "Plan Mensual - 25,00 €": "https://buy.stripe.com/test_8x214o2vffQI7Ub9Im97G02",
    "Plan Anual - 240,00": "https://buy.stripe.com/test_9B6eVegm5awo3DV6wa97G01", 
}
API_KEY_GEMINI = "AQ.Ab8RN6LGu_5dQRqPOpPE-KYesaMcd-STKRt1k8b4jTZos52_OQ"
if API_KEY_GEMINI != "AQ.Ab8RN6LGu_5dQRqPOpPE-KYesaMcd-STKRt1k8b4jTZos52_OQ":
    genai.configure(api_key=API_KEY_GEMINI)
    model = genai.GenerativeModel ('gemini-1.5-flash')

# ==========================================
# 2. GENERADOR AUTOMÁTICO DE CONTRASEÑAS
# ==========================================
def generar_contraseña_alumno():
    numeros = ''.join(secrets.choice(string.digits) for _ in range(4))
    letras = ''.join(secrets.choice(string.ascii_uppercase) for _ in range(2))
    return f"FIT-{numeros}{letras}"

# ==========================================
# 3. BASE DE DATOS LOCAL (SQLITE)
# ==========================================
def inicializar_bd():
    conn = sqlite3.connect('entrenador_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alumnos (
            id INTERGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            contacto TEXT NOT NULL,
            password_acceso TEXT NOT NULL,
            disciplina TEXT NOT NULL,
            plan_pagado TEXT NOT NULL,
            estado_alta TEXT DEFAULT 'Activo'
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ejercicios_dia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alumno TEXT NOT NULL,
            ejercicio TEXT NOT NULL,
            detalles TEXT NOT NULL,
            completado INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def registrar_alumno_bd(nombre, contacto, password_acceso, disciplina, plan_pagado):
    conn = sqlite3.connect('entrenador_data.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO alumnos (nombres, contacto, password:acceso, disciplina, plan_pagado) VALUES (?, ?, ?, ?, ?)',
        (nombre, contacto, password_acceso, disciplina, plan_pagado)
    )
    conn.commit()
    conn.close()
def agregar_ejercicio_personalizado_bd(alumno, ejercicio, detalles):
    conn = sqlite3.connect('entrenador_data.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO ejercicios_dia (alumno, ejercicio, detalles) VALUES (?, ?, ?)',
        (alumno, ejercicio, detalles)
    )
    conn.commit()
    conn.close()
def obtener_alumnos_bd():
    conn = sqlite3.connect('entrenador_data.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, ejercicio, detalles, completado FROM ejercicios_dia WHERE alumno = ?', (nombre_alumno,))
    registros = cursor.fetchall()
    conn.close()
    return registros

def actualizar_estado_ejercicio(id_ejercicio, completado):
    conn = sqlite3.connect('entrenador_data,db')
    cursor = conn.cursor()
    cursor.execute('UPDATE ejercicios_dia SET completado = ? WHERE id = ?', (1 if completado else 0, id_ejercicio))
    conn.commit()
    conn.close()

# ==========================================
# 4. VERIFICACIÓN AUTOMÁTICA DE PAGO EN STRIPE
# ==========================================
def verificar_pago_real_stripe(email_cliente):
    if "PEGA_AQUI" in stripe.api_key:
        return False, "Falta pegar tu Clave Secreta completa de Stripe en el código."
    try:
        sesiones = stripe.checkout.Session.list(limit=25)
        for sesion in sesiones.auto_paging_iter():
            detalles = sesion.get("customer_details")
            if detalles and detalles.get("email") and detalles.get("email").lower() == email_cliente.lower():
                if sesion.get("payment_status") == "paid":
                    importe = sesion.get("amount_total", 0) / 100
                    modo = "PRUEBA" if sesion.get("livemode") is False else "REAL"
                    return True, f"PAGADO {modo} ({importe:.2f} €)"
        return False, "No consta ningún pago completado en Stripe para ese correo electrónico."
    except Exception as e:
        return False, f"Error al consultar Stripe: {str(e)}"


def generar_script_video_ia(ejercicio):
    if API_KEY_GEMINI == "AQ.Ab8RN6LGu_5dQRqPOpPE-KYesaMcd-STKRt1k8b4jTZos52_OQ":
        return (
            f"**Puntos clave de ejecución - {ejercicio}:**\n"
            "- Mantén la espalda neutra y el core activado durante todo el recorrido.\n"
            "- Controla la fase excéntrica (bajada) sin rebotes.\n"
            "- Respeta los descansos y el carácter del esfuerzo (RPE) indicados en tu tabla."
        )
    prompt = f"Actúa como asistente técnico de un entrenador personal. Para el ejercicio '{ejercicio}', escribe 3 claves técnicas breves y directas para el atleta."
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"No se pudo cargar la guía IA: {str(e)}"
# ==========================================
# 5. INTERFAZ DE LA APLICACIÓN (LOGO + 3 PESTAÑAS)
# ========================================== 
try:
    col_izq, col_centro, col_der = st.columns([1, 2, 1])
    with col_centro:
        st.image("logo.png", use_container_width=True)
except Exception:
    st.title("⚡ BEJENADO TRAINING APP")

# Indicador visual de modo de Stripe activo
if stripe.api_key.startswith("sk_test_"):
    st.caption("🧪 Conectado a stripe en **Entorno de Prueba** (EUR)")
elif stripe.api_key.startswith("sk_live_"):
    st.caption("🟢 Conectado a Stripe en **Modo Real** (EUR)")

tab1, tab2, tab3 = st.tabs([
    "1. Registro & Pago",
    "2. Alta y Crear Table",
    "3. Mi Planificación"
])

# ------------------------------------------
# PESTAÑA 1: REGISTRO Y PAGO DEL CLIENTE
# ------------------------------------------
with tab1:
    st.subheader("Registro de Alta y Abono de Cuota")
    reg_nombre = st.text_input("Nombre y Apellidos", placeholder="Ej. Carlos Gómez")
    reg_email = st.text_input("Correo Electrónico (usa el mismo al pagar en Stripe)", placeholder="carlos@email.com")
    reg_deporte = st.selectbox("Disciplina Principal", ["Gimnasio / Fuerza", "Ciclismo", "Trail Running"])
    reg_tarifa = st.selectbox("Elige tu suscripción", list(ENLACES_PAGO_STRIPE.keys()))

    st.markdown("**Paso 1: Abona tu tarifa de forma segura en Stripe**")
    url_pago = ELACES_PAGO_STRIPE[reg_tarifa]
    st.link_button(f"💳 PAGAR AHORA ({reg_tarifa})", url_pago, use_container_width=True)

    st.markdown("**Paso 2: Confirma tu pago para recibir tu contraseña**")
    if st.button("✅ YA HE PAGADO - VERIFICAR Y GENERAR ACCESO", use_container_width=True):
        if reg_nombre and reg_email:
            pagado, info_pago = verificar_pago_real_stripe(reg_email.strip())
            if pagado:
                clave_auto = generar_contraseña_alumno()
                st.session_state.solicitud_verificada = {
                    "nombre": reg_nombre.stripe(),
                    "contacto": reg_email.strip(),
                    "password": clave_auto,
                    "disciplina": reg_deporte,
                    "pago": info_pago
                }
                st.success(
                    f"🎉 ¡Pago verificado en Stripe ({info_pago})!\n\n"
                    f"Tu contraseña generada es: **`{clave_auto}`**\n\n"
                    "Tu entrenador ya tiene tu ficha lista para activarte y crearte tu tabla."
                )
            else:
                st.error(f"❌ {info_pago}")
        else:
            st.warnig("⚠️ Introduce primero tu nombre y correo electrónico.")

# ------------------------------------------
# PESTAÑA 2: PANEL DEL ENTRENADOR
# ------------------------------------------
with tab2:
    st.subheader("1️⃣ Dar de Alta alumno (Pago Verificado)")

    datos = st.session_state.solicitud_verificada or {
        "nombre": "",
        "contacto": "",
        "password": generar_contraseña_alumno(),
        "disciplina": "Gimnasio / Fuerza",
        "Pago": ""
    }

with st.form("from_alta_entrenador"):
    alta_nombre = st.text_input("nombre del Alumno", value=datos["nombre"])
    alta_contacto = st.text_input("Correo Electrónico", value=datos["contacto"])
    alta_password = st.text_input("Contraseña Asignada Automáticamente", value=datos["password"])
    alta_disciplina = st.text_input("Disciplina", value=datos["disciplina"])
    alta_pago = st.text_input("Estado de Pago en Stripe", value=datos["pago"], disabled=True)

    btn_alta = st.form_submit_button("✅ CONFIRMAR ALTA DEL ALUMNO", use_container_width=True)

    if btn_alta:
        if alta_nombre and "PAGADO" in alta_pago:
            registrar_alumno_bd(alta_nombre, alta_contacto, alta_password, alta_disciplina, alta_pago)
            st.session_state.solicitud_verificada = None
            st.success(f"🟢 ¡{alta_nombre} dado de alta! Clave de acceso: `{alta_password}`. Créale su tabla abajo.")
            st.rerun()
        else:
            st.error("Solo se pueden dar de alta alumnos con pago confirmado por Stripe.")

st.divider()

st.subheader("2️⃣ Crear Tabla Personalizada a Medida")
alumnos = obtener_alumnos_bd()
if not alumnos:
    st.info("Da de alta primero a un alumno para diseñarle su tabla.")
else:
    nombres_alumnos = [al[0] for al in alumnos]
    with st.form("form_crear_tabla"):
            alumno_destino = st.selectbox("Selecciona el Alumno:", nombres_alumnos)
            nuevo_ejercicio = st.text_input("Ejercicio o Sesión del Día", placeholder="Ej. Sentadilla Trasera / Series en Subida")
            nuevos_detalles = st.text_input("Series, Repeticiones, Carga o Distancia", placeholder="Ej. 4x8 (80kg) - RPE 8  |  12km +500m")

            btn_agregar = st.form_submit_button("➕ AÑADIR A LA TABLA DEL ALUMNO", use_container_width=True)

            if btn_agregar:
                if nuevo_ejercicio and nuevos_detalles:
                    agregar_ejercicio_personalizado_bd(alumno_destino, nuevo_ejercicio.strip(), nuevos_detalles.strip())
                    st.success("✅ Añadido '{nuevo_ejercicio}' a la tabla de {alumno_destino}.")
                    st.rerun()
                else:
                    st.warning("⚠️ Completa el nombre del ejercicio y sus detalles.")
    st.markdown(f"**Tabla actual asignada a {alumno_destino}:**")
    ejercicios_actuales = obtener_ejercicios_alumnos(alumno_destino)
    if not ejercicios_actuales:
        st.caption("Todavía no has añadido ejercicios a este alumno.")
    else:
        for idx, ej in enumerate(ejercicios_actuales, start=1):
            st.markdown(f"{idx}. **{ej[1]}** - `{ej[2]}`")

st.divider()
st.markdown("**Alumnos Activos en el Sistema:**")
for al in alumnos:
    st.markdown(f". **{al[0]}** ({al[3]}) | Clave: `{al[2]}` - `{al[4]}`")

# ------------------------------------------
# PESTAÑA 3: PLANIFICACIÓN INTERACTIVA DEL ALUMNO
# ------------------------------------------
with tab3:
    st.subheader("MI PLANIFICACIÓN")
    alumnos = obtener_alumnos_bd()

    if not alumnos:
        st.info("Aún no hay alumnos dados de alta.")
    else:
        nombres = [al[0] for al in alumnos]
        alumno_sel = st.selectbox("Selecciona tu perfil:", nombres)
        clave_introducida = st.text_input("Introduce tu contraseña de acceso (ej. FIT-1234AB)", type="password")

        # Buscar clave real del alumno seleccionado
        clave_real = next((al[2] for al in alumnos if al[0] == alumno_sel), None)

        if not clave_introducida:
            st.info("🔒 Introduce la contraseña generada tras tu pago para desbloquear tu planificación.")
        elif clave_introducida.strip() != clave_real:
            st.error("❌ Contraseña incorrecta.")
        else:
            ejercicios = obtener_ejercicios_alumno(alumno_sel)
            if not ejercicios:
                st.warning("⏳ Tu entrenador está preparando tu tabla personalizada. Aparecerá aquí en cuanto la publique.")
            else:
                completados = sum(1 for e in ejercicios if e[3] == 1)
                progreso = int((completados / len(ejercicios)) * 100)

                st.write(f"**Progreso de la sesión: {progreso}%**")
                st.progress(progreso / 100)
                st.divider()

                for ej in ejercicios:
                    id_ej, nombre_ej, detalles, estado_actual = ej
                    col1, col2 = st.columns([3, 2])

                    with col1:
                        marcado = st.checkbox(f"**{nombre_ej}** ({detalles})", value=bool(estado_actual), key=f"chk_{id_ej}")
                        if marcado != bool(estado_actual):
                            actualizar_estado_ejercicio(id_ej, marcado)
                            st.rerun()

                    with col2:
                        with st.expander("🎥 Ver Vídeo Técnica"):
                            st.write(generar_script_video_ia(nombre_ej))

                st.divider()
                if st.button("🚀 FINALIZAR Y GUARDAR SESIÓN", type="primary", use_container_width=True):
                    st.balloons()
                    st.success("¡Sesión completada y enviada a tu entrenador!")
