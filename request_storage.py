import sqlite3
from pathlib import Path

database_path=Path(__file__).resolve().with_name('service_requests.sqlite3')

def save_request(user_x,user_y,required_service,provider_id,reason):
    connection=sqlite3.connect(database_path)
    try:
        connection.execute('PRAGMA foreign_keys=ON')
        cursor=connection.execute(
            """INSERT INTO road_requests (created_at,x,y,service,provider_id,reason) VALUES (CURRENT_TIMESTAMP,?,?,?,?,?)""",(user_x,user_y,required_service,provider_id,reason),)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

# def decide_request(request_id,decision):
#     if request_id not in ('approved','rejected'):
#         return('')