import mysql.connector
from model.manager import Manager
from database import Database


class ManagerCon:
    def __init__(self):
        self.model = Manager()

    # INVENTORY LOADING
    def load_inventory(self):
        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("""
            SELECT  
                medicineID, 
                medicinename, 
                category, 
                expirydate, 
                quantity, 
                status,
                CASE 
                    WHEN status IN ('low_stock', 'out of stock') THEN 'Yes'
                ELSE 'No'
            END AS restocking_status
        FROM inventory
        WHERE status != 'expired'
    """)

        rows = cur.fetchall()
        conn.close()
        return rows

    def get_expired_items(self):
        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("""
            SELECT  
                medicineID, 
                medicinename, 
                category, 
                expirydate, 
                quantity, 
                status
            FROM inventory
            WHERE status = 'expired'
            ORDER BY expirydate DESC
        """)

        rows = cur.fetchall()
        conn.close()
        return rows

    # ADD / UPDATE OPERATIONS
    def get_current_quantity(self, med_id: str):
        print(f"\n🔍 GET_CURRENT_QUANTITY called for: {med_id}")
        try:
            from database import Database
            import mysql.connector

            conn = Database.connect()
            cursor = conn.cursor()

            query = "SELECT quantity FROM inventory WHERE medicineid = %s"
            print(f"🔍 Executing query: {query} with value: {med_id}")

            cursor.execute(query, (med_id,))
            result = cursor.fetchone()

            print(f"🔍 Query result: {result}")

            cursor.close()
            conn.close()

            if result:
                print(f"✅ Found quantity: {result[0]}")
                return result[0]

            print(f"❌ Medicine ID '{med_id}' not found in database")
            return None

        except mysql.connector.Error as e:
            print(f"❌ Database Error fetching quantity: {e}")
            print(f"   Error Code: {e.errno}")
            print(f"   Error Message: {e.msg}")
            return None
        except Exception as e:
            print(f"❌ General Error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_last_medicine_id(self):
        """Get the last Medicine ID from the inventory table"""
        conn = None
        cursor = None
        try:
            conn = Database.connect()
            cursor = conn.cursor()

            query = "SELECT medicineID FROM inventory ORDER BY medicineID DESC LIMIT 1"
            cursor.execute(query)
            result = cursor.fetchone()

            if result:
                print(f"📊 Last Medicine ID from database: {result[0]}")
                return result[0]
            else:
                print("📊 No records found in inventory table")
                return None

        except Exception as e:
            print(f"❌ Error getting last Medicine ID: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def generate_next_medicine_id(self):
        try:
            last_id = self.get_last_medicine_id()

            if last_id:
                numeric_part = last_id.replace("MED", "").strip()
                next_number = int(numeric_part) + 1
            else:
                next_number = 1

            next_med_id = f"MED{next_number:03d}"
            print(f"✅ Controller generated Medicine ID: {next_med_id} (from last ID: {last_id})")
            return next_med_id

        except Exception as e:
            print(f"❌ Error in controller generating Medicine ID: {e}")
            import traceback
            traceback.print_exc()
            return "MED001"

    def add_item(self, med_id: str, name: str, category: str, expiry: str, qty: int) -> bool:
        return self.model.add_item(med_id, name, category, expiry, qty)

    def alter_item(
            self, med_id: str, name: str = None, category: str = None, expiry: str = None, qty: int = None
    ) -> bool:
        return self.model.update_item(med_id, name, category, expiry, qty)

    # EXPIRY MANAGEMENT
    def check_expiry(self) -> list:
        self.model.mark_expired()

        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("""
            SELECT medicineid, medicinename, category, expirydate,
                DATEDIFF(expirydate, CURDATE()) AS days_left
            FROM inventory
        """)

        rows = cur.fetchall()
        conn.close()
        return rows

    # ARCHIVE OPERATIONS
    def archive_item(self, med_id: str) -> None:
        self.model.archive_item(med_id)

    def auto_archive_expired(self):
        return self.model.auto_archive_expired()

    def log_action(self, userid, actiontype, medicineid=None):
        return self.model.log_activity(userid, actiontype, medicineid)

    def log_login(self, userid):
        print(f"\n📝 Logging LOGIN for userid: {userid}")
        return self.log_action(userid, 'login', None)

    def log_logout(self, userid):
        print(f"\n📝 Logging LOGOUT for userid: {userid}")
        return self.log_action(userid, 'logout', None)

    def log_add(self, userid, medicineid):
        print(f"\n📝 Logging ADD for userid: {userid}, medicineid: {medicineid}")
        return self.log_action(userid, 'add', medicineid)

    def log_alter(self, userid, medicineid):
        print(f"\n📝 Logging ALTER for userid: {userid}, medicineid: {medicineid}")
        return self.log_action(userid, 'alter', medicineid)