import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.interpolate import (interp1d, CubicSpline, BarycentricInterpolator,
                                make_interp_spline, RBFInterpolator,
                                RegularGridInterpolator)
from scipy.optimize import curve_fit, fsolve, brentq, minimize_scalar
from scipy.integrate import quad, simpson, romb
from scipy import stats
from numpy.polynomial.polynomial import Polynomial
from numpy.polynomial import chebyshev, legendre
from interpolation import InterpolationEngine
import pandas as pd
import warnings
from integration import IntegrationSolver
from equ_diff import SolveurODE

warnings.filterwarnings('ignore')

def numerical_derivative(f, x, h=1e-5, n=1):
    """Dérivée numérique d'ordre n en utilisant la formule des différences finies."""
    if n == 1:
        return (f(x + h) - f(x - h)) / (2 * h)
    elif n == 2:
        return (f(x + h) - 2*f(x) + f(x - h)) / (h**2)
    else:
        # Pour les ordres supérieurs, utiliser une approche récursive
        return (numerical_derivative(f, x + h, h, n-1) - numerical_derivative(f, x - h, h, n-1)) / (2 * h)

# ============================================================
# FORMULAIRE SCIENTIFIQUE
# ============================================================
FORMULES = {
    "Polynôme de Lagrange": r"P_n(x) = \sum_{i=0}^{n} y_i \prod_{j\neq i} \frac{x-x_j}{x_i-x_j}",
    "Spline cubique": r"S_i(x) = a_i + b_i(x-x_i) + c_i(x-x_i)^2 + d_i(x-x_i)^3",
    "Erreur interpolation": r"|f(x) - P_n(x)| \leq \frac{M_{n+1}}{(n+1)!}\prod_{i=0}^n|x-x_i|",
    "Phénomène de Runge": r"f(x) = \frac{1}{1+25x^2} \quad \text{(oscille aux bords)}",
    "Nœuds de Chebyshev": r"x_k = \cos\left(\frac{2k+1}{2n+2}\pi\right), \quad k=0,\ldots,n",
    "Interpolation RBF": r"s(x) = \sum_{i=1}^n \lambda_i \phi(\|x - x_i\|)",
    "Régression linéaire": r"\hat{y} = \beta_0 + \beta_1 x, \quad \beta_1 = \frac{\sum(x_i-\bar{x})(y_i-\bar{y})}{\sum(x_i-\bar{x})^2}",
    "R² (coefficient)": r"R^2 = 1 - \frac{SS_{res}}{SS_{tot}} = 1 - \frac{\sum(y_i-\hat{y}_i)^2}{\sum(y_i-\bar{y})^2}",
    "RMSE": r"\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^n (y_i - \hat{y}_i)^2}",
    "MAE": r"\text{MAE} = \frac{1}{n}\sum_{i=1}^n |y_i - \hat{y}_i|",
    "Méthode de Newton": r"x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}",
    "Méthode de la sécante": r"x_{n+1} = x_n - f(x_n) \frac{x_n - x_{n-1}}{f(x_n) - f(x_{n-1})}",
    "Intégration Simpson": r"\int_a^b f(x) dx \approx \frac{h}{3} [f(a) + 4\sum_{i=1}^{n/2} f(a+(2i-1)h) + 2\sum_{i=1}^{n/2-1} f(a+2ih) + f(b)]",
    "Dérivée numérique": r"f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}",
    "Méthode d'Euler": r"y_{n+1} = y_n + h f(x_n, y_n)",
    "Runge-Kutta 4": r"y_{n+1} = y_n + \frac{h}{6} (k_1 + 2k_2 + 2k_3 + k_4)",
}

