import streamlit as st
import snowflake.connector
from signup import signup_form
from professor_module import professor_interface
from student_module import student_interface
from connect import create_snowflake_connection


# Fonction pour vérifier les identifiants de connexion
def verify_login(email, password, role):
    conn = create_snowflake_connection()
    try:
        cur = conn.cursor()
        # Vérifier la table Connexion pour l'utilisateur
        query = f"""
        SELECT email, mot_de_passe, connexion_id FROM Connexion
        WHERE email = %s AND mot_de_passe = %s AND role = %s
        """
        cur.execute(query, (email, password, role))  # Utiliser une requête paramétrée
        return cur.fetchone()  # Retourner les identifiants de connexion avec ID
    finally:
        conn.close()


# Fonction pour obtenir le nom d'utilisateur basé sur le rôle
def get_user_name(email, role):
    conn = create_snowflake_connection()
    try:
        cur = conn.cursor()
        if role == "Professeur":
            query = "SELECT nom, prenom FROM Professeur WHERE courriel = %s"
        elif role == "Étudiant":
            query = "SELECT nom, prenom FROM Etudiant WHERE courriel = %s"
        
        cur.execute(query, (email,))
        return cur.fetchone()  # Retourner le nom (nom, prenom)
    finally:
        conn.close()


# Titre de la page
st.title("Étudier à L'INTELEV")

# Initialiser les états de session pour la connexion
if "is_professor_logged_in" not in st.session_state:
    st.session_state.is_professor_logged_in = False

if "is_student_logged_in" not in st.session_state:
    st.session_state.is_student_logged_in = False

# Définir une fonction de déconnexion
def logout():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
        
    st.session_state.is_professor_logged_in = False
    st.session_state.is_student_logged_in = False
    st.session_state.professor_name = None
    st.session_state.student_name = None
    st.experimental_rerun()

# Vérifier si un professeur ou un étudiant est connecté
if st.session_state.is_professor_logged_in:
    st.success(f"Bienvenue Professeur à l'INTELEV, {st.session_state.professor_name}.")
    professor_id = st.session_state.professor_id  # Récupérer l'ID du professeur
    professor_interface(professor_id)  # Passer l'ID du professeur à l'interface
    if st.button("Déconnexion"):
        logout()

elif st.session_state.is_student_logged_in:
    student_name = st.session_state.student_name  # Stocker le nom de l'étudiant dans l'état de session
    student_id = st.session_state.student_id  # Récupérer l'ID de l'étudiant
    st.success(f"Bienvenue Étudiant à l'INTELEV, {student_name}!")  # Message de bienvenue personnalisé
    student_interface(student_id)  # Passer l'ID de l'étudiant à l'interface
    if st.button("Déconnexion"):
        logout()

else:
    # Afficher l'interface de connexion/inscription si personne n'est connecté
    option = st.radio("Choisissez une option", ("Se connecter", "S'inscrire"), index=0)

    if option == "Se connecter":
        col1, col2 = st.columns(2)

        with col1:
            st.header("Professeur à l'INTELEV.")
            email = st.text_input("Courriel Personnel *", key="prof_email")
            password = st.text_input("Mot de passe *", type='password', key="prof_password")
            
            if st.button("Se connecter", key="login_prof"):
                # Vérifier les identifiants de connexion avec la base de données
                result = verify_login(email, password, "Professeur")
                if result:
                    st.session_state.is_professor_logged_in = True
                    professor_name = get_user_name(email, "Professeur")
                    st.session_state.professor_name = f"{professor_name[0]} {professor_name[1]}"
                    st.session_state.professor_id = result[2]  # Stocker l'ID du professeur
                    st.experimental_rerun()  # Rafraîchir pour afficher le tableau de bord du professeur
                else:
                    st.error("Courriel ou mot de passe invalide pour les professeurs.")

        with col2:
            st.header("Étudiant de l'INTELEV.")
            email_student = st.text_input("Courriel Personnel *", key="student_email")
            nip = st.text_input("NIP *", type='password', key="student_password")
            
            if st.button("Se connecter", key="login_student"):
                if email_student and nip:
                    # Vérifier les identifiants de connexion avec la base de données pour les étudiants
                    result = verify_login(email_student, nip, "Étudiant")
                    if result:
                        st.session_state.is_student_logged_in = True
                        student_name = get_user_name(email_student, "Étudiant")
                        st.session_state.student_name = f"{student_name[0]} {student_name[1]}"  # Nom complet
                        st.session_state.student_id = result[2]  # Stocker l'ID de l'étudiant
                        st.experimental_rerun()  # Rafraîchir pour afficher le tableau de bord de l'étudiant
                    else:
                        st.error("Courriel ou NIP invalide.")
                else:
                    st.error("Veuillez remplir tous les champs.")

    elif option == "S'inscrire":
        # Appeler le formulaire d'inscription d'un fichier séparé
        signup_form()
