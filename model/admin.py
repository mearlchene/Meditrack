from database import Database
from datetime import datetime


class Admin:

    def add_activity_log(self, userid, medicine_id, action_type):
        conn = Database.connect()
        cur = conn.cursor()

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not medicine_id:
                medicine_id = None

            valid_actions = ['login', 'add', 'alter', 'logout']
            if action_type not in valid_actions:
                print(f"Invalid action type: {action_type}")
                return False

            cur.execute("""
                INSERT INTO logs (userid, medicineID, actiondate, actiontype)
                VALUES (%s, %s, %s, %s)
            """, (userid, medicine_id, timestamp, action_type))

            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding activity log: {e}")
            print(f"Values - userid: {userid}, medicine_id: {medicine_id}, action_type: {action_type}")
            conn.rollback()
            return False
        finally:
            conn.close()