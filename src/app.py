import random
import pandas as pd
import plotly.express as px
import streamlit as st

# Importación compatible ejecutando desde raíz o desde src/
try:
    from database import (
        actualizar_futbolista,
        aplicar_estado_masivo_posicion,
        autenticar_usuario,
        buscar_futbolistas,
        cambiar_capitan,
        eliminar_futbolista,
        fichar_jugador,
        gestionar_etiqueta,
        obtener_auditoria,
        obtener_equipos,
        obtener_metricas_resumen,
        obtener_tabla_posiciones,
        registrar_futbolista,
        registrar_nueva_jornada,
        registrar_nuevo_manager,
    )
except ImportError:
    from src.database import (
        actualizar_futbolista,
        aplicar_estado_masivo_posicion,
        autenticar_usuario,
        buscar_futbolistas,
        cambiar_capitan,
        eliminar_futbolista,
        fichar_jugador,
        gestionar_etiqueta,
        obtener_auditoria,
        obtener_equipos,
        obtener_metricas_resumen,
        obtener_tabla_posiciones,
        registrar_futbolista,
        registrar_nueva_jornada,
        registrar_nuevo_manager,
    )

st.set_page_config(page_title="DraftPulse | Fantasy League", layout="wide", initial_sidebar_state="expanded")


# = = = = = Estilos CSS: Paleta Azul Sofascore y Cancha Táctica = = = = =