METHODES_INFO = {
    "Linéaire":         {"ordre": 1,  "dérivées": "C⁰", "oscille": False, "complexité": "O(n)"},
    "Cubique (Spline)": {"ordre": 3,  "dérivées": "C²", "oscille": False, "complexité": "O(n)"},
    "Lagrange":         {"ordre": "n-1",  "dérivées": "C∞", "oscille": True,  "complexité": "O(n²)"},
    "Nearest":          {"ordre": 0,  "dérivées": "C⁻¹","oscille": False, "complexité": "O(1)"},
    "Polynôme ordre N": {"ordre": "N","dérivées": "C∞", "oscille": True,  "complexité": "O(n²)"},
    "Chebyshev":        {"ordre": "N","dérivées": "C∞", "oscille": False, "complexité": "O(n²)"},
    "RBF (Gaussien)":   {"ordre": "∞","dérivées": "C∞", "oscille": False, "complexité": "O(n³)"},
    "B-Spline":         {"ordre": "k","dérivées": "Cᵏ⁻¹","oscille": False, "complexité": "O(n)"},
}

EXEMPLES_PREDIFINIS = {
    "Parabole":     ("0,1,2,3,4", "0,1,4,9,16",          "y = x²"),
    "Sinus":        ("0,0.5,1,1.5,2,2.5,3", "0,0.479,0.841,0.997,0.909,0.598,0.141", "y = sin(x)"),
    "Exponentielle":("0,0.5,1,1.5,2,2.5,3", "1,1.65,2.72,4.48,7.39,12.2,20.1",       "y = eˣ"),
    "Runge":        ("-1,-0.8,-0.6,-0.4,-0.2,0,0.2,0.4,0.6,0.8,1",
                     "0.038,0.058,0.099,0.200,0.500,1.000,0.500,0.200,0.099,0.058,0.038",
                     "y = 1/(1+25x²)"),
    "Données bruitées": ("0,1,2,3,4,5,6", "1.1,2.9,4.2,8.8,15.9,25.1,36.4",         "données réelles"),
    "Oscillant":    ("0,1,2,3,4,5,6,7",   "0,1,-1,0,1,-1,0,1",                       "signal périodique"),
    "Chebyshev test":("-1,-0.75,-0.5,-0.25,0,0.25,0.5,0.75,1",
                      "0.038,0.066,0.138,0.390,1.0,0.390,0.138,0.066,0.038",
                      "nœuds de Chebyshev"),
}


