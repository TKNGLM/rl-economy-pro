import streamlit as st
import random
import time
import json
import os
import pandas as pd
from datetime import datetime

# --- CONFIGURACIÓN DE ARCHIVO DE GUARDADO ---
SAVES_FILE = "save_game.json"

def guardar_datos():
    """Guarda la sesión actual en el archivo JSON"""
    try:
        datos = {
            "inventario": st.session_state.inventario,
            "creditos": st.session_state.creditos,
            "recompensa_reclamada": st.session_state.recompensa_reclamada,
            "historial_fortuna": st.session_state.historial_fortuna
        }
        with open(SAVES_FILE, "w") as f:
            json.dump(datos, f)
    except Exception as e:
        st.error(f"Error al guardar datos: {e}")

def cargar_datos():
    """Carga datos del archivo JSON con manejo de errores de corrupción"""
    if os.path.exists(SAVES_FILE):
        try:
            with open(SAVES_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            # Si el archivo está corrupto o vacío, devolvemos None para reiniciar
            return None
    return None

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="RL Economy Pro", page_icon="🏎️", layout="wide")

# --- CSS AVANZADO: DISEÑO GLASSMORPHISM Y FONDO ---
st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("https://images.wallpapersden.com/image/download/rocket-league-game-wallpaper_bWlmb2a.jpg");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    /* Overlay oscuro para legibilidad */
    .stApp::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background-color: rgba(0, 0, 0, 0.7);
        z-index: -1;
    }}

    /* Tarjetas Glassmorphism */
    .item-card {{
        background-color: rgba(26, 28, 35, 0.8);
        backdrop-filter: blur(12px);
        border-radius: 20px;
        padding: 20px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px rgba(0,0,0,0.6);
        transition: all 0.3s ease;
        margin-bottom: 20px;
    }}
    .item-card:hover {{
        transform: translateY(-8px);
        border-color: #FFD700;
        background-color: rgba(40, 42, 48, 0.9);
    }}
    
    .stat-label {{
        font-size: 13px;
        color: #bbb;
        text-transform: uppercase;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    .stat-value {{
        font-size: 26px;
        color: #fff;
        font-weight: bold;
    }}
    
    .stButton > button {{
        border-radius: 12px !important;
        font-weight: bold !important;
        text-transform: uppercase !important;
        background-color: #FFD700 !important;
        color: black !important;
        border: none !important;
        transition: all 0.2s !important;
    }}
    .stButton > button:hover {{
        background-color: #fff !important;
        transform: scale(1.02);
    }}
    </style>
    """, unsafe_allow_html=True)

# --- CONFIGURACIÓN DE DATOS ---
RAREZAS_ORDEN = ["Común", "No Común", "Raro", "Muy Raro", "Importado", "Exótico", "Mercado Negro"]
PRECIOS_BASE = {
    "Mercado Negro": 5000, "Exótico": 1200, "Importado": 400,
    "Muy Raro": 150, "Raro": 50, "No Común": 20, "Común": 10
}
COLORES = {
    "Mercado Negro": "#FFD700", "Exótico": "#E600FF", "Importado": "#FF0000",
    "Muy Raro": "#00A2FF", "Raro": "#00FF00", "No Común": "#BADA55", "Común": "#FFFFFF"
}
ITEMS_POOL = {
    "Mercado Negro": ["Titanium White Octane", "Black Diecast", "White Breakout", "Symmetrical", "Zombisonic", "Pyro", "Rip Casino"],
    "Exótico": ["Mainframe", "Sleek", "Firestarter", "Sledgehammer", "Nitro", "Maverick"],
    "Importado": ["Octane", "Dominus", "Breakout", "Plasmant", "Savoy", "Road Hog"],
    "Muy Raro": ["Tornado", "Lightning", "Nitro", "Smasher", "Aftershock"],
    "Raro": ["Basic Wheels", "Standard Decal", "Small Antenna", "Bumper Sticker"],
    "No Común": ["Simple Paint", "Basic Boost", "Common Decal"],
    "Común": ["Common Goal", "Basic Ball", "Default Wheels"]
}

# --- FUNCIONES DE SOPORTE ---
def hex_to_rgba(hex_color, opacity=0.8):
    """Convierte color HEX a RGBA para el CSS de las tarjetas"""
    hex_color = hex_color.lstrip('#')
    rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {opacity})"

def generar_url_imagen(nombre, rareza):
    """Genera imagen dinámica segura"""
    color = COLORES.get(rareza, "#FFFFFF").replace("#", "")
    texto = nombre.replace(" ", "_")
    return f"https://placehold.co/150x150/{color}/000000?text={texto}"

# --- INICIALIZACIÓN de ESTADOS ---
datos_guardados = cargar_datos()

if 'inventario' not in st.session_state:
    st.session_state.inventario = datos_guardados.get('inventario', []) if datos_guardados else []
if 'creditos' not in st.session_state:
    st.session_state.creditos = datos_guardados.get('creditos', 1000) if datos_guardados else 1000
if 'recompensa_reclamada' not in st.session_state:
    st.session_state.recompensa_reclamada = datos_guardados.get('recompensa_reclamada', False) if datos_guardados else False
if 'historial_fortuna' not in st.session_state:
    st.session_state.historial_fortuna = datos_guardados.get('historial_fortuna', []) if datos_guardados else []

if 'opening_box' not in st.session_state:
    st.session_state.opening_box = False

# MIGRACIÓN DE IMÁGENES (Seguridad total)
for item in st.session_state.inventario:
    if 'imagen' not in item:
        item['imagen'] = generar_url_imagen(item['nombre'], item['rareza'])

# --- LÓGICA DE ECONOMÍA ---
if 'market_trend' not in st.session_state:
    st.session_state.market_trend = random.uniform(0.85, 1.15)

def obtener_valor_item(rareza):
    base = PRECIOS_BASE[rareza]
    variacion = random.uniform(0.9, 1.1)
    return int(base * st.session_state.market_trend * variacion)

def calcular_fortuna_total():
    valor_inv = sum(item['valor'] for item in st.session_state.inventario)
    return st.session_state.creditos + valor_inv

def registrar_fortuna():
    ahora = datetime.now().strftime("%H:%M:%S")
    fortuna = calcular_fortuna_total()
    st.session_state.historial_fortuna.append({"hora": ahora, "valor": fortuna})
    st.session_state.historial_fortuna = st.session_state.historial_fortuna[-20:]
    guardar_datos()

def abrir_caja_animada(tipo):
    costo = 100 if tipo == "Estándar" else 1500
    if st.session_state.creditos < costo:
        st.error(f"❌ Créditos insuficientes (Necesitas {costo})")
        return None

    st.session_state.opening_box = True
    st.session_state.creditos -= costo
    
    try:
        status_text = st.empty()
        status_text.info("📦 Abriendo caja...")
        time.sleep(0.7)
        status_text.info("🔍 Analizando rareza...")
        time.sleep(0.7)
        status_text.empty()

        probs = {"Mercado Negro": 0.01, "Exótico": 0.04, "Importado": 0.10, "Muy Raro": 0.20, "Raro": 0.30, "No Común": 0.20, "Común": 0.15} if tipo == "Estándar" else \
                {"Mercado Negro": 0.08, "Exótico": 0.15, "Importado": 0.30, "Muy Raro": 0.25, "Raro": 0.12, "No Común": 0.07, "Común": 0.03}
        
        rarezas = list(probs.keys())
        pesos = list(probs.values())
        rareza_ganada = random.choices(rarezas, weights=pesos, k=1)[0]
        item_ganado = random.choice(ITEMS_POOL[rareza_ganada])
        
        nuevo_item = {
            "id": random.randint(1000, 999999),
            "nombre": item_ganado,
            "rareza": rareza_ganada,
            "valor": obtener_valor_item(rareza_ganada),
            "imagen": generar_url_imagen(item_ganado, rareza_ganada)
        }
        st.session_state.inventario.append(nuevo_item)
        registrar_fortuna()
        return nuevo_item
    finally:
        st.session_state.opening_box = False

# --- INTERFAZ PRINCIPAL ---
st.title("🏎️ RL Economy Simulator: Pro Edition")

# Header
h_col1, h_col2, h_col3 = st.columns([2, 1, 1])
with h_col1:
    st.markdown(f"""
        <div style="background: rgba(34, 34, 34, 0.7); padding: 20px; border-radius: 20px; border-left: 8px solid #FFD700; color: white; backdrop-filter: blur(10px);">
            <div class="stat-label">Saldo Actual</div>
            <div class="stat-value" style="color: #FFD700;">💰 {st.session_state.creditos} Créditos</div>
        </div>
    """, unsafe_allow_html=True)

with h_col2:
    trend_color = "green" if st.session_state.market_trend >= 1 else "red"
    trend_text = "Sube 📈" if st.session_state.market_trend >= 1 else "Baja 📉"
    st.markdown(f"""
        <div style="background: rgba(26, 28, 35, 0.7); padding: 15px; border-radius: 20px; text-align:center; color: white; border: 1px solid rgba(255,255,255,0.1); backdrop-filter: blur(10px);">
            <div class="stat-label">Mercado</div>
            <div style="font-size: 20px; font-weight: bold; color: {trend_color};">{trend_text}</div>
        </div>
    """, unsafe_allow_html=True)

with h_col3:
    if not st.session_state.recompensa_reclamada:
        if st.button("🎁 Reclamar Regalo Diario", use_container_width=True, disabled=st.session_state.opening_box):
            st.session_state.creditos += 200
            st.session_state.recompensa_reclamada = True
            guardar_datos()
            st.rerun()
    else:
        st.markdown('<div style="background: rgba(26, 28, 35, 0.7); padding: 15px; border-radius: 20px; text-align:center; color: #666; border: 1px solid rgba(255,255,255,0.1); backdrop-filter: blur(10px);">🎁 Regalo Reclamado</div>', unsafe_allow_html=True)

tab_tienda, tab_inv, tab_trade, tab_stats = st.tabs(["🏪 Tienda", "🎒 Inventario", "🔄 Trade-Up", "📈 Análisis"])

# --- PESTAÑA 1: TIENDA ---
with tab_tienda:
    st.subheader("🛒 Catálogo de Cajas")
    c1, c2 = st.columns(2)
    
    logo_estandar = "https://placehold.co/150x150/333/FFD700?text=STANDARD+BOX"
    logo_premium = "https://placehold.co/150x150/000044/00A2FF?text=PREMIUM+BOX"
    
    with c1:
        st.markdown(f"""
            <div class="item-card">
                <img src="{logo_estandar}" style="border-radius:15px; margin-bottom:10px; border: 3px solid #555;">
                <div style="color:white; font-size:22px; font-weight:bold;">Caja Estándar</div>
                <div style="color:#aaa; margin-bottom:10px;">Costo: 100 Cr | Suerte: Normal</div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Abrir Caja Estándar", use_container_width=True, disabled=st.session_state.opening_box):
            item = abrir_caja_animada("Estándar")
            if item:
                st.balloons()
                st.image(item['imagen'], width=120)
                st.success(f"🎊 ¡Obtuviste: {item['nombre']}!")

    with c2:
        st.markdown(f"""
            <div class="item-card" style="border-color: #00A2FF;">
                <img src="{logo_premium}" style="border-radius:15px; margin-bottom:10px; border: 3px solid #00A2FF;">
                <div style="color:white; font-size:22px; font-weight:bold;">Caja Premium</div>
                <div style="color:#aaa; margin-bottom:10px;">Costo: 1,500 Cr | Suerte: Épica</div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Abrir Caja Premium", use_container_width=True, disabled=st.session_state.opening_box):
            item = abrir_caja_animada("Premium")
            if item:
                st.snow()
                st.image(item['imagen'], width=120)
                st.success(f"🎊 ¡OBTUVISTE: {item['nombre']}!")

# --- PESTAÑA 2: INVENTARIO ---
with tab_inv:
    st.subheader("🎒 Tus Posesiones")
    if not st.session_state.inventario:
        st.info("Tu inventario está vacío. ¡Ve a la tienda!")
    else:
        if st.button("💰 Vender Basura (Común/No Común)", disabled=st.session_state.opening_box):
            total = 0
            filtro = []
            for i in st.session_state.inventario:
                if i['rareza'] in ["Común", "No Común"]: total += (i['valor'] * 0.95)
                else: filtro.append(i)
            st.session_state.creditos += int(total)
            st.session_state.inventario = filtro
            registrar_fortuna()
            st.success(f"Vendiste ítems por {int(total)} créditos.")
            st.rerun()

        cols = st.columns(4)
        for idx, item in enumerate(reversed(st.session_state.inventario)):
            with cols[idx % 4]:
                img_url = item.get('imagen', generar_url_imagen(item['nombre'], item['rareza']))
                rgba_bg = hex_to_rgba(COLORES[item['rareza']])
                st.markdown(f"""
                <div class="item-card" style="background-color: {rgba_bg}; color:white; border:2px solid #333;">
                    <img src="{img_url}" style="width:80px; border-radius:10px; border: 2px solid black;">
                    <div style="font-weight:bold; margin-top:5px;">{item['nombre']}</div>
                    <div style="font-size:12px; opacity:0.8;">{item['rareza']}</div>
                    <div style="font-weight:bold; font-size:18px; color:#00FF00;">{item['valor']} Cr</div
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Vender", key=f"sell_{item['id']}", disabled=st.session_state.opening_box):
                    precio_final = int(item['valor'] * 0.95)
                    st.session_state.creditos += precio_final
                    st.session_state.inventario = [i for i in st.session_state.inventario if i['id'] != item['id']]
                    registrar_fortuna()
                    st.rerun()

# --- PESTAÑA 3: TRADE-UP ---
with tab_trade:
    st.subheader("🔄 Sistema de Intercambio")
    st.write("Entrega 5 objetos de la misma rareza para subir de categoría.")
    
    conteo = {r: 0 for r in RAREZAS_ORDEN}
    for i in st.session_state.inventario:
        conteo[i['rareza']] += 1
    
    for rareza in RAREZAS_ORDEN[:-1]:
        siguiente = RAREZAS_ORDEN[RAREZAS_ORDEN.index(rareza) + 1]
        progreso = min(conteo[rareza] / 5, 1.0)
        st.markdown(f"**{rareza} $\rightarrow$ {siguiente}**")
        st.progress(progreso)
        
        col_info, col_btn = st.columns([3, 1])
        with col_info:
            st.write(f"Tienes {conteo[rareza]}/5 objetos")
        with col_btn:
            if conteo[rareza] >= 5:
                if st.button(f"Intercambiar", key=f"trade_{rareza}", disabled=st.session_state.opening_box):
                    eliminados = 0
                    nueva_lista = []
                    for i in st.session_state.inventario:
                        if i['rareza'] == rareza and eliminados < 5: eliminados += 1
                        else: nueva_lista.append(i)
                    st.session_state.inventario = nueva_lista
                    
                    nombre_sup = random.choice(ITEMS_POOL[siguiente])
                    item_superior = {
                        "id": random.randint(1000, 999999),
                        "nombre": nombre_sup,
                        "rareza": siguiente,
                        "valor": obtener_valor_item(siguiente),
                        "imagen": generar_url_imagen(nombre_sup, siguiente)
                    }
                    st.session_state.inventario.append(item_superior)
                    registrar_fortuna()
                    st.success(f"¡Éxito! Recibiste: {item_superior['nombre']}")
                    st.rerun()
            else:
                st.button("Bloqueado", disabled=True, key=f"btn_insuf_{rareza}")

# --- PESTAÑA 4: ANÁLISIS ---
with tab_stats:
    st.subheader("📈 Rendimiento de Cuenta")
    if len(st.session_state.historial_fortuna) < 2:
        st.info("Recopila más datos realizando acciones en el juego.")
    else:
        df = pd.DataFrame(st.session_state.historial_fortuna)
        st.line_chart(df.set_index("hora")["valor"])
        st.markdown(f"""
            <div style="background: rgba(26, 28, 35, 0.7); padding: 20px; border-radius: 20px; text-align:center; color:white; border:1px solid rgba(255,255,255,0.1); backdrop-filter: blur(10px);">
                <div class="stat-label">Fortuna Total Estimada</div>
                <div class="stat-value" style="color:#FFD700;">{calcular_fortuna_total()} Créditos</div>
            </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
if st.button("🔄 Resetear Todo el Progreso", disabled=st.session_state.opening_box):
    if os.path.exists(SAVES_FILE): os.remove(SAVES_FILE)
    st.session_state.clear()
    st.rerun()
