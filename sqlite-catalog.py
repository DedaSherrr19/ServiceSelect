import sqlite3
from request_storage import database_path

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

# connection.execute(
#     "INSERT OR IGNORE INTO providers (name) VALUES (?)",("АвтоПульс",),
# )
#
# provider_id = connection.execute(
#     "SELECT id FROM providers WHERE name = ?",
#     ("АвтоПульс",),
# ).fetchone()[0]


# connection.execute("""
#     INSERT OR IGNORE INTO workshop_locations
#         (provider_id, address, x, y, capacity, occupied)
#     VALUES (?, ?, ?, ?, ?, ?)
# """, (provider_id, "Моторная улица, 12", 150, 200, 4, 4))


# connection.executemany(
#     "INSERT OR IGNORE INTO provider_services (provider_id, service) VALUES (?, ?)",
#     [
#         (provider_id, 5),
#         (provider_id, 1),
#         (provider_id, 4),
#     ],
# )
connection.commit()

# cursor=connection.execute("""
#     SELECT providers.name, workshop_locations.address, workshop_locations.x,workshop_locations.y,
#         workshop_locations.capacity, workshop_locations.occupied,
#         workshop_locations.capacity-workshop_locations.occupied AS free_places
#         FROM providers
#         JOIN workshop_locations ON workshop_locations.provider_id
# """)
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

    connection.execute("""
        INSERT INTO workshop_locations (provider_id, address,x,y,capacity,occupied)
        VALUES (?,?,?,?,?,?)
        ON CONFLICT(provider_id) DO UPDATE SET
            address=excluded.address,
            x=excluded.x,
            y=excluded.y
        WHERE workshop_locations.address=?
    """, (provider_id,address,x,y,capacity,occupance,old_address))
    service_rows=[]
    for service in services:
        service_rows.append((provider_id,service))
    connection.executemany(
        "INSERT OR IGNORE INTO provider_services (provider_id,service) VALUES (?,?)",
        service_rows,
    )
connection.commit()

connection.close()

connection=sqlite3.connect(database_path)
cursor = connection.execute("""
    SELECT providers.name,workshop_locations.address,
           workshop_locations.x,workshop_locations.y,
           workshop_locations.capacity,workshop_locations.occupied,
           workshop_locations.capacity-workshop_locations.occupied AS free_places
    FROM providers
    JOIN workshop_locations ON workshop_locations.provider_id=providers.id
""")
rows=cursor.fetchall()
required_service=3
matching_workshop=connection.execute(
    "SELECT providers.name FROM providers JOIN provider_services ON provider_services.provider_id = providers.id WHERE provider_services.service=?",(required_service,)).fetchall()

connection.close()
print(matching_workshop)


