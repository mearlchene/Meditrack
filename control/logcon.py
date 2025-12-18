from database import Database
from login import Login


class LogCon:
    def __init__(self):
        self.model = Login()

    def log(self, username: str, password: str) -> str | None:
        conn = Database.connect()
        if not conn:
            return None

        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT userid, role, password 
                FROM user 
                WHERE username = %s
            """, (username,))

            result = cur.fetchone()
            conn.close()

            if result:
                userid, role, hashed_password = result

                # Verify password using bcrypt
                if self.model.verify_password(password, hashed_password):
                    self.model.log_login(userid)
                    print(f"{role.capitalize()} Login Successful")
                    return role
                else:
                    print("Wrong username or password")
                    return None
            else:
                print("Wrong username or password")
                return None

        except Exception as e:
            print(f"Authentication error: {e}")
            conn.close()
            return None

    def authenticate(self, username: str, password: str) -> tuple | None:
        conn = Database.connect()
        if not conn:
            return None

        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT userid, role, password 
                FROM user 
                WHERE username = %s
            """, (username,))

            result = cur.fetchone()
            conn.close()

            if result:
                userid, role, hashed_password = result

                # Verify password using bcrypt
                if self.model.verify_password(password, hashed_password):
                    self.model.log_login(userid)
                    return userid, role
                else:
                    return None
            else:
                return None

        except Exception as e:
            print(f"Authentication error: {e}")
            conn.close()
            return None

    def logout(self, userid: int) -> bool:
        return self.model.log_logout(userid)