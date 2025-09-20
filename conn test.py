import os
from dotenv import load_dotenv
load_dotenv()
import snowflake.connector
from student_module import save_exam_result
def test_connection():
    try:
        # Establish connection to the database
        conn = snowflake.connector.connect(user=os.getenv('SNOWFLAKE_USER'), password=os.getenv('SNOWFLAKE_PASSWORD'), account=os.getenv('SNOWFLAKE_ACCOUNT'),
            warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
            database=os.getenv('SNOWFLAKE_DATABASE'),
            schema=os.getenv('SNOWFLAKE_SCHEMA')
    )
        
        
        # Create a cursor object
        cursor = conn.cursor()
        
        # Test query to select from a simple table
        cursor.execute("SELECT COUNT(*) FROM RESULTAT")
        result = cursor.fetchone()
        
        # Close the cursor and connection
        cursor.close()
        conn.close()
    
    except Exception as e:


test_connection()
# Example test for save_exam_result

save_exam_result(2, 102, 100, "Good job!")
