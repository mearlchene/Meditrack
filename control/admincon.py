import mysql.connector
import pandas as pd
from database import Database
from model.admin import Admin

class AdminCon:

    def __init__(self):
        self.model = Admin()

    def get_dashboard_stats(self):
        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM inventory")
        total_items = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM inventory WHERE quantity < 10")
        low_stock = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM inventory WHERE expirydate <= CURDATE()")
        expire = cur.fetchone()[0]

        conn.close()

        return {
            "total_items": total_items,
            "low_stock": low_stock,
            "expire": expire
        }

    def load_inventory(self):
        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("""
            SELECT medicineID, medicinename, category, expirydate, quantity, status
            FROM inventory
        """)
        rows = cur.fetchall()

        conn.close()
        return rows

    def log_login(self, userid):
        return self.model.add_activity_log(userid, None, "login")

    def log_logout(self, userid):
        return self.model.add_activity_log(userid, None, "logout")

    def log_add(self, userid, medicine_id):
        return self.model.add_activity_log(userid, medicine_id, "add")

    def log_alter(self, userid, medicine_id):
        return self.model.add_activity_log(userid, medicine_id, "alter")

    def get_inventory_dataframe(self):
        conn = Database.connect()
        cur = conn.cursor()

        try:
            cur.execute("""
                SELECT medicineID, medicinename, category, expirydate, quantity, status
                FROM inventory
                ORDER BY medicinename
            """)
            data = cur.fetchall()
        finally:
            conn.close()

        df = pd.DataFrame(data, columns=[
            'medicineID', 'medicinename', 'category',
            'expirydate', 'quantity', 'status'
        ])

        df['expirydate'] = pd.to_datetime(df['expirydate'])

        return df

    def get_activity_logs_dataframe(self, limit=15):
        conn = Database.connect()
        cur = conn.cursor()

        try:
            cur.execute("""
                SELECT 
                    l.logid,
                    l.userid,
                    u.username,
                    u.role,
                    l.medicineID,
                    COALESCE(i.medicinename, 'N/A') as medicine_name,
                    l.actiondate,
                    l.actiontype
                FROM logs l
                JOIN user u ON l.userid = u.userid
                LEFT JOIN inventory i ON l.medicineID = i.medicineID
                ORDER BY l.actiondate DESC
                LIMIT %s
            """, (limit,))

            logs = cur.fetchall()
        finally:
            conn.close()

        df = pd.DataFrame(logs, columns=[
            'logid', 'userid', 'username', 'role',
            'medicineID', 'medicine_name', 'actiondate', 'actiontype'
        ])

        df['actiondate'] = pd.to_datetime(df['actiondate'])

        return df

    def get_inventory_stats(self):
        conn = Database.connect()
        cur = conn.cursor()

        try:
            cur.execute("""
                SELECT 
                    COUNT(CASE WHEN status != 'expired' THEN 1 END) as total,
                    COUNT(CASE WHEN status = 'low_stock' THEN 1 END) as low_stock,
                    COUNT(CASE WHEN status = 'expired' THEN 1 END) as expired,
                    COUNT(CASE WHEN status = 'avail' OR status = 'average_stock' THEN 1 END) as available
                FROM inventory
            """)

            result = cur.fetchone()
            return {
                'total': result[0],
                'low_stock': result[1],
                'expired': result[2],
                'available': result[3]
            }
        finally:
            conn.close()

    def get_dashboard_data(self):
        stats = self.get_inventory_stats()
        db_logs = self.get_activity_logs_dataframe(limit=15)

        return {
            'stats': stats,
            'logs': db_logs
        }

    # ACTIVITY LOGGING

    def log_activity(self, userid, medicine_id, action_type):
        return self.model.add_activity_log(userid, medicine_id, action_type)

    def log_medicine_action(self, userid, medicine_id, action):
        return self.log_activity(userid, medicine_id, action)

    # ANALYSIS METHODS

    def get_action_summary(self):
        summ = self.get_activity_logs_dataframe(limit=100)

        return {
            'total_actions': len(summ),
            'actions_by_type': summ['actiontype'].value_counts().to_dict(),
            'actions_by_user': summ.groupby(['username', 'role'])['actiontype'].count().to_dict()
        }

    def get_inventory_by_category(self):
        cat = self.get_inventory_dataframe()

        return cat.groupby('category').agg({
            'medicineID': 'count',
            'quantity': 'sum'
        }).to_dict()

    def get_expiring_soon(self, days=30):
        soon = self.get_inventory_dataframe()

        today = pd.Timestamp.now()
        soon['days_until_expiry'] = (soon['expirydate'] - today).dt.days

        expiring = soon[
            (soon['days_until_expiry'] > 0) &
            (soon['days_until_expiry'] <= days) &
            (soon['status'] != 'expired')
            ].sort_values('days_until_expiry')

        return expiring[['medicineID', 'medicinename', 'expirydate', 'days_until_expiry']].to_dict('records')