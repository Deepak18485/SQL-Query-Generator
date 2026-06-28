from backend.database.connection import SessionLocal, Base, engine
from backend.models.history import QueryHistory
from datetime import datetime, timedelta
import random

def seed_database():
    # Make sure tables are created
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if we already have queries seeded
        count = db.query(QueryHistory).count()
        if count > 2:
            print(f"Database already has {count} history items. Skipping seeding.")
            return

        print("Seeding database with realistic query history...")
        
        prompts_and_sql = [
            ("get all student records", "SELECT * FROM student", "SELECT"),
            ("list teachers who teach math", "SELECT * FROM teacher WHERE subject = 'Math'", "SELECT"),
            ("count total employees", "SELECT COUNT(*) FROM employee", "SELECT"),
            ("find student with roll number 101", "SELECT * FROM student WHERE roll_no = 101", "SELECT"),
            ("insert new student Alex", "INSERT INTO student (name, roll_no, class) VALUES ('Alex', 120, '10th')", "INSERT"),
            ("update teacher room assignment", "UPDATE teacher SET room_no = 204 WHERE id = 5", "UPDATE"),
            ("delete expired sessions", "DELETE FROM session WHERE expires_at < NOW()", "DELETE"),
            ("get highest paid employee", "SELECT * FROM employee ORDER BY salary DESC LIMIT 1", "SELECT"),
            ("find all male students in class A", "SELECT * FROM student WHERE gender = 'M' AND class = 'A'", "SELECT"),
            ("average teacher salary", "SELECT AVG(salary) FROM teacher", "SELECT"),
            ("add new chemistry teacher", "INSERT INTO teacher (name, subject, room_no) VALUES ('Dr. Smith', 'Chemistry', 105)", "INSERT"),
            ("change employee department to IT", "UPDATE employee SET dept = 'IT' WHERE id = 12", "UPDATE"),
            ("delete resigned employee", "DELETE FROM employee WHERE status = 'resigned'", "DELETE"),
            ("students with mark greater than 90", "SELECT * FROM student s JOIN marks m ON s.id = m.student_id WHERE m.score > 90", "SELECT"),
            ("group employees by department", "SELECT dept, COUNT(*) FROM employee GROUP BY dept", "SELECT"),
            ("teachers hired this year", "SELECT * FROM teacher WHERE hire_date >= '2026-01-01'", "SELECT"),
            ("list departments with avg salary > 50000", "SELECT dept, AVG(salary) as avg_sal FROM employee GROUP BY dept HAVING avg_sal > 50000", "SELECT"),
            ("find duplicate student names", "SELECT name, COUNT(*) FROM student GROUP BY name HAVING COUNT(*) > 1", "SELECT")
        ]

        now = datetime.now()
        
        # Populate history spanning the last 7 days
        for i in range(35):
            days_ago = random.randint(0, 6)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            
            created_at = now - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
            
            prompt, sql, action = random.choice(prompts_and_sql)
            
            # Status: 65% executed, 25% generated, 10% failed
            status_rand = random.random()
            if status_rand < 0.65:
                status = "executed"
                exec_time = random.uniform(5.0, 450.0)
                error_message = None
            elif status_rand < 0.90:
                status = "generated"
                exec_time = None
                error_message = None
            else:
                status = "failed"
                exec_time = None
                error_message = "Table or column does not exist on target database connection."
                
            history_item = QueryHistory(
                prompt=prompt,
                generated_sql=sql,
                execution_time_ms=exec_time,
                status=status,
                error_message=error_message,
                created_at=created_at
            )
            db.add(history_item)
            
        db.commit()
        print("Successfully seeded query history!")
    except Exception as e:
        print(f"Error seeding database: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
