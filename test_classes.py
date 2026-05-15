import numpy as np
from mecanique_quantique import FormalismeEngine, PostulatsEngine

print("Test des classes FormalismeEngine et PostulatsEngine")

try:
    eng_form = FormalismeEngine()
    print("✅ FormalismeEngine créé avec succès")

    # Test des méthodes utilisées dans tab_form
    n_max = 6
    omega = 1e13
    X_mat = eng_form.operateur_x_matriciel(n_max, omega)
    print(f"✅ operateur_x_matriciel: shape={X_mat.shape}")

    P_mat = eng_form.operateur_p_matriciel(n_max, omega)
    print(f"✅ operateur_p_matriciel: shape={P_mat.shape}")

    comm = eng_form.commutateur(X_mat, P_mat)
    print(f"✅ commutateur: shape={comm.shape}")

    diag_x = eng_form.verifier_hermitien(X_mat)
    print(f"✅ verifier_hermitien X: {diag_x}")

    rho = eng_form.operateur_densite_pur(np.array([1, 0, 0, 0, 0, 0], dtype=complex))
    print(f"✅ operateur_densite_pur: shape={rho.shape}")

    purete = eng_form.purete(rho)
    print(f"✅ purete: {purete}")

except Exception as e:
    print(f"❌ Erreur dans FormalismeEngine: {e}")

try:
    eng_post = PostulatsEngine()
    print("✅ PostulatsEngine créé avec succès")

    # Test des méthodes utilisées dans tab_post
    coeffs = [1.0, 0.5, 0.0]
    proba = eng_post.probabilites_etats(coeffs)
    print(f"✅ probabilites_etats: {proba}")

    x = np.linspace(0, 1e-9, 100)
    psi = eng_post.superposition_puits(coeffs, x, 1e-9)
    print(f"✅ superposition_puits: shape={psi.shape}")

    energies = np.array([1e-20, 4e-20, 9e-20])
    E_moy = eng_post.valeur_moyenne_energie(coeffs, energies)
    print(f"✅ valeur_moyenne_energie: {E_moy}")

except Exception as e:
    print(f"❌ Erreur dans PostulatsEngine: {e}")

print("Test terminé")