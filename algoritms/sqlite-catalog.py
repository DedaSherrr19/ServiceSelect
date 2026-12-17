import sqlite3
from os import makedirs

from algoritms.request_storage import database_path


makedirs('sql',exist_ok=True)
connection=sqlite3.connect(database_path)
connection.execute("PRAGMA foreign_keys=ON")

connection.execute("""
    CREATE TABLE IF NOT EXISTS providers(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
    )
""")

connection.execute("""
    CREATE TABLE IF NOT EXISTS workshop_locations(
        provider_id INTEGER PRIMARY KEY REFERENCES providers(id),
        address TEXT NOT NULL,
        x REAL NOT NULL,
        y REAL NOT NULL,
        capacity INTEGER NOT NULL CHECK (capacity>=0),
        occupied INTEGER NOT NULL CHECK (occupied BETWEEN 0 AND capacity)
    )
""")

connection.execute("""
    CREATE TABLE IF NOT EXISTS provider_services(
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    service INTEGER NOT NULL,
    PRIMARY KEY (provider_id,service)
    )
    
""")

connection.execute("""
    CREATE TABLE IF NOT EXISTS road_requests(
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    x REAL NOT NULL,
    y REAL NOT NULL,
    service INTEGER NOT NULL,
    provider_id INTEGER REFERENCES providers(id),
    reason TEXT NOT NULL,
    decision INTEGER NOT NULL DEFAULT 0
    )
""")

columns = connection.execute("PRAGMA table_info(road_requests)").fetchall()
if not any(column[1]=="decision" for column in columns):
    connection.execute("""
        ALTER TABLE road_requests
        ADD COLUMN decision INTEGER NOT NULL DEFAULT 0
    """)

connection.commit()

workshops_catalog=[
    ("АвтоПульс","Моторная улица,12","Уфа,улица Аксакова",763.3,436.3,4,4,[5, 1, 4]),
    ("ProService","Шинный проезд,7","Уфа, проспект Октября",1668.2,102.7, 3, 1, [3]),
    ("Термомотор","Радиаторная улица,18","Уфа,улицаМенделеева",2178.5,443.9,3,3,[2, 5]),
    ("Вольт Авто","Энергетический переулок,4","Уфа,Айская улица",1405.6,547.1,4,2,[1, 4]),
    ("Дорожный Бокс","Объездная улица,21","Уфа,улица Заки Валиди",835.2,913.7,5,0,[3, 5, 4]),
]

for name,old_address,address,x,y,capacity,occupance,services in workshops_catalog:
    connection.execute(
        "INSERT OR IGNORE INTO providers (name) VALUES (?)",
        (name,),
    )
    provider_id=connection.execute(
        "SELECT id FROM providers WHERE name=?",
        (name,),
    ).fetchone()[0]

    service_rows=[]
    for service in services:
        service_rows.append((provider_id,service))
    connection.executemany(
        "INSERT OR IGNORE INTO provider_services (provider_id,service) VALUES (?,?)",
        service_rows,
    )


connection.commit()
connection.close()



