from database import Database
from login import Login


def migrate_existing_passwords():
    conn = Database.connect()
    cur = conn.cursor()

    try:
        cur.execute("SELECT userid, username, password FROM user")
        users = cur.fetchall()

        print(f"\nFound {len(users)} users to migrate:\n")

        for userid, username, plain_password in users:
            print(f"Processing user: {username}")
            print(f"  Old password (plain): {plain_password}")

            # Hash the password
            hashed = Login.hash_password(plain_password)
            print(f"  New password (hashed): {hashed[:50]}...")

            # Update database
            cur.execute("""
                UPDATE user 
                SET password = %s 
                WHERE userid = %s
            """, (hashed, userid))

            print(f"  ✅ Updated!\n")

        conn.commit()
        print("=" * 60)
        print(f"✅ SUCCESS! Migrated {len(users)} passwords")
        print("=" * 60)

    except Exception as e:
        conn.rollback()
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    print("\nWARNING: This will hash all passwords in the database!")
    print("Make sure you have a backup before proceeding.\n")

    response = input("Continue? (yes/no): ").lower()

    if response == 'yes':
        migrate_existing_passwords()
    else:
        print("Migration cancelled.")