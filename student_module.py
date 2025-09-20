import os
from dotenv import load_dotenv
load_dotenv()
import streamlit as st
import snowflake.connector
from connect import (
    get_available_classes,
    enroll_student_in_class,
    remove_student_from_class,
    get_enrolled_classes,
    is_student_enrolled_in_class,
    get_all_exams,
    get_exams_with_teacher_and_class,
    get_exams_with_class,
    get_student_exams,
    get_exam_questions,
    get_exams_with_classes_for_student,
    save_student_exam_result,
)
from connect import fetch_exam_questions


from connect import create_snowflake_connection
import streamlit as st
from datetime import datetime, timedelta
import pandas as pd

def fetch_upcoming_exams(student_id):
    conn = create_snowflake_connection()
    try:
        cur = conn.cursor()
        query = """
        SELECT EXAMEN.TITRE, EXAMEN.DATE_DEBUT, CLASSE.NOM
        FROM EXAM_SYSTEM.ONLINE_EXAM_SCHEMA.EXAMEN AS EXAMEN
        JOIN EXAM_SYSTEM.ONLINE_EXAM_SCHEMA.CLASSEETUDIANT AS CE
        ON EXAMEN.CLASSE_ID = CE.CLASSE_ID
        JOIN EXAM_SYSTEM.ONLINE_EXAM_SCHEMA.CLASSE AS CLASSE
        ON EXAMEN.CLASSE_ID = CLASSE.CLASSE_ID
        WHERE CE.ETUDIANT_ID = %s AND EXAMEN.DATE_DEBUT > CURRENT_TIMESTAMP()
        ORDER BY EXAMEN.DATE_DEBUT
        """
        cur.execute(query, (student_id,))
        return cur.fetchall()
    finally:
        conn.close()


def display_student_calendar_view(student_id):
    st.header("Vue de calendrier des examens")

    # Fetch the upcoming exams for the student
    exams = fetch_upcoming_exams(student_id)

    if not exams:
        st.write("Aucun examen à venir.")
        return

    # Prepare data for the calendar display
    calendar_data = []
    for exam in exams:
        exam_title, exam_date, class_name = exam
        calendar_data.append({"Date": exam_date, "Exam": exam_title, "Class": class_name})

    # Convert to DataFrame for easier display and manipulation
    calendar_df = pd.DataFrame(calendar_data)
    st.dataframe(calendar_df)

    
    st.write("Exams are listed in the table above by date.")

def student_interface(student_id):
    
    # Display the welcome message
    student_name = st.session_state.get("student_name", "Étudiant")
    st.title(f"Module Étudiant - Bienvenue, {student_name}!")
    
    # Sidebar with options
    st.sidebar.title("Options")
    option = st.sidebar.radio(
        "Sélectionnez une option",
        ("Classes et cours", "Travaux et examens", "Vue de calendrier")
    )

    
    if option == "Classes et cours":
        st.header("Liste des Classes Disponibles")
        
        # Display classes available for enrollment
        available_classes = get_available_classes(student_id)
        if available_classes:  # Updated condition
            st.subheader("Classes disponibles pour l'inscription")
            for row in available_classes:
                class_id = row[0]  # Accessing by index if available_classes is a list of tuples
                class_name = row[1]
                class_description = row[2]

                st.write(f"**{class_name}** - {class_description}")
                if st.button(f"S'inscrire à {class_name}", key=f"enroll_{class_id}"):
                    enroll_student_in_class(student_id, class_id)
                    st.success(f"Inscription réussie à la classe '{class_name}'!")

        # Display enrolled classes with an option to unenroll
        enrolled_classes = get_enrolled_classes(student_id)
        if enrolled_classes:
            st.subheader("Vos Classes")
            for row in enrolled_classes:
                class_id = row[0]
                class_name = row[1]
                class_description = row[2]

                st.write(f"{class_name} - {class_description}")
                if st.button(f"Retirer {class_name}", key=f"unenroll_{student_id}_{class_id}"):
                    remove_student_from_class(student_id, class_id)
                    st.success(f"Vous avez été retiré de la classe '{class_name}'.")
    if option == "Travaux et examens": 
    # Check if an exam is currently being taken
        if "current_exam" in st.session_state and st.session_state["current_exam"]:
            # Only display the current exam interface
            display_exam_interface(student_id, st.session_state["current_exam"])
        else:
            st.header("Liste des Examens")

        # Fetch and display available exams
            exams = get_exams_with_classes_for_student(student_id)
            if exams:
                for exam in exams:
                    exam_id = exam[0]
                    exam_title = exam[1]
                    class_name = exam[2] if exam[2] else "Open"

                    st.subheader(f"{exam_title} - Classe : {class_name}")

                    # Button to start the exam
                    if st.button("Passer examen", key=f"take_exam_{exam_id}"):
                        # Store the selected exam ID in session state
                        st.session_state["current_exam"] = exam_id
            else:
                st.write("Aucun examen disponible.")




    if option == "Vue de calendrier":
        display_student_calendar_view(student_id)
        








