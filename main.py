"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║  APPLICATION DE CALCUL SCIENTIFIQUE PRO                     ║
║  Simulation Avancée • Laboratoire de Physique Numérique et Modélisation Scientifique ║
║  Version: 2.0.0 | Mode: Production                          ║
║                                                              ║
║  © 2026 Papa Samba Fall - Tous droits réservés              ║
║  Ce projet est la propriété exclusive de Papa Samba Fall.   ║
║  Toute reproduction, modification ou utilisation sans       ║
║  autorisation préalable est strictement interdite.          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from typing import Optional
import logging

# ─────────────────────────────────────────
#  CONFIGURATION LOGGING
# ─────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────
#  CONFIG PAGE - Streamlit
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Calcul Scientifique PRO - LPN-MS",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com",
        "Report a bug": "https://github.com",
        "About": "Application de simulation scientifique avancée v2.0.0 - LPN-MS"
    }
)

# ─────────────────────────────────────────
#  CONFIGURATION DES MODULES
# ─────────────────────────────────────────
module_pages = {
    "Laser de simulation":  ("laser_simulation", "laser_page", "💡"),
    "Navier-Stokes":        ("navier_stokes", "navier_stokes_page", "🌊"),
    "Énergie":              ("energy", "energy_page", "⚡"),
    "Analyse Numérique":          ("analyse_numerique", "analyse_numerique_page", "🔢"),
    "Outils de Signal":     ("signal_tools", "signal_page", "📡"),
    "Automatique":          ("automatique", "automatique_page", "⚙️"),
    "Optimisation":         ("optimisation", "optimisation_page", "🎯"),
    "Science des données":  ("data_science", "data_science_page", "📊"),
    "Électronique Analogique": ("electronique_analogique", "electronique_analogique_page", "🔌"),
    "Mécanique des Fluides": ("mecanique_fluides", "mecanique_fluides_page", "💧"),
    "Mécanique Quantique":  ("mecanique_quantique", "mecanique_quantique_page", "⚛️"),
    "Ondes & Vibrations":   ("ondes_vibrations", "ondes_vibrations_page", "🌊"),
    "Optique Ondulatoire":  ("optique_ondulatoire", "optique_ondulatoire_page", "🔭"),
    "Physique Nucléaire":   ("physique_nucleaire", "physique_nucleaire_page", "☢️"),
}


def load_module_page(module_name: str, page_name: str, titre: str, icone: str):
    """Charge un module à la demande et retourne sa fonction de page."""
    try:
        module = __import__(module_name, fromlist=[page_name])
        page_func = getattr(module, page_name)
        logger.info(f"✅ Module chargé à la demande : {module_name}")
        return page_func
    except Exception as e:
        logger.exception(f"❌ Erreur de chargement du module {module_name}: {e}")
        return make_unavailable_page(
            titre,
            icone,
            raison=f"Erreur de chargement: {e}"
        )


def make_route(module_name: str, page_name: str, titre: str, icone: str):
    """Génère une route qui charge le module à la demande."""
    def route():
        page_func = load_module_page(module_name, page_name, titre, icone)
        page_func()
    return route

