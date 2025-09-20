import streamlit as st

import base64
from connect import create_snowflake_connection #changed env, worked
import io
import os
from PIL import Image
import librosa #worked
from pydub import AudioSegment #worked

#Function to check if the user or code permanent already exists
def user_exists(email, code_permanent=None):
    conn = create_snowflake_connection()
    try:
        cur = conn.cursor()
        
        # Check for existing email
        email_query = "SELECT COUNT(*) FROM Connexion WHERE email = %s"
        cur.execute(email_query, (email,))
        email_count = cur.fetchone()[0]
        
        # Check for existing code permanent if role is student
        code_permanent_count = 0
        if code_permanent:
            code_query = "SELECT COUNT(*) FROM Etudiant WHERE code_permanent = %s"
            cur.execute(code_query, (code_permanent,))
            code_permanent_count = cur.fetchone()[0]
        
        return email_count > 0 or (code_permanent_count > 0 if code_permanent else False)
    finally:
        conn.close()

# Function to insert user data into Snowflake
def insert_user_data(first_name, last_name, email, password, role, code_permanent=None, picture=None, voice=None):
    conn = create_snowflake_connection()
    try:
        cur = conn.cursor()

        # Prepare picture and voice data for insertion
        picture_data = base64.b64encode(picture.read()).decode('utf-8') if picture else None
        voice_data = base64.b64encode(voice.read()).decode('utf-8') if voice else None

        # Insert into the specific table (student or professor)
        if role == "Étudiant":
            table_name = "Etudiant"
            # Include code_permanent for students
            query = f"""
            INSERT INTO {table_name} (courriel, mot_de_passe, prenom, nom, code_permanent, photo_profil, note_vocale)
            VALUES ('{email}', '{password}', '{first_name}', '{last_name}', '{code_permanent}', 
            {f"'{picture_data}'" if picture_data else 'NULL'}, {f"'{voice_data}'" if voice_data else 'NULL'})
            """
        else:
            table_name = "Professeur"
            # Do not include code_permanent for professors
            query = f"""
            INSERT INTO {table_name} (courriel, mot_de_passe, prenom, nom, photo_profil, note_vocale)
            VALUES ('{email}', '{password}', '{first_name}', '{last_name}', 
            {f"'{picture_data}'" if picture_data else 'NULL'}, {f"'{voice_data}'" if voice_data else 'NULL'})
            """
        
        # Execute the insert query
        cur.execute(query)

        # Insert into the Connexion table
        cur.execute(
            "INSERT INTO Connexion (email, mot_de_passe, role) VALUES (%s, %s, %s)",
            (email, password, role)
        )

        conn.commit()
    finally:
        conn.close()

def signup_form():
    st.header("Créer un compte")

    # Input fields for sign up
    first_name = st.text_input("Prénom *")
    last_name = st.text_input("Nom de famille *")
    email = st.text_input("Courriel Personnel *@teccart.com*")
    
    password = st.text_input("Mot de passe *", type='password')
    password_confirm = st.text_input("Confirmez le mot de passe *", type='password')

    # Validate password match
    if password and password_confirm and password != password_confirm:
        st.error("Les mots de passe ne correspondent pas.")
    
    # Dropdown to select role (student or professor)
    role = st.selectbox("Rôle *", ["Étudiant", "Professeur"])
    
    # Show additional fields for student role
    code_permanent = None
    if role == "Étudiant":
        code_permanent = st.text_input("Code Permanent *")
    
    # Optional: File uploads for picture and voice
    st.markdown("### Options pour reconnaissance faciale et vocale (facultatif)")

    # Webcam photo input
    st.markdown("#### Prendre une photo avec votre webcam :")
    picture_webcam = st.camera_input("Cliquez ici pour prendre une photo (facultatif)")

    # File upload for photo
    st.markdown("#### Ou télécharger une photo :")
    picture_upload = st.file_uploader("Télécharger une photo (facultatif)", type=['png', 'jpg', 'jpeg'])
    
    # Voice recording section
    st.markdown("#### Télécharger un enregistrement vocal (facultatif)")
    st.write("Vous pouvez utiliser une application tierce pour enregistrer votre voix et ensuite télécharger le fichier ici.")
    voice = st.file_uploader("Télécharger un enregistrement vocal (facultatif)", type=['wav', 'mp3', 'm4a'])

    # Sign up button with email validation for @teccart.com domain
    if st.button("S'inscrire"):
        if not email.endswith("@teccart.com"):
            st.error("Seules les adresses courriel se terminant par @teccart.com sont autorisées.")
        elif role == "Étudiant" and not code_permanent:
            st.error("Le Code Permanent est obligatoire pour les étudiants.")
        elif user_exists(email, code_permanent):
            st.error("Un compte avec cet email ou ce Code Permanent existe déjà.")
        elif password == password_confirm:
            st.success(f"Compte créé avec succès pour {first_name} {last_name} ({role}).")
            
            # Insert the user's data into Snowflake
            insert_user_data(
                first_name, last_name, email, password, role, 
                code_permanent=code_permanent if role == "Étudiant" else None,
                picture=picture_upload or picture_webcam,
                voice=voice
            )

            # Display the uploaded or captured image
            if picture_webcam:
                st.image(picture_webcam, caption="Photo capturée via webcam", use_column_width=True)
            elif picture_upload:
                st.image(picture_upload, caption="Photo téléchargée", use_column_width=True)
            else:
                st.warning("Aucune photo téléchargée ou capturée.")

            # Check if voice is uploaded
            if voice:
                st.audio(voice, format='audio/mp3')
            else:
                st.warning("Aucun enregistrement vocal téléchargé.")