import snowflake.connector

def save_exam_result(student_id, exam_id, score_percentage, feedback=""):
    try:

        
        conn = snowflake.connector.connect(user=os.getenv('SNOWFLAKE_USER'), password=os.getenv('SNOWFLAKE_PASSWORD'), account=os.getenv('SNOWFLAKE_ACCOUNT'),
            warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
            database=os.getenv('SNOWFLAKE_DATABASE'),
            schema=os.getenv('SNOWFLAKE_SCHEMA')
        )
        

        # Create a cursor object
        cursor = conn.cursor()

        # Insert the result into the RESULTAT table
        insert_query = """
        INSERT INTO RESULTAT (ETUDIANT_ID, EXAMEN_ID, NOTE_OBTENUE, FEEDBACK)
        VALUES (%s, %s, %s, %s)
        """
        
        # Execute the insert query with the provided data
        cursor.execute(insert_query, (student_id, exam_id, score_percentage, feedback))

        # Commit the transaction
        conn.commit()

        # Close the cursor and connection
        cursor.close()
        conn.close()


    except Exception as e:





import streamlit as st
from connect import fetch_exam_questions




def display_exam_interface(student_id, exam_id):
    st.subheader("Passage d'examen")
    st.write(f"Examen ID: {exam_id}")

    # Fetch questions for the exam
    questions = fetch_exam_questions(exam_id)
    if not questions:
        st.write("Aucune question disponible pour cet examen.")
        return

    # Initialize session state for tracking answers and results
    if f"exam_submitted_{exam_id}" not in st.session_state:
        st.session_state[f"exam_submitted_{exam_id}"] = False
    if f"exam_results_{exam_id}" not in st.session_state:
        st.session_state[f"exam_results_{exam_id}"] = None

    # If exam already submitted, display the results directly
    if st.session_state[f"exam_submitted_{exam_id}"]:
        results = st.session_state[f"exam_results_{exam_id}"]
        if results:
            st.write(f"### Résultat de l'examen")
            st.write(f"**Score : {results['score_percentage']:.2f}%**")
            st.write(f"Vous avez répondu correctement à **{results['correct_count']} points sur {results['total_points']}**.")
            if results["score_percentage"] >= 50:
                st.success("Félicitations, vous avez réussi l'examen!")
            else:
                st.error("Malheureusement, vous n'avez pas réussi cet examen.")
        return

    # Form for questions
    with st.form(key="exam_form"):
        correct_count = 0
        total_points = 0

        for question in questions:
            question_id = question[0]
            question_text = question[1]
            options = question[2].split(",")  # Split options by comma
            correct_answer = question[3]
            points = question[4]

            st.write(question_text)

            # Store each question's answer in session state
            answer_key = f"selected_answer_{exam_id}_{question_id}"
            if answer_key not in st.session_state:
                st.session_state[answer_key] = options[0]  # Default to first option

            # Radio buttons for answers
            st.radio("Choisissez une réponse:", options, key=answer_key)

        # Submit button
        submitted = st.form_submit_button("Soumettre")

        if submitted:
            # Calculate results
            correct_count = 0
            total_points = 0
            for question in questions:
                question_id = question[0]
                correct_answer = question[3]
                points = question[4]
                selected_answer = st.session_state.get(f"selected_answer_{exam_id}_{question_id}")

                if selected_answer == correct_answer:
                    correct_count += points
                total_points += points

            score_percentage = (correct_count / total_points) * 100 if total_points > 0 else 0

            # Store results in session state
            st.session_state[f"exam_submitted_{exam_id}"] = True
            st.session_state[f"exam_results_{exam_id}"] = {
                "score_percentage": score_percentage,
                "correct_count": correct_count,
                "total_points": total_points,
            }

            # Display results immediately
            st.experimental_rerun()  # Rerun the script to display results

    # Button to manually quit the exam
    if st.button("Quitter l'examen"):
        st.write("Exam ended.")
        st.session_state[f"exam_submitted_{exam_id}"] = False  # Reset submission state
        st.session_state[f"exam_results_{exam_id}"] = None  # Clear results


                #st.write("Result saved successfully.")
            #except Exception as e:
                #st.error(f"Failed to save result: {e}")
                #st.write(f"Error details: {e}")

            #sclear session state for the answers after submission
            #for question in questions:
                #del st.session_state[f"selected_answer_{question[0]}"]

            #st.write("Exam processing complete.")