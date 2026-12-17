import sqlite3

database_path='sql/service_requests.sqlite3'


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
