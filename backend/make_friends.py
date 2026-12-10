import sqlite3
import uuid
from datetime import datetime, timezone

def make_friends():
    db_path = "D:\\unilink\\backend\\unilink.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    emails = [
        "aachal.chhabra@saveetha.com",
        "aarnav.khanna@saveetha.com",
        "aarush.trivedi@saveetha.com",
        "aayush.chopra@saveetha.com",
        "abdul.yogi@saveetha.com",
        "abha.peri@saveetha.com"
    ]
    
    # Get user IDs
    user_ids = []
    for email in emails:
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        if row:
            user_ids.append(row[0])
            print(f"Found user {email} with ID {row[0]}")
        else:
            print(f"User {email} NOT FOUND in database. Make sure you registered them.")
            
    # Make them friends
    now = datetime.now(timezone.utc).isoformat()
    count = 0
    for i in range(len(user_ids)):
        for j in range(i + 1, len(user_ids)):
            user1 = user_ids[i]
            user2 = user_ids[j]
            
            # Check if connection already exists
            cursor.execute("SELECT id FROM connections WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)", 
                          (user1, user2, user2, user1))
            
            if not cursor.fetchone():
                conn_id = uuid.uuid4().hex
                cursor.execute("""
                    INSERT INTO connections (id, sender_id, receiver_id, status, created_at, updated_at)
                    VALUES (?, ?, ?, 'accepted', ?, ?)
                """, (conn_id, user1, user2, now, now))
                count += 1
                
    conn.commit()
    conn.close()
    print(f"Successfully added {count} new connections between the users!")

if __name__ == "__main__":
    make_friends()