st.markdown(
    """
<style>
    /* Fondo principal azul medianoche estilo Sofascore */
    .stApp {
        background: radial-gradient(circle at top right, #15223d 0%, #0b111e 60%);
        color: #f1f5f9;
    }
    /* Sidebar azul profundo Sofascore */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10182b 0%, #0c1322 100%);
        border-right: 1px solid #22304f;
    }
    section[data-testid="stSidebar"] > div {
        padding-top: 1.4rem;
    }
    /* Botones primarios en azul rey Sofascore (#374df5) */
    button[kind="primary"] {
        background-color: #374df5 !important;
        border: 1px solid #4e63ff !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        transition: all 0.2s ease;
    }
    button[kind="primary"]:hover {
        background-color: #4b60ff !important;
        box-shadow: 0 4px 16px rgba(55, 77, 245, 0.45);
    }
    /* Botón secundario (Cerrar sesión) */
    button[kind="secondary"] {
        background-color: #16213a !important;
        border: 1px solid #2a3b61 !important;
        color: #e2e8f0 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    button[kind="secondary"]:hover {
        border-color: #4f66ff !important;
        color: #ffffff !important;
        background-color: #1c2a4a !important;
    }
    /* Pestañas (Tabs) en azul Sofascore en lugar de rojo */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        border-bottom: 1px solid #22304f;
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        font-weight: 700;
        letter-spacing: 0.4px;
    }
    .stTabs [aria-selected="true"] {
        color: #6085ff !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #374df5 !important;
        height: 3px !important;
    }
    /* Tarjeta de Logotipo y Marca en Sidebar */
    .sb-brand-card {
        background: linear-gradient(145deg, #16223b 0%, #10192d 100%);
        border: 1px solid #26375c;
        border-radius: 16px;
        padding: 20px 14px 16px 14px;
        text-align: center;
        box-shadow: 0 10px 25px rgba(4, 9, 20, 0.45);
        margin-bottom: 14px;
    }
    .sb-logo-wrap {
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 10px;
    }
    .sb-title {
        font-size: 1.25rem;
        font-weight: 900;
        color: #ffffff;
        letter-spacing: 0.3px;
        margin: 0;
    }
    .sb-subtitle {
        font-size: 0.72rem;
        font-weight: 700;
        color: #60a5fa;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-top: 3px;
    }
    .sb-db-pill {
        display: inline-block;
        margin-top: 10px;
        background-color: #0c1322;
        border: 1px solid #243456;
        color: #93c5fd;
        font-family: monospace;
        font-size: 0.74rem;
        padding: 3px 10px;
        border-radius: 999px;
    }
    /* Tarjeta Centrada de Perfil de Usuario en Sidebar */
    .sb-profile-card {
        background: linear-gradient(160deg, #152038 0%, #111a2e 100%);
        border: 1px solid #253659;
        border-radius: 16px;
        padding: 18px 14px;
        text-align: center;
        margin-bottom: 14px;
    }
    .sb-avatar {
        width: 54px;
        height: 54px;
        border-radius: 50%;
        background: linear-gradient(135deg, #374df5 0%, #2563eb 100%);
        border: 2px solid #7aa2ff;
        color: #ffffff;
        font-size: 1.15rem;
        font-weight: 900;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 10px auto;
        box-shadow: 0 6px 16px rgba(55, 77, 245, 0.4);
    }
    .sb-user-name {
        font-size: 1.02rem;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 6px;
    }
    .sb-role-badge {
        display: inline-block;
        background: rgba(55, 77, 245, 0.22);
        border: 1px solid #4c64ff;
        color: #93b4ff;
        font-size: 0.70rem;
        font-weight: 800;
        letter-spacing: 1px;
        padding: 3px 12px;
        border-radius: 999px;
        margin-bottom: 14px;
    }
    .sb-mini-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        border-top: 1px solid #223152;
        padding-top: 12px;
    }
    .sb-mini-box {
        background-color: #0d1526;
        border: 1px solid #1f2e4d;
        border-radius: 10px;
        padding: 8px 6px;
        text-align: center;
    }
    .sb-mini-label {
        font-size: 0.64rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        font-weight: 700;
    }
    .sb-mini-val {
        font-size: 0.88rem;
        color: #ffffff;
        font-weight: 800;
        margin-top: 2px;
    }
    /* Pantalla Hero de Bienvenida / Login */
    .welcome-hero {
        background: linear-gradient(145deg, #16223b 0%, #0f172a 100%);
        border: 1px solid #283a61;
        border-radius: 18px;
        padding: 30px 28px 24px 28px;
        text-align: center;
        box-shadow: 0 20px 50px rgba(3, 7, 18, 0.65);
        margin-bottom: 18px;
    }
    .welcome-pill {
        display: inline-block;
        background: rgba(55, 77, 245, 0.2);
        color: #8ba4ff;
        border: 1px solid rgba(96, 133, 255, 0.4);
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 1.2px;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .welcome-title {
        font-size: 2.05rem;
        font-weight: 900;
        color: #ffffff;
        margin: 0 0 8px 0;
        letter-spacing: -0.5px;
    }
    .welcome-sub {
        color: #94a3b8;
        font-size: 0.95rem;
        line-height: 1.5;
        margin: 0;
    }
    /* Barra superior */
    .topbar-brand {
        background: linear-gradient(90deg, #131c31 0%, #192642 100%);
        border: 1px solid #253659;
        border-radius: 14px;
        padding: 14px 22px;
        margin-bottom: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .brand-title {
        font-size: 1.42rem;
        font-weight: 900;
        color: #ffffff;
    }
    .brand-badge {
        background-color: #374df5;
        color: #ffffff;
        font-weight: 800;
        font-size: 0.72rem;
        padding: 4px 10px;
        border-radius: 6px;
        margin-left: 10px;
        letter-spacing: 0.6px;
    }
    /* Tarjetas métricas */
    div[data-testid="stMetric"] {
        background-color: #131c31;
        border: 1px solid #243456;
        border-radius: 12px;
        padding: 12px 16px;
    }
    /* Ficha técnica polimórfica */
    .scout-card {
        background: linear-gradient(145deg, #152038, #10182b);
        border: 1px solid #26385e;
        border-radius: 12px;
        padding: 16px 20px;
        margin-top: 12px;
    }
    .tag-chip {
        display: inline-block;
        background-color: #1b2947;
        color: #93c5fd;
        border: 1px solid #2e4370;
        border-radius: 6px;
        padding: 2px 9px;
        font-size: 0.74rem;
        font-weight: 600;
        margin-right: 6px;
    }
    /* Cancha táctica */
    .pitch-header {
        background-color: #131c31;
        border: 1px solid #253659;
        border-radius: 14px 14px 0 0;
        padding: 13px 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.88rem;
        font-weight: 800;
    }
    .bank-pill {
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.38);
        color: #38bdf8;
        padding: 3px 10px;
        border-radius: 8px;
        font-size: 0.90rem;
    }
    .soccer-pitch {
        background: repeating-linear-gradient(
            0deg,
            #114c22,
            #114c22 48px,
            #155c2a 48px,
            #155c2a 96px
        );
        border: 2px solid #2b7542;
        border-top: none;
        border-radius: 0 0 14px 14px;
        padding: 22px 12px;
        position: relative;
        overflow: hidden;
        box-shadow: inset 0 0 36px rgba(0,0,0,0.5);
    }
    .pitch-midline {
        position: absolute;
        top: 50%;
        left: 0;
        right: 0;
        height: 1px;
        background: rgba(255, 255, 255, 0.24);
    }
    .pitch-circle {
        position: absolute;
        top: 50%;
        left: 50%;
        width: 96px;
        height: 96px;
        transform: translate(-50%, -50%);
        border: 1px solid rgba(255, 255, 255, 0.24);
        border-radius: 50%;
    }
    .pitch-row {
        display: flex;
        justify-content: space-around;
        align-items: center;
        margin: 14px 0;
        position: relative;
        z-index: 2;
    }
    .player-node {
        text-align: center;
        width: 118px;
    }
    .player-avatar {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #2b3c63, #11192c);
        border: 2px solid #cbd5e1;
        margin: 0 auto 5px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.9rem;
        color: #ffffff;
        position: relative;
        box-shadow: 0 4px 12px rgba(0,0,0,0.55);
    }
    .captain-tag {
        position: absolute;
        top: -4px;
        right: -6px;
        background-color: #facc15;
        color: #0b111e;
        font-size: 0.68rem;
        font-weight: 900;
        width: 19px;
        height: 19px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1.5px solid #0b111e;
    }
    .pos-pill {
        background-color: #0d1526;
        color: #93c5fd;
        font-size: 0.64rem;
        font-weight: 800;
        padding: 1px 8px;
        border-radius: 4px;
        display: inline-block;
        margin-bottom: 3px;
        border: 1px solid #26385e;
    }
    .player-name-box {
        background-color: rgba(11, 17, 30, 0.94);
        color: #f8fafc;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 6px;
        border-radius: 5px 5px 0 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .player-sub-box {
        background-color: #192642;
        color: #7aa2ff;
        font-size: 0.70rem;
        font-weight: 700;
        padding: 2px 6px;
        border-radius: 0 0 5px 5px;
    }
</style>
""",
    unsafe_allow_html=True,
)


