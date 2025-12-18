import mysql.connector
from datetime import datetime, date
from database import Database


class Manager:

    def add_item(self, med_id, name, category, expiry, quantity):
        print(f"\n🔵 Manager.add_item() called")
        print(f"   med_id: {med_id}")
        print(f"   name: {name}")
        print(f"   category: {category}")
        print(f"   expiry: {expiry}")
        print(f"   quantity: {quantity}")

        try:
            conn = Database.connect()
            cur = conn.cursor()

            print(f"🔍 Checking if medicine exists...")
            cur.execute("""
                SELECT quantity, expirydate 
                FROM inventory 
                WHERE medicineID = %s
            """, (med_id,))
            existing = cur.fetchone()

            if existing:
                print(f"✅ Medicine exists - RESTOCK MODE")

                # RESTOCK MODE
                old_qty, old_expiry = existing
                new_qty = old_qty + quantity

                print(f"   Old quantity: {old_qty}")
                print(f"   Adding: {quantity}")
                print(f"   New quantity: {new_qty}")

                expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()

                if isinstance(old_expiry, date):
                    old_expiry_date = old_expiry
                else:
                    old_expiry_date = datetime.strptime(str(old_expiry), "%Y-%m-%d").date()

                final_expiry = max(expiry_date, old_expiry_date)
                print(f"   Old expiry: {old_expiry_date}")
                print(f"   New expiry: {expiry_date}")
                print(f"   Using expiry: {final_expiry}")

                today = datetime.today().date()

                if final_expiry <= today:
                    status = "expired"
                elif new_qty == 0:
                    status = "out of stock"
                elif new_qty < 30:
                    status = "low_stock"
                elif 30 <= new_qty <= 60:
                    status = "average_stock"
                else:
                    status = "avail"

                print(f"   Status: {status}")

                print(f"Updating inventory...")
                cur.execute("""
                    UPDATE inventory
                    SET quantity = %s, expirydate = %s, status = %s
                    WHERE medicineID = %s
                """, (new_qty, final_expiry, status, med_id))

                print(f"✅ UPDATE query executed")

            else:
                print(f"✅ New medicine - INSERT MODE")

                expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
                today = datetime.today().date()

                if expiry_date <= today:
                    status = "expired"
                elif quantity == 0:
                    status = "out of stock"
                elif quantity < 30:
                    status = "low_stock"
                elif 30 <= quantity <= 60:
                    status = "average_stock"
                else:
                    status = "avail"

                print(f"   Status: {status}")

                print(f"Inserting new medicine...")
                cur.execute("""
                    INSERT INTO inventory 
                        (medicineID, medicinename, category, expirydate, quantity, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (med_id, name, category, expiry, quantity, status))

                print(f"✅ INSERT query executed")

            conn.commit()
            print(f"✅ Database commit successful!")

            conn.close()
            print(f"✅ Database operation successful!")

            return True

        except mysql.connector.Error as db_err:
            print(f"❌ DATABASE ERROR in Manager.add_item(): {db_err}")
            print(f"   Error Code: {db_err.errno}")
            print(f"   SQL State: {db_err.sqlstate}")
            print(f"   Message: {db_err.msg}")
            import traceback
            traceback.print_exc()
            return False

        except Exception as e:
            print(f"❌ GENERAL ERROR in Manager.add_item(): {e}")
            import traceback
            traceback.print_exc()
            return False

    # UPDATE ITEM
    def update_item(self, med_id, name=None, category=None, expiry=None, quantity=None):
        print(f"\n Manager.update_item() called")
        print(f"   med_id: {med_id}")
        print(f"   name: {name}")
        print(f"   category: {category}")
        print(f"   expiry: {expiry}")
        print(f"   quantity: {quantity}")

        conn = None
        cur = None

        try:
            conn = Database.connect()
            cur = conn.cursor()

            print(f"🔍 Fetching current medicine data...")
            cur.execute("""
                SELECT medicinename, category, expirydate, quantity
                FROM inventory
                WHERE medicineID = %s
            """, (med_id,))
            old = cur.fetchone()

            if not old:
                print(f"❌ Medicine not found: {med_id}")
                return {"success": False, "message": "Medicine not found"}

            old_name, old_category, old_expiry, old_qty = old
            print(f"   Current values: name={old_name}, cat={old_category}, qty={old_qty}")

            name = name if name else old_name
            category = category if category else old_category
            expiry = expiry if expiry else old_expiry

            if quantity is not None:
                print(f"   Setting quantity to: {quantity} (was {old_qty})")
            else:
                quantity = old_qty
                print(f"   Keeping old quantity: {quantity}")

            expiry_date = datetime.strptime(str(expiry), "%Y-%m-%d").date()
            today = datetime.today().date()

            if expiry_date <= today:
                status = "expired"
            elif quantity == 0:
                status = "out of stock"
            elif quantity < 30:
                status = "low_stock"
            elif 30 <= quantity <= 60:
                status = "average_stock"
            else:
                status = "avail"

            print(f"   New status: {status}")

            print(f"Updating medicine...")
            cur.execute("""
                UPDATE inventory
                SET medicinename=%s, category=%s, expirydate=%s, quantity=%s, status=%s
                WHERE medicineID=%s
            """, (name, category, expiry, quantity, status, med_id))
            print(f"✅ Update successful!")

            print(f"Committing transaction...")
            conn.commit()
            print(f"✅ Transaction committed!")

            return {"success": True, "archived": False, "message": "Item updated successfully"}

        except mysql.connector.Error as db_err:
            print(f"❌ DATABASE ERROR in Manager.update_item(): {db_err}")
            print(f"   Error Code: {db_err.errno}")
            print(f"   SQL State: {db_err.sqlstate}")
            print(f"   Message: {db_err.msg}")
            if conn:
                print(f"Rolling back transaction...")
                conn.rollback()
            import traceback
            traceback.print_exc()
            return {"success": False, "message": f"Database error: {str(db_err)}"}

        except Exception as e:
            print(f"❌ ERROR in Manager.update_item(): {e}")
            if conn:
                print(f"Rolling back transaction...")
                conn.rollback()
            import traceback
            traceback.print_exc()
            return {"success": False, "message": f"Error: {str(e)}"}

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()
                print(f"Database connection closed")

    # MARK EXPIRED
    def mark_expired(self):
        conn = Database.connect()
        cur = conn.cursor()

        cur.execute("""
            UPDATE inventory
            SET status='expired'
            WHERE expirydate <= CURDATE()
              AND status != 'expired'
        """)

        conn.commit()
        conn.close()

    def _archive_item_internal(self, cursor, med_id):
        try:
            cursor.execute("""
                SELECT medicineID, medicinename, category, expirydate, quantity, status
                FROM inventory
                WHERE medicineID = %s
            """, (med_id,))

            item = cursor.fetchone()

            if item:
                cursor.execute("""
                    INSERT INTO archived_inventory 
                        (medicineID, medicinename, category, expirydate, quantity, status, archived_date)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, item)

                cursor.execute("DELETE FROM inventory WHERE medicineID = %s", (med_id,))
                print(f"✅ Item {med_id} archived successfully!")
                return True
            else:
                print(f"❌ Item {med_id} not found for archiving")
                return False

        except Exception as e:
            print(f"❌ Error in _archive_item_internal: {e}")
            raise

    # ARCHIVE ITEM
    def archive_item(self, med_id):
        print(f"\nManager.archive_item() called for: {med_id}")

        conn = None
        cur = None

        try:
            conn = Database.connect()
            cur = conn.cursor()

            result = self._archive_item_internal(cur, med_id)

            if result:
                conn.commit()
                print(f"✅ Item {med_id} archived successfully!")
                return True
            else:
                print(f"❌ Failed to archive item {med_id}")
                return False

        except mysql.connector.Error as db_err:
            print(f"❌ DATABASE ERROR archiving item: {db_err}")
            if conn:
                conn.rollback()
            return False

        except Exception as e:
            print(f"❌ Error archiving item: {e}")
            if conn:
                conn.rollback()
            import traceback
            traceback.print_exc()
            return False

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    # AUTO ARCHIVE EXPIRED
    def auto_archive_expired(self):
        print(f"\n Manager.auto_archive_expired() called")

        conn = None
        cur = None

        try:
            conn = Database.connect()
            cur = conn.cursor()

            print(f" Fetching expired items...")
            cur.execute("""
                SELECT medicineID, medicinename, category, expirydate, quantity, status
                FROM inventory
                WHERE status = 'expired'
            """)

            expired_items = cur.fetchall()
            total_expired = len(expired_items)
            print(f"Found {total_expired} expired items")

            if total_expired == 0:
                print(f"✅ No expired items to archive")
                return 0

            archived_count = 0

            for item in expired_items:
                med_id = item[0]
                print(f"   Archiving: {med_id} - {item[1]}")

                # Insert into archive
                cur.execute("""
                    INSERT INTO archived_inventory 
                        (medicineID, medicinename, category, expirydate, quantity, status, archived_date)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, item)

                # Delete from main inventory
                cur.execute("DELETE FROM inventory WHERE medicineID = %s", (med_id,))
                archived_count += 1

            conn.commit()
            print(f"✅ Successfully archived {archived_count} expired items")
            return archived_count

        except mysql.connector.Error as db_err:
            print(f"❌ DATABASE ERROR auto-archiving: {db_err}")
            if conn:
                conn.rollback()
            return 0

        except Exception as e:
            print(f"❌ Error auto-archiving: {e}")
            if conn:
                conn.rollback()
            import traceback
            traceback.print_exc()
            return 0

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()
                print(f" Database connection closed")

    # LOG MANAGER ACTION
    def log_action(self, manager_id, action, details):
        try:
            conn = Database.connect()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO manager_logs (manager_id, action, details, timestamp)
                VALUES (%s, %s, %s, NOW())
            """, (manager_id, action, details))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error logging manager action: {e}")
            return False

    def log_activity(self, userid, actiontype, medicineid=None):
        print(f"\n🔍 LOG_ACTION CALLED:")
        print(f"   userid: {userid} (type: {type(userid)})")
        print(f"   actiontype: {actiontype} (type: {type(actiontype)})")
        print(f"   medicineid: {medicineid} (type: {type(medicineid)})")

        try:
            conn = Database.connect()
            cursor = conn.cursor()

            # Validate actiontype
            valid_actions = ['add', 'alter', 'login', 'logout']
            if actiontype not in valid_actions:
                print(f"❌ Invalid actiontype: {actiontype}")
                print(f"   Valid options: {valid_actions}")
                return False

            query = """
                INSERT INTO logs (userid, medicineid, actiontype, actiondate) 
                VALUES (%s, %s, %s, NOW())
            """

            values = (userid, medicineid, actiontype)
            print(f"🔍 Executing query: {query}")
            print(f"🔍 With values: {values}")

            cursor.execute(query, values)
            conn.commit()

            cursor.execute("SELECT LAST_INSERT_ID()")
            last_id = cursor.fetchone()[0]
            print(f"✅ Log saved successfully! logid: {last_id}")

            cursor.close()
            conn.close()
            return True

        except mysql.connector.Error as db_err:
            print(f"❌ DATABASE ERROR: {db_err}")
            print(f"   Error Code: {db_err.errno}")
            print(f"   SQL State: {db_err.sqlstate}")
            print(f"   Message: {db_err.msg}")
            import traceback
            traceback.print_exc()
            return False

        except Exception as e:
            print(f"❌ GENERAL ERROR logging action: {e}")
            import traceback
            traceback.print_exc()
            return False