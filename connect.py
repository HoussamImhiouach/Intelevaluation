import os
from dotenv import load_dotenv
load_dotenv()
import snowflake.connector
from datetime import datetime
import pandas as pd
import streamlit as st
# Snowflake database connection
def create_snowflake_connection():
    conn = snowflake.connector.connect(user=os.getenv('SNOWFLAKE_USER'), password=os.getenv('SNOWFLAKE_PASSWORD'), account=os.getenv('SNOWFLAKE_ACCOUNT'),
        warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
        database=os.getenv('SNOWFLAKE_DATABASE'),
        schema=os.getenv('SNOWFLAKE_SCHEMA')
    )
    return conn

# Save an exam and associate it with a class
def save_exam(title, description, total_points, professor_id, class_id, start_datetime, end_datetime):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        # Insert the exam with all details
        cursor.execute("""
            INSERT INTO EXAMEN (TITRE, DESCRIPTION, TOTAL_POINTS, PROFESSEUR_ID, CLASSE_ID, DATE_DEBUT, DATE_FIN, DATE_CREATION)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (title, description, total_points, professor_id, class_id, start_datetime, end_datetime, datetime.now()))
        
        # Retrieve the last inserted exam ID based on the current timestamp, professor, and class ID
        cursor.execute("""
            SELECT EXAMEN_ID FROM EXAMEN 
            WHERE DATE_CREATION = %s
            AND TITRE = %s
            AND PROFESSEUR_ID = %s
            AND CLASSE_ID = %s
        """, (datetime.now(), title, professor_id, class_id))
        
        exam_id = cursor.fetchone()[0]  # Fetch the EXAMEN_ID
        conn.commit()
        return exam_id
    finally:
        cursor.close()
        conn.close()

# Save questions for an exam
def save_question(exam_id, question_text, question_type, correct_answer, choices, points):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO QUESTION (INTITULE, TYPE_QUESTION, REPONSE_CORRECTE, CHOIX, EXAMEN_ID, POINTS)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (question_text, question_type, correct_answer, ','.join(choices), exam_id, points))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# Get exams created by a professor
def get_professor_exams(professor_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT EXAMEN_ID, TITRE FROM EXAMEN WHERE PROFESSEUR_ID = %s", (professor_id,))
        exams = cursor.fetchall()
        return exams
    finally:
        cursor.close()
        conn.close()

# Assign an exam to a class with start and end times
def assign_exam_to_class(exam_id, class_id, start_datetime, end_datetime):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE EXAMEN SET CLASSE_ID = %s, DATE_DEBUT = %s, DATE_FIN = %s
            WHERE EXAMEN_ID = %s
        """, (class_id, start_datetime, end_datetime, exam_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# Create a class
def create_class(professor_id, class_name, description):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO CLASSE (NOM, DESCRIPTION, PROFESSEUR_ID)
            VALUES (%s, %s, %s)
        """, (class_name, description, professor_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# Get classes managed by a professor
def get_professor_classes(professor_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT CLASSE_ID, NOM FROM CLASSE WHERE PROFESSEUR_ID = %s", (professor_id,))
        classes = cursor.fetchall()
        return classes
    finally:
        cursor.close()
        conn.close()

# Get all students (for "Gérer les classes")
def get_all_students():
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT ETUDIANT_ID, NOM, PRENOM FROM ETUDIANT")
        students = cursor.fetchall()
        return students
    finally:
        cursor.close()
        conn.close()

# Get students in a specific class
def get_students_in_class(class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT E.ETUDIANT_ID, E.NOM, E.PRENOM
            FROM ETUDIANT E
            JOIN CLASSEETUDIANT CE ON E.ETUDIANT_ID = CE.ETUDIANT_ID
            WHERE CE.CLASSE_ID = %s
        """, (class_id,))
        students = cursor.fetchall()
        return students
    finally:
        cursor.close()
        conn.close()

# Add a student to a class
def add_student_to_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO CLASSEETUDIANT (ETUDIANT_ID, CLASSE_ID)
            VALUES (%s, %s)
        """, (student_id, class_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# Remove a student from a class
def remove_student_from_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            DELETE FROM CLASSEETUDIANT
            WHERE ETUDIANT_ID = %s AND CLASSE_ID = %s
        """, (student_id, class_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def save_exam(title, description, total_points, professor_id, class_id, start_datetime, end_datetime, exam_type):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        # Insert the exam with all details
        cursor.execute("""
            INSERT INTO EXAMEN (TITRE, DESCRIPTION, TOTAL_POINTS, PROFESSEUR_ID, CLASSE_ID, DATE_DEBUT, DATE_FIN, DATE_CREATION, EXAM_TYPE)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (title, description, total_points, professor_id, class_id, start_datetime, end_datetime, datetime.now(), exam_type))
        
        # Retrieve the last inserted exam ID
        cursor.execute("""
            SELECT EXAMEN_ID FROM EXAMEN 
            WHERE DATE_CREATION = %s
            AND TITRE = %s
            AND PROFESSEUR_ID = %s
            AND CLASSE_ID = %s
        """, (datetime.now(), title, professor_id, class_id))
        
        exam_id = cursor.fetchone()[0]  # Fetch the EXAMEN_ID
        conn.commit()
        return exam_id
    finally:
        cursor.close()
        conn.close()

# Save questions for a QCM exam
def save_exam(title, description, total_points, professor_id, class_id, start_datetime, end_datetime, exam_type):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    
    # Insert the exam with provided details
    cursor.execute("""
        INSERT INTO EXAMEN (TITRE, DESCRIPTION, TOTAL_POINTS, PROFESSEUR_ID, CLASSE_ID, DATE_DEBUT, DATE_FIN, EXAM_TYPE)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (title, description, total_points, professor_id, class_id, start_datetime, end_datetime, exam_type))
    
    # Fetch the last inserted EXAMEN_ID based on unique details
    cursor.execute("""
        SELECT EXAMEN_ID FROM EXAMEN 
        WHERE TITRE = %s AND PROFESSEUR_ID = %s AND CLASSE_ID = %s AND DATE_DEBUT = %s AND DATE_FIN = %s
    """, (title, professor_id, class_id, start_datetime, end_datetime))
    
    exam_id_result = cursor.fetchone()
    conn.commit()
    conn.close()

    # Check if exam_id_result is None and handle it
    if exam_id_result:
        return exam_id_result[0]
    else:
        raise ValueError("Failed to retrieve the newly created exam's ID.")
    
    
# Fetch available classes that the student is not enrolled in
def get_available_classes(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT CLASSE_ID, NOM, DESCRIPTION 
            FROM CLASSE 
            WHERE CLASSE_ID NOT IN (
                SELECT CLASSE_ID 
                FROM CLASSEETUDIANT 
                WHERE ETUDIANT_ID = %s
            )
        """, (student_id,))
        classes = cursor.fetchall()
        return pd.DataFrame(classes, columns=["Class ID", "Name", "Description"])
    finally:
        cursor.close()
        conn.close()

# Enroll a student in a class
def enroll_student_in_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO CLASSEETUDIANT (ETUDIANT_ID, CLASSE_ID) VALUES (%s, %s)',
            (student_id, class_id)
        )
        conn.commit()
        return True
    except Exception as e:
        # Detailed error output for debugging
        st.error(f"Erreur pendant l'inscription : {e}")
        return False
    finally:
        cursor.close()
        conn.close()
# Fetch exams for classes the student is enrolled in
def get_exams_for_student_classes(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT e.EXAMEN_ID, e.TITRE, e.DATE_DEBUT, e.DATE_FIN, c.NOM AS CLASS_NAME
            FROM EXAMEN e
            JOIN CLASSEETUDIANT ce ON e.CLASSE_ID = ce.CLASSE_ID
            JOIN CLASSE c ON e.CLASSE_ID = c.CLASSE_ID
            WHERE ce.ETUDIANT_ID = %s
            AND CURRENT_TIMESTAMP BETWEEN e.DATE_DEBUT AND e.DATE_FIN
        """, (student_id,))
        exams = cursor.fetchall()
        return pd.DataFrame(exams, columns=["Exam ID", "Title", "Start Date", "End Date", "Class Name"])
    finally:
        cursor.close()
        conn.close()

# Fetch questions for a specific exam
def get_questions_for_exam(exam_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT QUESTION_ID, INTITULE, CHOIX, REPONSE_CORRECTE
            FROM QUESTION
            WHERE EXAMEN_ID = %s
        """, (exam_id,))
        questions = cursor.fetchall()

        # Convert the questions to a structured dictionary format
        questions_data = []
        for question in questions:
            question_id, question_text, choices, correct_answer = question
            questions_data.append({
                "question_id": question_id,
                "question_text": question_text,
                "choices": choices.split(','),
                "correct_answer": correct_answer
            })
        return questions_data
    finally:
        cursor.close()
        conn.close()

# Store exam results for a student
def store_exam_results(student_id, exam_id, grade, student_answers):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        # Insert the grade and feedback (if needed) into a results table
        cursor.execute("""
            INSERT INTO RESULTAT (ETUDIANT_ID, EXAMEN_ID, NOTE_OBTENUE)
            VALUES (%s, %s, %s)
        """, (student_id, exam_id, grade))

        # Insert each answer into a separate table (if tracking each response)
        for question_id, answer in student_answers.items():
            cursor.execute("""
                INSERT INTO REPONSE (ETUDIANT_ID, QUESTION_ID, REPONSE_ETUDIANT)
                VALUES (%s, %s, %s)
            """, (student_id, question_id, answer))

        conn.commit()
    finally:
        cursor.close()
        conn.close()

def get_all_students():
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT ETUDIANT_ID, NOM, PRENOM FROM ETUDIANT")
        students = cursor.fetchall()
        return students
    finally:
        cursor.close()
        conn.close()
      
#new scratch  
def is_student_enrolled_in_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT 1
        FROM "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT"
        WHERE "ETUDIANT_ID" = %s AND "CLASSE_ID" = %s
    """
    cursor.execute(query, (student_id, class_id))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def enroll_student_in_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        INSERT INTO "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT" ("ETUDIANT_ID", "CLASSE_ID")
        VALUES (%s, %s)
    """
    cursor.execute(query, (student_id, class_id))
    conn.commit()
    conn.close()

def remove_student_from_class(student_id, class_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        DELETE FROM "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT"
        WHERE "ETUDIANT_ID" = %s AND "CLASSE_ID" = %s
    """
    cursor.execute(query, (student_id, class_id))
    conn.commit()
    conn.close()


def get_available_classes(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT C."CLASSE_ID", C."NOM", C."DESCRIPTION"
        FROM "ONLINE_EXAM_SCHEMA"."CLASSE" C
        LEFT JOIN "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT" CE ON C."CLASSE_ID" = CE."CLASSE_ID" AND CE."ETUDIANT_ID" = %s
        WHERE CE."ETUDIANT_ID" IS NULL
    """
    cursor.execute(query, (student_id,))
    available_classes = cursor.fetchall()
    conn.close()
    return available_classes

def get_enrolled_classes(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT C."CLASSE_ID", C."NOM", C."DESCRIPTION"
        FROM "ONLINE_EXAM_SCHEMA"."CLASSE" C
        INNER JOIN "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT" CE ON C."CLASSE_ID" = CE."CLASSE_ID"
        WHERE CE."ETUDIANT_ID" = %s
    """
    cursor.execute(query, (student_id,))
    enrolled_classes = cursor.fetchall()
    conn.close()
    return enrolled_classes

def get_all_exams():
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT "EXAMEN_ID", "TITRE"
        FROM "ONLINE_EXAM_SCHEMA"."EXAMEN"
    """
    cursor.execute(query)
    exams = cursor.fetchall()
    conn.close()
    return exams

def get_exams_with_teacher_and_class():
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT 
            e."EXAMEN_ID",
            e."TITRE",
            c."NOM" AS "Class_Name",
            p."NOM" AS "Teacher_Name"
        FROM "ONLINE_EXAM_SCHEMA"."EXAMEN" e
        JOIN "ONLINE_EXAM_SCHEMA"."CLASSE" c ON e."CLASSE_ID" = c."CLASSE_ID"
        JOIN "ONLINE_EXAM_SCHEMA"."PROFESSEUR" p ON e."PROFESSEUR_ID" = p."PROFESSEUR_ID"
    """
    cursor.execute(query)
    exams = cursor.fetchall()
    conn.close()
    
    # Debug: Print exams to check if data is being retrieved
    
    return exams

def get_exams_with_class():
    conn = create_snowflake_connection()
    cursor = conn.cursor()

    # Query to get exam title and class name, using "open" if the exam is not associated with any class
    query = """
    SELECT 
        e."TITRE" AS "Exam_Title",
        COALESCE(c."NOM", 'open') AS "Class_Name"
    FROM 
        "ONLINE_EXAM_SCHEMA"."EXAMEN" e
    LEFT JOIN 
        "ONLINE_EXAM_SCHEMA"."CLASSE" c ON e."CLASSE_ID" = c."CLASSE_ID";
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return results


def get_student_exams(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()

    # Query to get exams associated with classes that the student is enrolled in
    query = """
    SELECT 
        e."TITRE" AS "Exam_Title",
        COALESCE(c."NOM", 'open') AS "Class_Name"
    FROM 
        "ONLINE_EXAM_SCHEMA"."EXAMEN" e
    JOIN 
        "ONLINE_EXAM_SCHEMA"."CLASSE" c ON e."CLASSE_ID" = c."CLASSE_ID"
    JOIN 
        "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT" ce ON c."CLASSE_ID" = ce."CLASSE_ID"
    WHERE 
        ce."ETUDIANT_ID" = %s;
    """
    
    cursor.execute(query, (student_id,))
    results = cursor.fetchall()
    conn.close()
    return results


def get_exam_questions(exam_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT "QUESTION_ID", "INTITULE", "CHOIX", "REPONSE_CORRECTE", "POINTS"
        FROM "ONLINE_EXAM_SCHEMA"."QUESTION"
        WHERE "EXAMEN_ID" = %s
    """
    cursor.execute(query, (exam_id,))
    questions = cursor.fetchall()
    conn.close()
    
    return questions

def save_student_exam_result(student_id, exam_id, grade):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        INSERT INTO "ONLINE_EXAM_SCHEMA"."RESULTAT" ("ETUDIANT_ID", "EXAMEN_ID", "NOTE")
        VALUES (%s, %s, %s)
    """
    cursor.execute(query, (student_id, exam_id, grade))
    conn.commit()
    conn.close()

def get_exams_with_classes_for_student(student_id):
    conn = create_snowflake_connection()
    cursor = conn.cursor()
    query = """
        SELECT e."EXAMEN_ID", e."TITRE", c."NOM" AS "Class_Name"
        FROM "ONLINE_EXAM_SCHEMA"."EXAMEN" e
        LEFT JOIN "ONLINE_EXAM_SCHEMA"."CLASSE" c ON e."CLASSE_ID" = c."CLASSE_ID"
        WHERE c."CLASSE_ID" IN (
            SELECT "CLASSE_ID" FROM "ONLINE_EXAM_SCHEMA"."CLASSEETUDIANT" WHERE "ETUDIANT_ID" = %s
        ) OR e."CLASSE_ID" IS NULL
    """
    cursor.execute(query, (student_id,))
    exams = cursor.fetchall()
    conn.close()
    return exams


def save_exam_result(student_id, exam_id, score, feedback=""):
    conn = snowflake.connector.connect(user=os.getenv('SNOWFLAKE_USER'), password=os.getenv('SNOWFLAKE_PASSWORD'), account=os.getenv('SNOWFLAKE_ACCOUNT'),
        warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
        database=os.getenv('SNOWFLAKE_DATABASE'),
        schema=os.getenv('SNOWFLAKE_SCHEMA')
    )
    cursor = conn.cursor()
    
    # Insert the result into the RESULTAT table
    insert_query = """
    INSERT INTO "ONLINE_EXAM_SCHEMA"."RESULTAT" 
    ("ETUDIANT_ID", "EXAMEN_ID", "NOTE_OBTENUE", "FEEDBACK") 
    VALUES (%s, %s, %s, %s)
    """
    cursor.execute(insert_query, (student_id, exam_id, score, feedback))
    conn.commit()
    conn.close()


def fetch_exam_questions(exam_id):
    conn = snowflake.connector.connect(user=os.getenv('SNOWFLAKE_USER'), password=os.getenv('SNOWFLAKE_PASSWORD'), account=os.getenv('SNOWFLAKE_ACCOUNT'),
        warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
        database=os.getenv('SNOWFLAKE_DATABASE'),
        schema=os.getenv('SNOWFLAKE_SCHEMA')
    )
    cursor = conn.cursor()

    # Query to get the questions for the given exam ID
    query = """
    SELECT "QUESTION_ID", "INTITULE", "CHOIX", "REPONSE_CORRECTE", "POINTS"
    FROM "ONLINE_EXAM_SCHEMA"."QUESTION"
    WHERE "EXAMEN_ID" = %s
    """
    cursor.execute(query, (exam_id,))
    questions = cursor.fetchall()
    conn.close()

    return questions