def obtener_logo_svg(size: int = 58) -> str:
    """Devuelve el logotipo vectorial SVG de DraftPulse Fantasy en azul Sofascore."""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<linearGradient id="dpGrad" x1="6" y1="4" x2="58" y2="60" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#4f6bff"/>'
        f'<stop offset="100%" stop-color="#2236b8"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="M32 4L54 13V31C54 45.2 44.5 56.8 32 60C19.5 56.8 10 45.2 10 31V13L32 4Z" fill="url(#dpGrad)" stroke="#8cb0ff" stroke-width="2"/>'
        f'<circle cx="32" cy="31" r="14" stroke="rgba(255,255,255,0.28)" stroke-width="1.5"/>'
        f'<path d="M16 32H23L26.5 23L31.5 40L36 27L39 32H48" stroke="#ffffff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="48" cy="32" r="2.5" fill="#38bdf8"/>'
        f'</svg>'
    )


def renderizar_cancha_html(equipo: dict, mapa_jugadores: dict) -> str:
    """Construye la cancha táctica 1-2-2-2 con marcas de campo y capitán."""
    grupos = {"POR": [], "DEF": [], "MED": [], "DEL": []}
    for jid in equipo.get("plantilla", []):
        jug = mapa_jugadores.get(jid)
        if jug and jug["posicion"] in grupos:
            grupos[jug["posicion"]].append(jug)

    capitan_id = equipo.get("capitan_id", "")

    def nodo_jugador(j: dict) -> str:
        partes = j["nombre"].split()
        iniciales = (partes[0][0] + partes[-1][0]).upper() if len(partes) > 1 else j["nombre"][:2].upper()
        apellido = partes[-1] if len(partes) > 1 else j["nombre"]
        es_cap = j["jugador_id"] == capitan_id
        badge_c = '<span class="captain-tag">C</span>' if es_cap else ""
        pts_mostrar = j["puntos_totales"] * 2 if es_cap else j["puntos_totales"]
        return (
            f'<div class="player-node">'
            f'<div class="player-avatar">{iniciales}{badge_c}</div>'
            f'<div class="pos-pill">{j["posicion"]}</div>'
            f'<div class="player-name-box">{apellido}</div>'
            f'<div class="player-sub-box">€{j["precio"]:.1f}M · {pts_mostrar} pts</div>'
            f'</div>'
        )

    filas_html = []
    for pos in ["POR", "DEF", "MED", "DEL"]:
        nodos = "".join(nodo_jugador(j) for j in grupos[pos])
        filas_html.append(f'<div class="pitch-row">{nodos}</div>')

    header = (
        f'<div class="pitch-header">'
        f'<span>PLANTILLA: <span style="color:#6085ff;">{len(equipo.get("plantilla", []))}/7</span> · {equipo["nombre_equipo"].upper()}</span>'
        f'<span class="bank-pill">BANCO: €{equipo["presupuesto"]:.1f}M</span>'
        f'</div>'
    )
    marcas = '<div class="pitch-midline"></div><div class="pitch-circle"></div>'
    return f'{header}<div class="soccer-pitch">{marcas}{"".join(filas_html)}</div>'