# ============================================================
# MOTEUR ANALYSE NUMÉRIQUE
# ============================================================
class AnalyseNumeriqueEngine:
    """Moteur d'analyse numérique avancé : interpolation, résolution d'équations, dérivation, intégration."""

    def __init__(self, x_data: np.ndarray = None, y_data: np.ndarray = None):
        if x_data is not None and y_data is not None:
            self._valider(x_data, y_data)
            self.x = np.array(x_data, dtype=float)
            self.y = np.array(y_data, dtype=float)
            self.n = len(x_data)
        else:
            self.x = None
            self.y = None
            self.n = 0

    def _valider(self, x, y):
        if len(x) != len(y):
            raise ValueError("x et y doivent avoir la même longueur")
        if len(x) < 2:
            raise ValueError("Au moins 2 points requis")
        if len(np.unique(x)) != len(x):
            raise ValueError("Les valeurs de x doivent être distinctes")

    # --- INTERPOLATION ---
    def interpoler(self, x_fin: np.ndarray, methode: str,
                   poly_order: int = 3, rbf_kernel: str = "gaussian") -> np.ndarray:
        try:
            x_sorted = self.x
            y_sorted = self.y
            idx = np.argsort(x_sorted)
            x_s = x_sorted[idx]
            y_s = y_sorted[idx]

            if methode == "Linéaire":
                f = interp1d(x_s, y_s, kind='linear', fill_value='extrapolate')
                return f(x_fin)

            elif methode == "Cubique (Spline)":
                cs = CubicSpline(x_s, y_s)
                return cs(x_fin)

            elif methode == "Lagrange":
                bi = BarycentricInterpolator(x_s, y_s)
                return bi(x_fin)

            elif methode == "Nearest":
                f = interp1d(x_s, y_s, kind='nearest', fill_value='extrapolate')
                return f(x_fin)

            elif methode == "Polynôme ordre N":
                p = Polynomial.fit(x_s, y_s, deg=poly_order)
                return p(x_fin)

            elif methode == "Chebyshev":
                c = chebyshev.chebfit(x_s, y_s, deg=min(poly_order, self.n-1))
                return chebyshev.chebval(x_fin, c)

            elif methode == "RBF (Gaussien)":
                rbf = RBFInterpolator(x_s.reshape(-1,1), y_s,
                                      kernel=rbf_kernel, epsilon=1.0)
                return rbf(x_fin.reshape(-1,1))

            elif methode == "B-Spline":
                k = min(poly_order, self.n - 1)
                bsp = make_interp_spline(x_s, y_s, k=k)
                return bsp(x_fin)

            else:
                return np.zeros_like(x_fin)

        except Exception as e:
            st.error(f"Erreur interpolation ({methode}): {e}")
            return np.zeros_like(x_fin)

    def metriques(self, x_fin: np.ndarray, y_fin: np.ndarray,
                  methode: str) -> dict:
        """Calcule les métriques d'erreur sur les points de données."""
        y_pred = np.interp(self.x, x_fin, y_fin)
        residus = self.y - y_pred
        ss_res = np.sum(residus**2)
        ss_tot = np.sum((self.y - self.y.mean())**2)
        rmse = np.sqrt(np.mean(residus**2))
        mae = np.mean(np.abs(residus))
        r2 = 1 - ss_res / (ss_tot + 1e-12)
        max_err = np.max(np.abs(residus))
        return {
            "R²": r2, "RMSE": rmse, "MAE": mae,
            "Erreur max": max_err,
            "Erreur moy.": np.mean(np.abs(residus)),
            "Biais": np.mean(residus),
        }

    def nœuds_chebyshev(self, n: int, a: float, b: float) -> np.ndarray:
        """Génère n nœuds de Chebyshev sur [a, b]."""
        k = np.arange(n)
        x_cheb = np.cos((2*k + 1) * np.pi / (2*n))
        return 0.5 * (a + b) + 0.5 * (b - a) * x_cheb

    def regression_polynomiale(self, degre: int) -> dict:
        """Régression polynomiale avec intervalles de confiance."""
        try:
            p, cov = np.polyfit(self.x, self.y, degre, cov=True)
            poly = np.poly1d(p)
            y_pred = poly(self.x)
            residus = self.y - y_pred
            ss_res = np.sum(residus**2)
            ss_tot = np.sum((self.y - self.y.mean())**2)
            r2 = 1 - ss_res / (ss_tot + 1e-12)
            n_dof = self.n - degre - 1
            sigma2 = ss_res / max(n_dof, 1)
            return {
                "coefficients": p,
                "r2": r2,
                "rmse": np.sqrt(sigma2),
                "poly": poly,
                "cov": cov
            }
        except:
            return {}

    def benchmark_methodes(self, x_fin: np.ndarray,
                           methodes: list) -> pd.DataFrame:
        """Compare toutes les méthodes sur les mêmes données."""
        resultats = []
        for m in methodes:
            try:
                y_fin = self.interpoler(x_fin, m)
                met = self.metriques(x_fin, y_fin, m)
                resultats.append({
                    "Méthode": m,
                    "R²": f"{met['R²']:.6f}",
                    "RMSE": f"{met['RMSE']:.2e}",
                    "MAE": f"{met['MAE']:.2e}",
                    "Erreur max": f"{met['Erreur max']:.2e}",
                })
            except:
                resultats.append({"Méthode": m, "R²": "❌", "RMSE": "❌",
                                   "MAE": "❌", "Erreur max": "❌"})
        return pd.DataFrame(resultats)

    def detecter_anomalies(self) -> list:
        """Détecte les problèmes potentiels dans les données."""
        issues = []
        if self.n < 3:
            issues.append("⚠️ Peu de points — interpolation peu fiable")
        if np.any(np.diff(self.x) <= 0):
            issues.append("⚠️ Points x non triés ou dupliqués")
        return issues

    # --- RÉSOLUTION D'ÉQUATIONS ---
    def resoudre_equation(self, f, a: float, b: float, methode: str = "brentq") -> float:
        """Résout f(x) = 0 sur [a, b] en utilisant la méthode spécifiée."""
        try:
            if methode == "brentq":
                return brentq(f, a, b)
            elif methode == "fsolve":
                return fsolve(f, (a + b)/2)[0]
            else:
                return minimize_scalar(lambda x: abs(f(x)), bounds=(a, b), method='bounded').x
        except Exception as e:
            st.error(f"Erreur résolution ({methode}): {e}")
            return np.nan

    def methode_newton(self, f, df, x0: float, tol: float = 1e-6, max_iter: int = 100) -> dict:
        """Méthode de Newton pour résoudre f(x) = 0."""
        x = x0
        iterations = []
        for i in range(max_iter):
            fx = f(x)
            dfx = df(x)
            if abs(dfx) < 1e-12:
                break
            x_new = x - fx / dfx
            iterations.append({"iteration": i, "x": x, "f(x)": fx})
            if abs(x_new - x) < tol:
                return {"solution": x_new, "iterations": iterations, "converge": True}
            x = x_new
        return {"solution": x, "iterations": iterations, "converge": False}

    # --- DÉRIVATION NUMÉRIQUE ---
    def derivee_numerique(self, f, x: float, h: float = 1e-5, ordre: int = 1) -> float:
        """Calcule la dérivée numérique d'ordre 1 ou 2."""
        if ordre == 1:
            return (f(x + h) - f(x - h)) / (2 * h)
        elif ordre == 2:
            return (f(x + h) - 2*f(x) + f(x - h)) / (h**2)
        else:
            return numerical_derivative(f, x, h, ordre)

    # --- INTÉGRATION NUMÉRIQUE ---
    def integrer_numerique(self, f, a: float, b: float, methode: str = "quad", n_points: int = 1000) -> dict:
        """Intègre f(x) de a à b en utilisant la méthode spécifiée."""
        try:
            if methode == "quad":
                result, error = quad(f, a, b)
                return {"valeur": result, "erreur": error}
            elif methode == "simpson":
                x = np.linspace(a, b, n_points)
                y = f(x)
                result = simpson(y, x=x)
                return {"valeur": result, "erreur": "estimation non disponible"}
            elif methode == "romb":
                x = np.linspace(a, b, n_points)
                y = f(x)
                result = romb(y, dx=(b-a)/(n_points-1))
                return {"valeur": result, "erreur": "estimation non disponible"}
            else:
                return {"valeur": 0, "erreur": "méthode inconnue"}
        except Exception as e:
            st.error(f"Erreur intégration ({methode}): {e}")
            return {"valeur": np.nan, "erreur": str(e)}

    # --- ÉQUATIONS DIFFÉRENTIELLES ---
    def methode_euler(self, f, y0: float, t_span: tuple, h: float = 0.01) -> dict:
        """Résout dy/dt = f(t, y) par la méthode d'Euler."""
        t0, tf = t_span
        t = np.arange(t0, tf, h)
        y = np.zeros_like(t)
        y[0] = y0
        for i in range(1, len(t)):
            y[i] = y[i-1] + h * f(t[i-1], y[i-1])
        return {"t": t, "y": y}

    def runge_kutta_4(self, f, y0: float, t_span: tuple, h: float = 0.01) -> dict:
        """Résout dy/dt = f(t, y) par Runge-Kutta d'ordre 4."""
        t0, tf = t_span
        t = np.arange(t0, tf, h)
        y = np.zeros_like(t)
        y[0] = y0
        for i in range(1, len(t)):
            k1 = h * f(t[i-1], y[i-1])
            k2 = h * f(t[i-1] + h/2, y[i-1] + k1/2)
            k3 = h * f(t[i-1] + h/2, y[i-1] + k2/2)
            k4 = h * f(t[i-1] + h, y[i-1] + k3)
            y[i] = y[i-1] + (k1 + 2*k2 + 2*k3 + k4) / 6
        return {"t": t, "y": y}