# ─────────────────────────────────────────
#  VÉRIFICATION DROITS D'AUTEUR - PROTECTION ANTI-SUPPRESSION
# ─────────────────────────────────────────
def verify_copyright():
    """
    Fonction de protection des droits d'auteur.
    Vérifie que l'empreinte de Papa Samba Fall est présente dans le code.
    Si elle est supprimée, l'application refuse de démarrer.
    """
    try:
        with open(__file__, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_copyrights = [
            "© 2026 Papa Samba Fall - Tous droits réservés",
            "Ce projet est la propriété exclusive de Papa Samba Fall",
            "Papa Samba Fall"
        ]
        
        for copyright_text in required_copyrights:
            if copyright_text not in content:
                st.error("🚫 ERREUR DE SÉCURITÉ : Droits d'auteur violés")
                st.error("Cette application est la propriété exclusive de Papa Samba Fall.")
                st.error("Toute modification non autorisée est interdite.")
                st.stop()
                return False
        
        logger.info("✅ Droits d'auteur vérifiés - Application autorisée")
        return True
        
    except Exception as e:
        st.error("🚫 ERREUR : Impossible de vérifier les droits d'auteur")
        st.stop()
        return False

# Vérifier les droits d'auteur avant de continuer
if not verify_copyright():
    st.stop()

# ─────────────────────────────────────────
#  CHARGEMENT DU CSS
# ─────────────────────────────────────────
try:
    with open("main.css", encoding="utf-8") as f:
        css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        logger.info("✅ CSS chargé avec succès")
except FileNotFoundError:
    logger.warning("⚠️ Fichier main.css non trouvé")
    st.warning("CSS non disponible - interface en mode basique")
except Exception as e:
    logger.error(f"❌ Erreur lors du chargement du CSS: {e}")

# ─────────────────────────────────────────
#  SESSION STATE — GESTION D'ÉTAT
# ─────────────────────────────────────────
# Initialiser l'état de session
if "page" not in st.session_state:
    st.session_state.page = "Accueil"
    logger.info("🔄 Session initialisée - Page: Accueil")

if "language" not in st.session_state:
    st.session_state.language = "fr"


def apply_theme() -> None:
    """Applique un thème clair en injectant un style CSS global."""
    css = """
    <style>
    html, body, .stApp, .main, .block-container, [data-testid="stSidebar"], [data-testid="stAppViewContainer"],
    .css-1d391kg, .css-1kyxreq, .css-1offfwp, .css-150dp76, .css-1cbj6b0, .css-6qob1r,
    .css-13rt2gv, .css-1t057ow, .css-1h9k5na, .css-8v656m, .css-16huue1,
    .stButton > button, button,
    input, textarea, select,
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea,
    .stSelectbox>div>div>div,
    .stSlider>div>div>div,
    .stExpander,
    .stCheckbox,
    .stRadio,
    .stTabs,
    .stMultiSelect {
        background: #f2f7fb !important;
        color: #1f2937 !important;
        border-color: rgba(113, 151, 255, 0.35) !important;
    }
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.94) !important;
        border-color: rgba(113, 151, 255, 0.18) !important;
    }
    .sidebar-chip {
        background: rgba(239, 246, 255, 0.95) !important;
        color: #1f2937 !important;
    }
    .sidebar-section-label,
    .sidebar-intro,
    .sidebar-logo-text .logo-text,
    .sidebar-logo-text .logo-pro,
    .stMarkdown,
    .stText,
    .section-header,
    .hero-title-block h1,
    .hero-title-block p,
    .hero-subline,
    .hero-chart-note {
        color: #1f2937 !important;
    }
    .hero-card {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 250, 252, 0.98)) !important;
        border-color: rgba(113, 151, 255, 0.18) !important;
        box-shadow: 0 24px 45px rgba(15, 23, 42, 0.08) !important;
    }
    .hero-topbar,
    .hero-actions {
        color: #1f2937 !important;
    }
    .hero-tag,
    .hero-badges span,
    .hero-action-pill {
        background: rgba(226, 232, 240, 0.85) !important;
        border-color: rgba(148, 163, 184, 0.32) !important;
        color: #0f172a !important;
    }
    .stButton > button,
    button {
        background: linear-gradient(135deg, rgba(0, 150, 255, 0.95), rgba(130, 70, 255, 0.9)) !important;
        color: #f5faff !important;
    }
    .stButton > button:hover,
    button:hover {
        background: linear-gradient(135deg, rgba(0, 170, 255, 0.95), rgba(150, 95, 255, 0.95)) !important;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def navigate(page: str) -> None:
    """
    Fonction de navigation entre les pages

    Args:
        page (str): Nom de la page à afficher
    """
    st.session_state.page = page
    logger.info(f"🔀 Navigation vers: {page}")


def module_button(label: str, icon: str, page: str, key: str) -> bool:
    """
    Crée un bouton de module avec navigation
    
    Args:
        label (str): Libellé du bouton
        icon (str): Emoji/icône du bouton
        page (str): Page cible de la navigation
        key (str): Clé unique du bouton
    
    Returns:
        bool: True si le bouton a été cliqué
    """
    return st.button(
        f"{icon}  {label}",
        key=key,
        use_container_width=True,
        on_click=navigate,
        args=(page,)
    )

# ─────────────────────────────────────────
#  SIDEBAR — NAVIGATION PRINCIPALE
# ─────────────────────────────────────────
with st.sidebar:
    # Logo & En-tête
    st.markdown("""
    <div class="sidebar-logo">
        <div class="logo-icon">⚛️</div>
        <div class="sidebar-logo-text">
            <div class="logo-text">Calcul Scientifique</div>
            <div class="logo-pro">PRO</div>
        </div>
    </div>
    <div class="sidebar-chip">LPN-MS</div>
    <div class="sidebar-intro">Système LPN-MS • Mode PRO • Application de calcul scientifique PRO</div>
    """, unsafe_allow_html=True)
    st.button(
        "🏠  Accueil",
        key="nav_accueil",
        use_container_width=True,
        on_click=navigate,
        args=("Accueil",)
    )

    st.divider()

    # ════════════════════════════════════════
    # 📊 MODULES PHYSIQUE
    # ════════════════════════════════════════
    st.markdown('<div class="sidebar-section-label">⚛️ Physique Numérique</div>', unsafe_allow_html=True)
    with st.expander("Modules Physique", expanded=True):
        modules_physique = {
            "Laser de simulation":   ("💡", "Laser de simulation"),
            "Navier-Stokes":         ("🌊", "Navier-Stokes"),
            "Énergie":               ("⚡", "Énergie"),
            "Ondes & Vibrations":    ("🌊", "Ondes & Vibrations"),
            "Optique Ondulatoire":   ("🔭", "Optique Ondulatoire"),
            "Mécanique des Fluides": ("💧", "Mécanique des Fluides"),
            "Mécanique Quantique":   ("⚛️", "Mécanique Quantique"),
            "Physique Nucléaire":    ("☢️", "Physique Nucléaire"),
            "Électronique Analogique": ("🔌", "Électronique Analogique"),
        }
        for label, (icon, page) in modules_physique.items():
            st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                use_container_width=True,
                on_click=navigate,
                args=(page,)
            )

    # ════════════════════════════════════════
    # 📐 MODULES MATHÉMATIQUES
    # ════════════════════════════════════════
    st.markdown('<div class="sidebar-section-label">📐 Mathématiques</div>', unsafe_allow_html=True)
    with st.expander("Modules Mathématiques", expanded=False):
        modules_maths = {
            "Analyse Numérique": ("📈", "Analyse Numérique"),
            "Optimisation":  ("🎯", "Optimisation"),
        }
        for label, (icon, page) in modules_maths.items():
            st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                use_container_width=True,
                on_click=navigate,
                args=(page,)
            )

    # ════════════════════════════════════════
    # 📡 SIGNAL & AUTOMATIQUE
    # ════════════════════════════════════════
    st.markdown('<div class="sidebar-section-label">📡 Signal & Automatique</div>', unsafe_allow_html=True)
    with st.expander("Modules Signal & Automatique", expanded=False):
        modules_signal = {
            "Outils de Signal": ("📡", "Outils de Signal"),
            "Automatique":      ("⚙️", "Automatique"),
        }
        for label, (icon, page) in modules_signal.items():
            st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                use_container_width=True,
                on_click=navigate,
                args=(page,)
            )

    # ════════════════════════════════════════
    # 📊 MODULES DONNÉES
    # ════════════════════════════════════════
    st.markdown('<div class="sidebar-section-label">📊 Données & Export</div>', unsafe_allow_html=True)
    with st.expander("Modules Données", expanded=False):
        modules_data = {
            "Science des données":  ("📊", "Science des données"),
        }
        for label, (icon, page) in modules_data.items():
            st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                use_container_width=True,
                on_click=navigate,
                args=(page,)
            )

    st.divider()

    # Footer Sidebar
    st.markdown("""
    <div style="text-align: center; margin-top: 20px; padding-top: 10px; border-top: 1px solid rgba(148,163,184,0.35);">
        <small style="color: rgba(51,65,85,0.72);">
            <strong>v2.0.0</strong> | Calcul Scientifique PRO<br>
            Mode Production • LPN-MS<br>
            <em>© 2026 Papa Samba Fall - Tous droits réservés</em>
        </small>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────
#  FONCTIONS PAR MODULE
# ─────────────────────────────────────────

def page_accueil():
    st.markdown("""
    <div class="hero-card">
        <div class="hero-topbar">
            <span class="hero-tag">Système LPN-MS</span>
            <div class="hero-badges">
                <span>Mode PRO</span>
            </div>
        </div>
        <div class="hero-title-block">
            <h1>Application de <span>Calcul Scientifique PRO - LPN-MS</span></h1>
            <p>Explorez l’univers caché derrière chaque équation avec LPN-MS. Visualisez des simulations néon, des courbes dynamiques et une interface laboratoire avancée.</p>
        </div>
        <div class="hero-actions">
            <div class="hero-action-pill">✔ Système stabilisé</div>
            <div class="hero-action-pill">✔ Scénarios préchargés</div>
            <div class="hero-action-pill">✔ Visualisation instantanée</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.button(
        "▶  Démarrer la simulation",
        key="cta_start",
        use_container_width=True,
        on_click=navigate,
        args=("Laser de simulation",)
    )

    st.markdown('<div class="hero-subline">Affichage clair • LPN-MS • Mode PRO</div>', unsafe_allow_html=True)

    x = np.linspace(-4, 4, 60)
    y = np.linspace(-4, 4, 60)
    X, Y = np.meshgrid(x, y)
    Z = (np.exp(-0.4*(X**2 + Y**2)) +
         0.5*np.exp(-1.5*((X-2)**2 + (Y-1)**2)) +
         0.4*np.exp(-1.5*((X+2)**2 + (Y+1)**2)) +
         0.35*np.exp(-1.5*((X-1)**2 + (Y+2)**2)))

    fig = go.Figure(data=[go.Surface(
        z=Z, x=X, y=Y,
        colorscale=[
            [0.0,  "rgba(14,0,40,0.9)"],
            [0.25, "rgba(60,0,150,0.9)"],
            [0.55, "rgba(0,100,200,0.96)"],
            [0.8,  "rgba(0,220,255,0.98)"],
            [1.0,  "rgba(220,250,255,1)"],
        ],
        showscale=False,
        lighting=dict(ambient=0.55, diffuse=0.75, specular=0.6, roughness=0.22),
        lightposition=dict(x=3, y=3, z=4),
        contours=dict(
            z=dict(show=True, usecolormap=True, highlightcolor="#5ee0ff", project_z=True)
        ),
    )])

    fig.update_layout(
        height=390,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(248,250,252,0)",
        plot_bgcolor="rgba(248,250,252,0)",
        scene=dict(
            bgcolor="rgba(255,255,255,0.02)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, showbackground=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, showbackground=False),
            zaxis=dict(showgrid=False, zeroline=False, showticklabels=False, showbackground=False),
            camera=dict(eye=dict(x=1.4, y=1.4, z=1.0)),
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="hero-chart-note">Hologramme scientifique 3D en temps réel • Effet LPN-MS</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Modules d’exploration</div>', unsafe_allow_html=True)

    modules_home = [
        ("Laser de simulation", "💡", "Laser de simulation"),
        ("Navier-Stokes", "🌊", "Navier-Stokes"),
        ("Énergie", "⚡", "Énergie"),
        ("Ondes & Vibrations", "🌊", "Ondes & Vibrations"),
        ("Optique Ondulatoire", "🔭", "Optique Ondulatoire"),
        ("Outils de Signal", "📡", "Outils de Signal"),
        ("Mécanique des Fluides", "💧", "Mécanique des Fluides"),
        ("Mécanique Quantique", "⚛️", "Mécanique Quantique"),
        ("Physique Nucléaire", "☢️", "Physique Nucléaire"),
    ]

    for row in [modules_home[i:i+3] for i in range(0, len(modules_home), 3)]:
        cols = st.columns(len(row), gap="large")
        for col, (label, icon, page) in zip(cols, row):
            with col:
                st.markdown(f"""
                    <div class="module-card module-card-home">
                        <span class="module-card-icon">{icon}</span>
                        <div class="module-card-label">{label}</div>
                    </div>
                """, unsafe_allow_html=True)
                module_button(label, icon, page, key=f"home_{label}")

    st.markdown("<div class=\"section-footer\">Cliquez sur un module pour explorer les simulations et analyses.</div>", unsafe_allow_html=True)

    # footer rendered globally after route selection


# ─────────────────────────────────────────
def page_placeholder(titre: str, icone: str, message: Optional[str] = None):
    st.title(f"{icone} {titre}")
    st.markdown("---")
    if message:
        st.warning(message)
    st.markdown(f"""
    <div class="panel-card" style="text-align:center; padding:60px 20px;">
        <div style="font-size:4rem; margin-bottom:16px; opacity:0.5;">{icone}</div>
        <h2 style="color:#1f2937; margin-bottom:10px;">Module en développement</h2>
        <p style="color:rgba(55,65,81,0.75);">Ce module sera disponible prochainement.</p>
    </div>
    """, unsafe_allow_html=True)


def make_unavailable_page(titre: str, icone: str, raison: str):
    def unavailable():
        page_placeholder(
            titre,
            icone,
            message=f"Ce module est temporairement indisponible : {raison}"
        )
    return unavailable


def page_cavity_advanced():
    """Page pour le module avancé de cavités optiques"""
    page_placeholder("Cavités Optiques Avancées", "🔬")


def page_signal_advanced():
    """Page pour le module avancé de traitement du signal"""
    page_placeholder("Outils de Signal Avancés", "🔬")


def page_data_science_advanced():
    """Page pour le module avancé de science des données"""
    page_placeholder("Science des données avancée", "🔬")


def page_not_found():
    page_placeholder(
        "Page introuvable",
        "❓",
        message="La page demandée n'a pas pu être affichée. Vérifiez le menu de navigation."
    )


# ─────────────────────────────────────────
#  ROUTEUR PRINCIPAL
# ─────────────────────────────────────────
page = st.session_state.page

routes = {
    "Accueil": page_accueil,
}

for page_label, (module_name, page_name, icone) in module_pages.items():
    routes[page_label] = make_route(module_name, page_name, page_label, icone)

selected_page = routes.get(page, page_not_found)
try:
    selected_page()
    apply_theme()
except Exception as e:
    logger.exception(f"Erreur lors de l'affichage de la page {page}: {e}")
    st.error("Une erreur interne est survenue pendant le rendu de la page.")
    st.error(str(e))
    page_not_found()