if "usuario_activo" not in st.session_state:
    st.session_state.usuario_activo = None


# = = = = = Pantalla de Bienvenida, Login y Registro (RBAC) = = = = =

if st.session_state.usuario_activo is None:
    _, col_centro, _ = st.columns([1, 1.35, 1])
    with col_centro:
        st.write("")
        logo_hero = obtener_logo_svg(64)
        st.markdown(
            f'<div class="welcome-hero">'
            f'<div class="sb-logo-wrap">{logo_hero}</div>'
            f'<div class="welcome-pill">TEMPORADA 2026 · MONGODB NOSQL</div>'
            f'<h1 class="welcome-title">Bienvenido a DraftPulse</h1>'
            f'<p class="welcome-sub">Inicia sesión con tu cuenta o regístrate como nuevo Manager para armar tu plantilla, gestionar fichajes y competir jornada a jornada.</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        tab_login, tab_registro = st.tabs(["Iniciar Sesión", "Registrarse (Nuevo Manager)"])

        with tab_login:
            with st.form("form_login_pro"):
                u_in = st.text_input("Usuario", placeholder="Ej. admin, carlos o scout")
                p_in = st.text_input("Contraseña", type="password", placeholder="••••••••")
                btn_entrar = st.form_submit_button("Ingresar a la Plataforma", use_container_width=True, type="primary")

                if btn_entrar:
                    usr_doc = autenticar_usuario(u_in, p_in)
                    if usr_doc:
                        st.session_state.usuario_activo = usr_doc
                        st.rerun()
                    else:
                        st.error("Usuario o contraseña incorrectos. Verifica tus datos.")

            with st.expander("Accesos rápidos de demostración (Roles RBAC)"):
                st.markdown(
                    "- **Administrador (`admin` / `123`):** Control total CRUD, cierre de jornadas y auditoría.\n"
                    "- **Manager DT (`carlos` / `123`):** Gestiona su propio equipo (`EQ-01`), fichajes y capitán.\n"
                    "- **Analista Scout (`scout` / `123`):** Modo consulta de mercado, estadísticas y clasificación."
                )

        with tab_registro:
            with st.form("form_registro_pro"):
                r_nombre = st.text_input("Tu Nombre Completo", placeholder="Ej. Carlos Landa")
                r_equipo = st.text_input("Nombre de tu Club Fantasy", placeholder="Ej. Tiburones del Puerto FC")
                rc1, rc2 = st.columns(2)
                r_user = rc1.text_input("Usuario deseado", placeholder="Ej. dt_carlos")
                r_pass = rc2.text_input("Contraseña", type="password", placeholder="Crea una clave")

                if st.form_submit_button("Crear Cuenta y Equipo Fantasy", use_container_width=True, type="primary"):
                    if r_nombre.strip() and r_equipo.strip() and r_user.strip() and r_pass.strip():
                        ok, msg = registrar_nuevo_manager(r_nombre, r_user, r_pass, r_equipo)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)
                    else:
                        st.warning("Completa todos los campos para crear tu equipo.")
    st.stop()


# = = = = = Interfaz Principal y Barra Lateral Estilizada = = = = =

u_act = st.session_state.usuario_activo
rol_actual = u_act["rol"]
equipos_lista = obtener_equipos()

if not equipos_lista:
    st.warning("Base de datos vacía. Ejecuta primero en terminal: py scripts/01_cargar_datos.py")
    st.stop()

max_jornada = max((len(e.get("historial_jornadas", [])) for e in equipos_lista), default=1)
eq_usuario = next((e for e in equipos_lista if e["equipo_id"] == u_act.get("equipo_id")), None)

