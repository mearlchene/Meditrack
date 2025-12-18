from database import Database
import bcrypt


class Login:

    @staticmethod
    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    def log_login(self, userid):
        from model.admin import Admin
        admin = Admin()
        return admin.add_activity_log(userid, None, "login")

    def log_logout(self, userid):
        from model.admin import Admin
        admin = Admin()
        return admin.add_activity_log(userid, None, "logout")