# ============================================================
# PAGE PRINCIPALE
# ============================================================
def analyse_numerique_page():
    st.markdown("## 🔢 Analyse Numérique Avancée")
    st.markdown("*Interpolation · Résolution d'équations · Dérivation · Intégration · Équations différentielles*")
    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Interpolation",
        "🔍 Résolution d'équations",
        "📐 Dérivation numérique",
        "∫ Intégration numérique",
        "dy/dx Équations différentielles"
    ])

    # --- TAB 1 : INTERPOLATION ---
    with tab1:
        st.markdown("### 📈 Interpolation de données")
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown("### 📊 Saisie des données")
            ex_sel = st.selectbox("Exemple prédéfini", ["— Manuel —"] + list(EXEMPLES_PREDIFINIS.keys()))
            if ex_sel != "— Manuel —":
                x_def, y_def, desc = EXEMPLES_PREDIFINIS[ex_sel]
                st.caption(f"*{desc}*")
            else:
                x_def, y_def = "0,1,2,3,4", "0,1,4,9,16"

            x_str = st.text_input("**x** (séparés par virgule)", x_def)
            y_str = st.text_input("**y** (séparés par virgule)", y_def)

            try:
                x_data = np.array([float(v.strip()) for v in x_str.split(',')])
                y_data = np.array([float(v.strip()) for v in y_str.split(',')])
                engine = InterpolationEngine(x_data, y_data)
                st.success(f"✅ {len(x_data)} points chargés")
            except Exception as e:
                st.error(f"❌ Erreur: {e}")
                st.stop()

            anomalies = engine.detecter_anomalies()
            for a in anomalies:
                if "✅" in a:
                    st.success(a)
                elif "⚠️" in a:
                    st.warning(a)
                else:
                    st.info(a)

            st.markdown("### ⚙️ Configuration")
            methode = st.selectbox("Méthode", [
                "Linéaire", "Cubique (Spline)", "Lagrange",
                "Nearest", "Polynôme ordre N",
                "Chebyshev", "RBF (Gaussien)", "B-Spline"
            ])

            n_points_fin = st.slider("Points interpolés", 50, 2000, 500)
            poly_order = 3
            rbf_kernel = "gaussian"
            if methode in ["Polynôme ordre N", "Chebyshev", "B-Spline"]:
                poly_order = st.slider("Ordre", 1, min(15, engine.n - 1), 3)
            if methode == "RBF (Gaussien)":
                rbf_kernel = st.selectbox("Noyau RBF",
                    ["gaussian", "linear", "thin_plate_spline",
                     "cubic", "quintic", "multiquadric"])

            extrapoler = st.checkbox("Extrapolation (±20%)", False)
            show_cheb = st.checkbox("Afficher nœuds de Chebyshev", False)

        with col2:
            x_min, x_max = x_data.min(), x_data.max()
            marge = 0.2 * (x_max - x_min) if extrapoler else 0.0
            x_fin = np.linspace(x_min - marge, x_max + marge, n_points_fin)

            y_fin = engine.interpoler(x_fin, methode, poly_order, rbf_kernel)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_fin, y=y_fin, mode='lines', name=methode,
                line=dict(color='#00ccff', width=3)
            ))
            fig.add_trace(go.Scatter(
                x=x_data, y=y_data, mode='markers',
                name='Points donnés',
                marker=dict(color='#ff00cc', size=12, symbol='circle',
                           line=dict(width=2, color='#ffffff'))
            ))

            if show_cheb:
                x_cheb = engine.nœuds_chebyshev(engine.n, x_min, x_max)
                y_cheb = np.interp(x_cheb, x_fin, y_fin)
                fig.add_trace(go.Scatter(
                    x=x_cheb, y=y_cheb, mode='markers', name='Nœuds de Chebyshev',
                    marker=dict(color='#00ff99', size=8, symbol='x')
                ))

            fig.update_layout(
                title=f"Interpolation par {methode}",
                xaxis_title="x", yaxis_title="y",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(5,0,20,0.8)',
                font=dict(color='#c0d0ff'),
                xaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                yaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                legend=dict(bgcolor='rgba(0,0,0,0.5)'), height=400)
            st.plotly_chart(fig, use_container_width=True)

            met = engine.metriques(x_fin, y_fin, methode)
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("R²", f"{met['R²']:.4f}")
                st.metric("RMSE", f"{met['RMSE']:.2e}")
            with col_b:
                st.metric("MAE", f"{met['MAE']:.2e}")
                st.metric("Erreur max", f"{met['Erreur max']:.2e}")
            with col_c:
                st.metric("Erreur moy.", f"{met['Erreur moy.']:.2e}")
                st.metric("Biais", f"{met['Biais']:.2e}")

    # --- TAB 2 : RÉSOLUTION D'ÉQUATIONS ---
    with tab2:
        st.markdown("### 🔍 Résolution d'équations non-linéaires")
        col1, col2 = st.columns([1, 2])

        with col1:
            eq_type = st.selectbox("Type d'équation", ["Polynomiale", "Transcendante", "Personnalisée"])
            if eq_type == "Polynomiale":
                coeffs = st.text_input("Coefficients (a3,a2,a1,a0 pour a3x³+a2x²+a1x+a0=0)", "1,-6,11,-6")
                try:
                    coeffs_list = [float(c.strip()) for c in coeffs.split(',')]
                    def f(x): return np.polyval(coeffs_list, x)
                    def df(x): return np.polyval(np.polyder(coeffs_list), x)
                except:
                    st.error("Coefficients invalides")
                    return
            elif eq_type == "Transcendante":
                func_str = st.selectbox("Fonction", ["sin(x)", "cos(x)", "exp(x)", "log(x)"])
                if func_str == "sin(x)":
                    def f(x): return np.sin(x)
                    def df(x): return np.cos(x)
                elif func_str == "cos(x)":
                    def f(x): return np.cos(x)
                    def df(x): return -np.sin(x)
                elif func_str == "exp(x)":
                    def f(x): return np.exp(x) - 2
                    def df(x): return np.exp(x)
                else:
                    def f(x): return np.log(x) - 1
                    def df(x): return 1/x
            else:
                st.info("Pour équations personnalisées, utiliser le code Python")

            a = st.slider("Borne inférieure a", -10.0, 10.0, -2.0)
            b = st.slider("Borne supérieure b", -10.0, 10.0, 2.0)
            methode_res = st.selectbox("Méthode", ["brentq", "fsolve", "bounded"])

            if st.button("Résoudre"):
                try:
                    sol = AnalyseNumeriqueEngine().resoudre_equation(f, a, b, methode_res)
                    st.success(f"Solution trouvée : x = {sol:.6f}")
                    st.metric("f(solution)", f"{f(sol):.2e}")
                except Exception as e:
                    st.error(f"Erreur : {e}")

        with col2:
            x_plot = np.linspace(a, b, 200)
            y_plot = f(x_plot)
            fig_eq = go.Figure()
            fig_eq.add_trace(go.Scatter(x=x_plot, y=y_plot, mode='lines',
                name='f(x)', line=dict(color='#00ccff', width=2)))
            fig_eq.add_hline(y=0, line_color='#ff00cc', line_dash='dash')
            fig_eq.update_layout(
                title="Graphe de f(x)",
                xaxis_title="x", yaxis_title="f(x)",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(5,0,20,0.8)',
                font=dict(color='#c0d0ff'),
                xaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                yaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                legend=dict(bgcolor='rgba(0,0,0,0.5)'), height=400)
            st.plotly_chart(fig_eq, use_container_width=True)

    # --- TAB 3 : DÉRIVATION NUMÉRIQUE ---
    with tab3:
        st.markdown("### 📐 Dérivation numérique")
        col1, col2 = st.columns([1, 2])

        with col1:
            func_deriv = st.selectbox("Fonction à dériver", ["sin(x)", "cos(x)", "exp(x)", "x²", "x³"])
            if func_deriv == "sin(x)":
                def f_deriv(x): return np.sin(x)
                def f_prime_exact(x): return np.cos(x)
            elif func_deriv == "cos(x)":
                def f_deriv(x): return np.cos(x)
                def f_prime_exact(x): return -np.sin(x)
            elif func_deriv == "exp(x)":
                def f_deriv(x): return np.exp(x)
                def f_prime_exact(x): return np.exp(x)
            elif func_deriv == "x²":
                def f_deriv(x): return x**2
                def f_prime_exact(x): return 2*x
            else:
                def f_deriv(x): return x**3
                def f_prime_exact(x): return 3*x**2

            x_deriv = st.slider("Point x", -5.0, 5.0, 1.0)
            h_deriv = st.slider("Pas h", 1e-8, 1e-1, 1e-5, format="%.1e")
            ordre_deriv = st.slider("Ordre de dérivation", 1, 4, 1)

            engine_deriv = AnalyseNumeriqueEngine()
            deriv_num = engine_deriv.derivee_numerique(f_deriv, x_deriv, h_deriv, ordre_deriv)
            deriv_exact = numerical_derivative(f_prime_exact if ordre_deriv == 1 else lambda x: numerical_derivative(f_prime_exact, x, h_deriv, ordre_deriv-1), x_deriv, h_deriv/10)
            erreur = abs(deriv_num - deriv_exact)

            st.metric("Dérivée numérique", f"{deriv_num:.6f}")
            st.metric("Dérivée exacte", f"{deriv_exact:.6f}")
            st.metric("Erreur", f"{erreur:.2e}")

        with col2:
            x_plot_deriv = np.linspace(-5, 5, 200)
            y_plot_deriv = f_deriv(x_plot_deriv)
            fig_deriv = go.Figure()
            fig_deriv.add_trace(go.Scatter(x=x_plot_deriv, y=y_plot_deriv, mode='lines',
                name='f(x)', line=dict(color='#00ccff', width=2)))
            fig_deriv.add_trace(go.Scatter(x=[x_deriv], y=[f_deriv(x_deriv)], mode='markers',
                name='Point', marker=dict(color='#ff00cc', size=10)))
            fig_deriv.update_layout(
                title=f"Dérivation de {func_deriv}",
                xaxis_title="x", yaxis_title="f(x)",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(5,0,20,0.8)',
                font=dict(color='#c0d0ff'),
                xaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                yaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                legend=dict(bgcolor='rgba(0,0,0,0.5)'), height=400)
            st.plotly_chart(fig_deriv, use_container_width=True)

    # --- TAB 4 : INTÉGRATION NUMÉRIQUE ---
    with tab4:
        st.markdown("### ∫ Intégration numérique")
        col1, col2 = st.columns([1, 2])

        with col1:
            func_int = st.selectbox("Fonction à intégrer", ["sin(x)", "cos(x)", "exp(x)", "x²", "1/(1+x²)"])
            if func_int == "sin(x)":
                def f_int(x): return np.sin(x)
                def f_int_exact(a, b): return -np.cos(b) + np.cos(a)
            elif func_int == "cos(x)":
                def f_int(x): return np.cos(x)
                def f_int_exact(a, b): return np.sin(b) - np.sin(a)
            elif func_int == "exp(x)":
                def f_int(x): return np.exp(x)
                def f_int_exact(a, b): return np.exp(b) - np.exp(a)
            elif func_int == "x²":
                def f_int(x): return x**2
                def f_int_exact(a, b): return (b**3 - a**3)/3
            else:
                def f_int(x): return 1/(1+x**2)
                def f_int_exact(a, b): return np.arctan(b) - np.arctan(a)

            a_int = st.slider("Borne inférieure a", -5.0, 5.0, 0.0)
            b_int = st.slider("Borne supérieure b", -5.0, 5.0, np.pi)
            methode_int = st.selectbox("Méthode", ["quad", "simpson", "romb"])
            n_points_int = st.slider("Nombre de points (Simpson/Romb)", 10, 1000, 100)

            solver_int = IntegrationSolver()
            if methode_int == "quad":
                valeur_int, erreur_estimee = solver_int.scipy_quad(f_int, a_int, b_int)
            elif methode_int == "simpson":
                valeur_int = solver_int.simpson_13(f_int, a_int, b_int, n_points_int)
                erreur_estimee = "N/A"
            else:
                valeur_int = solver_int.romberg_method(f_int, a_int, b_int, max_order=5)
                erreur_estimee = "N/A"

            exact_int = f_int_exact(a_int, b_int)
            erreur_int = abs(valeur_int - exact_int) if valeur_int is not None else np.nan

            st.metric("Intégrale numérique", f"{valeur_int:.6f}")
            st.metric("Intégrale exacte", f"{exact_int:.6f}")
            st.metric("Erreur", f"{erreur_int:.2e}")
            if erreur_estimee != "N/A":
                st.caption(f"Erreur estimée SciPy : {erreur_estimee:.2e}")

        with col2:
            x_plot_int = np.linspace(min(a_int, b_int)-1, max(a_int, b_int)+1, 200)
            y_plot_int = f_int(x_plot_int)
            fig_int = go.Figure()
            fig_int.add_trace(go.Scatter(x=x_plot_int, y=y_plot_int, mode='lines',
                name='f(x)', line=dict(color='#00ccff', width=2)))
            fig_int.add_vrect(x0=a_int, x1=b_int, fillcolor='rgba(255,0,204,0.1)', line_width=0)
            fig_int.update_layout(
                title=f"Intégration de {func_int} de {a_int:.2f} à {b_int:.2f}",
                xaxis_title="x", yaxis_title="f(x)",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(5,0,20,0.8)',
                font=dict(color='#c0d0ff'),
                xaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                yaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                legend=dict(bgcolor='rgba(0,0,0,0.5)'), height=400)
            st.plotly_chart(fig_int, use_container_width=True)

    # --- TAB 5 : ÉQUATIONS DIFFÉRENTIELLES ---
    with tab5:
        st.markdown("### dy/dx Équations différentielles")
        col1, col2 = st.columns([1, 2])

        with col1:
            ed_type = st.selectbox("Équation différentielle", ["dy/dx = -y", "dy/dx = y", "dy/dx = sin(x)", "dy/dx = x*y"])
            if ed_type == "dy/dx = -y":
                def f_ed(t, y): return -y
                sol_exact = lambda t, y0: y0 * np.exp(-t)
            elif ed_type == "dy/dx = y":
                def f_ed(t, y): return y
                sol_exact = lambda t, y0: y0 * np.exp(t)
            elif ed_type == "dy/dx = sin(x)":
                def f_ed(t, y): return np.sin(t)
                sol_exact = lambda t, y0: y0 - np.cos(t) + 1
            else:
                def f_ed(t, y): return t * y
                sol_exact = lambda t, y0: y0 * np.exp(t**2 / 2)

            y0_ed = st.slider("Condition initiale y(0)", -5.0, 5.0, 1.0)
            t_min = st.slider("t min", -5.0, 0.0, 0.0)
            t_max = st.slider("t max", 0.0, 10.0, 5.0)
            h_ed = st.slider("Pas h", 0.001, 0.1, 0.01)
            methode_ed = st.selectbox("Méthode", ["Euler", "Runge-Kutta 4"])

            solveur_ed = SolveurODE()
            t_ed = np.arange(t_min, t_max + h_ed, h_ed)
            if methode_ed == "Euler":
                y_sol = solveur_ed.euler_explicite(lambda t, y: np.array([f_ed(t, y[0])]), [y0_ed], t_ed)
            else:
                y_sol = solveur_ed.rk4(lambda t, y: np.array([f_ed(t, y[0])]), [y0_ed], t_ed)

            sol_num = {"t": t_ed, "y": y_sol[:, 0]}
            t_exact = np.linspace(t_min, t_max, 200)
            y_exact = sol_exact(t_exact, y0_ed)

            erreur_max = np.max(np.abs(np.interp(t_exact, sol_num["t"], sol_num["y"]) - y_exact))
            st.metric("Erreur max", f"{erreur_max:.2e}")

        with col2:
            fig_ed = go.Figure()
            fig_ed.add_trace(go.Scatter(x=sol_num["t"], y=sol_num["y"], mode='lines',
                name=f'Solution {methode_ed}', line=dict(color='#00ccff', width=2)))
            fig_ed.add_trace(go.Scatter(x=t_exact, y=y_exact, mode='lines',
                name='Solution exacte', line=dict(color='#ff00cc', width=2, dash='dash')))
            fig_ed.update_layout(
                title=f"Résolution de {ed_type}",
                xaxis_title="t", yaxis_title="y",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(5,0,20,0.8)',
                font=dict(color='#c0d0ff'),
                xaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                yaxis=dict(color='#c0d0ff', gridcolor='rgba(100,0,255,0.2)'),
                legend=dict(bgcolor='rgba(0,0,0,0.5)'), height=400)
            st.plotly_chart(fig_ed, use_container_width=True)

    # --- FORMULES ---
    st.markdown("---")
    st.markdown("### 📖 Formules d'analyse numérique")
    for nom, formule in FORMULES.items():
        st.markdown(f"**{nom}**")
        st.latex(formule)