with st.sidebar:
    logo_sb = obtener_logo_svg(56)
    st.markdown(
        f'<div class="sb-brand-card">'
        f'<div class="sb-logo-wrap">{logo_sb}</div>'
        f'<div class="sb-title">DraftPulse</div>'
        f'<div class="sb-subtitle">Fantasy League</div>'
        f'<div class="sb-db-pill">MongoDB · draftpulse_bd</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Iniciales del usuario para avatar centrado
    partes_usr = u_act["nombre"].split()
    ini_usr = (partes_usr[0][0] + partes_usr[-1][0]).upper() if len(partes_usr) > 1 else u_act["nombre"][:2].upper()

    dato_izq_lbl = "Club Asignado" if eq_usuario else "Equipos Liga"
    dato_izq_val = eq_usuario["equipo_id"] if eq_usuario else f"{len(equipos_lista)} Clubes"
    dato_der_lbl = "Presupuesto" if eq_usuario else "Jornada Actual"
    dato_der_val = f"€{eq_usuario['presupuesto']:.1f}M" if eq_usuario else f"Jornada {max_jornada}"

    st.markdown(
        f'<div class="sb-profile-card">'
        f'<div class="sb-avatar">{ini_usr}</div>'
        f'<div class="sb-user-name">{u_act["nombre"]}</div>'
        f'<div class="sb-role-badge">ROL: {rol_actual.upper()}</div>'
        f'<div class="sb-mini-grid">'
        f'<div class="sb-mini-box"><div class="sb-mini-label">{dato_izq_lbl}</div><div class="sb-mini-val">{dato_izq_val}</div></div>'
        f'<div class="sb-mini-box"><div class="sb-mini-label">{dato_der_lbl}</div><div class="sb-mini-val">{dato_der_val}</div></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if st.button("Cerrar Sesión", use_container_width=True):
        st.session_state.usuario_activo = None
        st.rerun()

st.markdown(
    f'<div class="topbar-brand">'
    f'<div><span class="brand-title">DraftPulse</span><span class="brand-badge">FANTASY LEAGUE</span></div>'
    f'<div style="color:#94a3b8; font-size:0.86rem;">Sesión: <strong style="color:#fff;">{u_act["nombre"]}</strong> ({rol_actual.upper()})</div>'
    f'</div>',
    unsafe_allow_html=True,
)

tab_fantasy, tab_clasificacion, tab_admin = st.tabs([
    "FANTASY & SCOUTING",
    "CLASIFICACIÓN JORNADA A JORNADA",
    "ADMINISTRACIÓN Y AUDITORÍA",
])


# = = = = = Pestaña 1: Mercado Estético y Cancha Táctica = = = = =

with tab_fantasy:
    todos_jug = buscar_futbolistas()
    mapa_jug = {j["jugador_id"]: j for j in todos_jug}

    # Si es manager, fija su equipo; si es admin o scout permite revisar todos
    if rol_actual == "manager" and "equipo_id" in u_act:
        equipo_sel = next((e for e in equipos_lista if e["equipo_id"] == u_act["equipo_id"]), equipos_lista[0])
        st.caption(f"Gestionando tu plantilla oficial: **{equipo_sel['nombre_equipo']}** (Formación 1-2-2-2)")
    else:
        c_eq, c_desc = st.columns([1.2, 2])
        with c_eq:
            nombres_eq = {f"{e['nombre_equipo']} — DT: {e['manager']}": e for e in equipos_lista}
            eleccion = st.selectbox("Seleccionar Equipo de la Liga:", list(nombres_eq.keys()))
            equipo_sel = nombres_eq[eleccion]
        with c_desc:
            st.write("")
            st.caption(f"Modo **{rol_actual.upper()}** · Formación 1-2-2-2 · Presupuesto tope de liga")

    col_izq, col_der = st.columns([1.2, 1], gap="large")

    # Columna izquierda: Tabla estilizada y tarjeta polimórfica
    with col_izq:
        st.markdown("#### Mercado y Scouting de Futbolistas")
        f1, f2, f3, f4 = st.columns([1.5, 0.9, 1.1, 0.9])
        with f1:
            txt_busq = st.text_input("Buscar", placeholder="Nombre o club...", label_visibility="collapsed")
        with f2:
            pos_busq = st.selectbox("Posición", ["Todas", "POR", "DEF", "MED", "DEL"], label_visibility="collapsed")
        with f3:
            max_p = st.slider("Precio máx", 5.0, 20.0, 20.0, 0.5, label_visibility="collapsed")
        with f4:
            solo_act = st.checkbox("Activos", value=False)

        filtrados = buscar_futbolistas(texto=txt_busq, posicion=pos_busq, precio_max=max_p, solo_activos=solo_act)

        if filtrados:
            filas_mercado = []
            for j in filtrados:
                ratio = round(j["puntos_totales"] / j["precio"], 2) if j["precio"] > 0 else 0.0
                filas_mercado.append({
                    "ID": j["jugador_id"],
                    "Futbolista": j["nombre"],
                    "Club": j["club"],
                    "Pos": j["posicion"],
                    "Precio": float(j["precio"]),
                    "Puntos": int(j["puntos_totales"]),
                    "Eficiencia": ratio,
                    "Estado": "Activo" if j["activo"] else "Baja",
                })

            df_mercado = pd.DataFrame(filas_mercado)
            st.dataframe(
                df_mercado,
                use_container_width=True,
                hide_index=True,
                height=295,
                column_config={
                    "ID": st.column_config.TextColumn("ID", width="small"),
                    "Futbolista": st.column_config.TextColumn("Futbolista", width="medium"),
                    "Club": st.column_config.TextColumn("Club", width="medium"),
                    "Pos": st.column_config.TextColumn("Pos", width="small"),
                    "Precio": st.column_config.NumberColumn("Valor", format="€%.1fM", width="small"),
                    "Puntos": st.column_config.ProgressColumn("Puntos", min_value=0, max_value=80, format="%d pts"),
                    "Eficiencia": st.column_config.NumberColumn("Pts/M", format="%.2f", width="small"),
                    "Estado": st.column_config.TextColumn("Estado", width="small"),
                },
            )

            # Inspección de campos polimórficos según posición
            opciones_inspeccion = {f"{j['nombre']} ({j['club']} · {j['posicion']})": j for j in filtrados}
            sel_insp = st.selectbox("Ver estadísticas detalladas del jugador", list(opciones_inspeccion.keys()))
            j_det = opciones_inspeccion[sel_insp]

            if j_det["posicion"] == "POR":
                stat_extra = f"Atajadas: <strong>{j_det.get('atajadas') or 0}</strong> · Goles: <strong>{j_det.get('goles', 0)}</strong>"
            else:
                stat_extra = f"Goles: <strong>{j_det.get('goles', 0)}</strong> · Asistencias: <strong>{j_det.get('asistencias', 0)}</strong>"

            chips_html = "".join(f'<span class="tag-chip">{t}</span>' for t in (j_det.get("etiquetas") or []))
            st.markdown(
                f'<div class="scout-card">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<div><strong style="font-size:1.05rem; color:#fff;">{j_det["nombre"]}</strong> '
                f'<span style="color:#6085ff; font-weight:700;">[{j_det["posicion"]}]</span>'
                f'<div style="color:#94a3b8; font-size:0.84rem; margin-top:2px;">Club: {j_det["club"]} · Valor: €{j_det["precio"]:.1f}M · {stat_extra}</div></div>'
                f'<div style="text-align:right;"><span style="font-size:1.25rem; font-weight:900; color:#38bdf8;">{j_det["puntos_totales"]} pts</span></div>'
                f'</div>'
                f'<div style="margin-top:8px;">{chips_html}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.info("No hay futbolistas que coincidan con los filtros seleccionados.")

    # Columna derecha: Cancha táctica y gestión de plantilla
    with col_der:
        st.markdown(renderizar_cancha_html(equipo_sel, mapa_jug), unsafe_allow_html=True)

        if rol_actual in ["admin", "manager"]:
            st.write("")
            with st.expander("Gestionar Fichajes y Capitán", expanded=True):
                c_cap1, c_cap2 = st.columns([2, 1])
                opciones_cap = {
                    f"{mapa_jug[jid]['nombre']} ({mapa_jug[jid]['posicion']})": jid
                    for jid in equipo_sel["plantilla"]
                    if jid in mapa_jug
                }
                idx_cap = list(opciones_cap.values()).index(equipo_sel["capitan_id"]) if equipo_sel["capitan_id"] in opciones_cap.values() else 0
                with c_cap1:
                    nuevo_cap_lbl = st.selectbox("Capitán (duplica puntos):", list(opciones_cap.keys()), index=idx_cap)
                with c_cap2:
                    st.write("")
                    st.write("")
                    if st.button("Asignar Capitán", use_container_width=True):
                        ok, msg = cambiar_capitan(equipo_sel["equipo_id"], opciones_cap[nuevo_cap_lbl], u_act["usuario"], rol_actual)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

                st.divider()

                fc1, fc2 = st.columns(2)
                with fc1:
                    salientes = {
                        f"{mapa_jug[jid]['nombre']} ({mapa_jug[jid]['posicion']} · €{mapa_jug[jid]['precio']}M)": jid
                        for jid in equipo_sel["plantilla"]
                        if jid in mapa_jug
                    }
                    sale_lbl = st.selectbox("Sale:", list(salientes.keys()))
                    sale_id = salientes[sale_lbl]
                    pos_req = mapa_jug[sale_id]["posicion"]

                with fc2:
                    candidatos = [
                        j for j in todos_jug
                        if j["posicion"] == pos_req and j["jugador_id"] not in equipo_sel["plantilla"] and j["activo"]
                    ]
                    entrantes = {
                        f"{j['nombre']} (€{j['precio']}M · {j['puntos_totales']} pts)": j["jugador_id"]
                        for j in candidatos
                    }
                    if entrantes:
                        entra_lbl = st.selectbox(f"Entra ({pos_req}):", list(entrantes.keys()))
                        entra_id = entrantes[entra_lbl]
                    else:
                        entra_id = None
                        st.caption("Sin reemplazos activos.")

                if entra_id and st.button("Confirmar Transferencia", type="primary", use_container_width=True):
                    ok, msg = fichar_jugador(equipo_sel["equipo_id"], sale_id, entra_id, u_act["usuario"], rol_actual)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
        else:
            st.info("Modo Analista (Solo Lectura): Inicia sesión como 'carlos' o 'admin' para modificar plantillas.")


# = = = = = Pestaña 2: Clasificación Acumulada Jornada a Jornada (Aggregate) = = = = =

with tab_clasificacion:
    metricas = obtener_metricas_resumen()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Catálogo Total", metricas["total_jugadores"])
    m2.metric("Jugadores Activos", metricas["activos"])
    m3.metric("Estrellas (>=45 pts)", metricas["estrellas"])
    m4.metric("Equipos en Liga", metricas["total_equipos"])

    st.divider()
    c_sl, _ = st.columns([1, 2])
    with c_sl:
        j_corte = st.slider("Mostrar puntaje acumulado hasta la Jornada:", 1, max_jornada, max_jornada)

    tabla_agg = obtener_tabla_posiciones(hasta_jornada=j_corte)
    if tabla_agg:
        df_pos = pd.DataFrame(tabla_agg).drop(columns=["_id"])
        df_pos.insert(0, "Pos", range(1, len(df_pos) + 1))
        st.dataframe(
            df_pos,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pos": st.column_config.NumberColumn("#", width="small"),
                "Puntos_Acumulados": st.column_config.ProgressColumn(
                    "Puntos Acumulados", min_value=0, max_value=max(500, int(df_pos["Puntos_Acumulados"].max()) + 40), format="%d pts"
                ),
            },
        )

    filas_evo = []
    for eq in equipos_lista:
        acum = 0
        for item in sorted(eq.get("historial_jornadas", []), key=lambda x: x["jornada"]):
            if item["jornada"] <= j_corte:
                acum += item["puntos"]
                filas_evo.append({
                    "Equipo": eq["nombre_equipo"],
                    "Jornada": f"J{item['jornada']}",
                    "Puntos Acumulados": acum,
                    "Puntos Jornada": item["puntos"],
                })

    if filas_evo:
        fig = px.line(
            pd.DataFrame(filas_evo),
            x="Jornada",
            y="Puntos Acumulados",
            color="Equipo",
            markers=True,
            hover_data=["Puntos Jornada"],
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="#131c31",
            plot_bgcolor="#131c31",
            title="Evolución de Puntos Acumulados Jornada a Jornada",
        )
        st.plotly_chart(fig, use_container_width=True)


# = = = = = Pestaña 3: Administración CRUD, Jornadas y Bitácora = = = = =

with tab_admin:
    if rol_actual != "admin":
        st.warning("Acceso Restringido: Solo el rol 'ADMIN' tiene permisos para ejecutar operaciones globales y ver la bitácora.")
    else:
        sig_j = max_jornada + 1
        st.markdown(f"#### 1. Simular y Cerrar Jornada {sig_j}")
        if st.button(f"Cerrar Jornada {sig_j} y Acumular Puntos en la Liga", type="primary"):
            todos = buscar_futbolistas()
            pts_sim = {j["jugador_id"]: (random.randint(2, 14) if j["activo"] else 0) for j in todos}
            ok, msg = registrar_nueva_jornada(sig_j, pts_sim, u_act["usuario"], rol_actual)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

        st.divider()
        st.markdown("#### 2. Registrar Nuevo Futbolista")
        with st.form("form_alta_jug"):
            a1, a2, a3 = st.columns(3)
            nid = a1.text_input("ID Único", placeholder="J25")
            nnom = a2.text_input("Nombre Completo", placeholder="Jamal Musiala")
            nclub = a3.text_input("Club Real", placeholder="Bayern Munich")

            a4, a5, a6 = st.columns(3)
            npos = a4.selectbox("Posición", ["POR", "DEF", "MED", "DEL"])
            nprec = a5.number_input("Precio (M)", 4.0, 20.0, 11.0, 0.5)
            npts = a6.number_input("Puntos Iniciales", 0, 100, 0)

            if st.form_submit_button("Guardar en MongoDB", type="primary"):
                if nid.strip() and nnom.strip():
                    doc = {
                        "jugador_id": nid.strip().upper(),
                        "nombre": nnom.strip(),
                        "club": nclub.strip() or "Sin Club",
                        "posicion": npos,
                        "precio": float(nprec),
                        "puntos_totales": int(npts),
                        "activo": True,
                        "goles": 0,
                        "asistencias": 0,
                        "atajadas": 0 if npos == "POR" else None,
                        "etiquetas": ["Titular"],
                    }
                    ok, msg = registrar_futbolista(doc, u_act["usuario"], rol_actual)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.error("Captura ID y Nombre.")

        st.divider()
        c_u, c_d = st.columns(2)
        todos_adm = buscar_futbolistas()
        mapa_adm = {f"{j['jugador_id']} - {j['nombre']}": j for j in todos_adm}

        with c_u:
            st.markdown("#### 3. Editar Futbolista y Etiquetas")
            sel_u = st.selectbox("Seleccionar futbolista:", list(mapa_adm.keys()))
            j_ed = mapa_adm[sel_u]
            p_ed = st.number_input("Precio (M):", 1.0, 25.0, float(j_ed["precio"]), 0.5)
            act_ed = st.checkbox("Activo", value=bool(j_ed["activo"]))
            if st.button("Actualizar Datos"):
                if actualizar_futbolista(j_ed["jugador_id"], p_ed, act_ed, u_act["usuario"], rol_actual):
                    st.success("Actualizado.")
                    st.rerun()

            etq = st.text_input("Etiqueta:", placeholder="En Racha")
            b1, b2 = st.columns(2)
            if b1.button("Agregar Etiqueta") and etq.strip():
                gestionar_etiqueta(j_ed["jugador_id"], etq, True, u_act["usuario"], rol_actual)
                st.rerun()
            if b2.button("Quitar Etiqueta") and etq.strip():
                gestionar_etiqueta(j_ed["jugador_id"], etq, False, u_act["usuario"], rol_actual)
                st.rerun()

            pos_m = st.selectbox("Bono masivo por posición:", ["POR", "DEF", "MED", "DEL"], key="pm")
            if st.button("Aplicar Bono Masivo"):
                n_mod = aplicar_estado_masivo_posicion(pos_m, "Bono Semanal", u_act["usuario"], rol_actual)
                st.success(f"{n_mod} documentos modificados.")

        with c_d:
            st.markdown("#### 4. Eliminar Futbolista")
            sel_d = st.selectbox("Futbolista a eliminar:", list(mapa_adm.keys()), key="sd")
            j_del = mapa_adm[sel_d]
            if st.button("Eliminar Futbolista"):
                ok, msg = eliminar_futbolista(j_del["jugador_id"], u_act["usuario"], rol_actual)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        st.divider()
        st.markdown("#### 5. Bitácora de Auditoría de Seguridad")
        logs = obtener_auditoria(15)
        if logs:
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
        else:
            st.caption("Aún no hay movimientos registrados en esta sesión.")