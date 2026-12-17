import sqlite3
from algoritms.request_storage import database_path

class AutoService:
    def __init__(self, name:str,x: int, y: int, address: str, capacity: int, occupancy: int, services: list[int], provider_id: int)->None:
        self.name=name
        self.x=x
        self.y=y
        self.capacity=capacity
        self.occupancy=occupancy
        self.address=address
        self.services=services
        self.provider_id=provider_id

def load_catalog():
    connection=sqlite3.connect(database_path)
    try:
        rows=connection.execute("""
            SELECT p.id, p.name, loc.x, loc.y, loc.address,
                   loc.capacity, loc.occupied, ps.service
            FROM providers AS p
            JOIN workshop_locations AS loc ON loc.provider_id = p.id
            JOIN provider_services AS ps ON ps.provider_id = p.id
            ORDER BY p.id, ps.service
        """).fetchall()
    finally:
        connection.close()

    workshops={}
    for provider_id, name,x,y,address,capacity,occupied,service in rows:
        if provider_id not in workshops:
            workshops[provider_id] = AutoService(
                name=name,
                x=x,
                y=y,
                address=address,
                capacity=capacity,
                occupancy=occupied,
                services=[],
                provider_id=provider_id,
            )

        workshops[provider_id].services.append(service)

    return list(workshops.values())


def distance (user_x,user_y,service: AutoService):
    return(((service.x-user_x)**2+(service.y-user_y)**2)**0.5)

def nearest(user_x,user_y,required_service):
    catalog = load_catalog()
    best_service = None
    best_distance=10000
    for service in catalog:
        current_distance=distance(user_x,user_y,service)
        if service.occupancy<service.capacity and current_distance<best_distance and required_service in service.services:
                best_distance=current_distance
                best_service=service

    if best_service==None:
        for service in catalog:
            current_distance = distance(user_x, user_y, service)
            if current_distance<best_distance and required_service in service.services:
                best_distance=current_distance
                best_service=service
    return best_service




