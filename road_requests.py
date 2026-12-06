
# user_x,user_y=int(input()),int(input())
import sqlite3
from request_storage import save_request
# print('1 проблема с электрикой')
# print('2 перегрев двигателя')
# print('3 проблема с колесом')
# print('4 двигатель не запускается')
# print('5 не знаю в чём проблема')
# required_service=int(input())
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

# s1=AutoService(
#     name="АвтоПульс",
#     x=150,
#     y=200,
#     capacity=4,
#     occupancy=4,#0
#     address="Моторная улица, 12",
#     services=[5, 1, 4]
# )
# s2=AutoService(
#     name="ProService",
#     x=400,
#     y=100,
#     capacity=3,
#     occupancy=1,#0
#     address="Шинный проезд, 7",
#     services=[3]
# )
# s3=AutoService(
#         name="Термомотор",
#         x=280,
#         y=320,
#         address="Радиаторная улица, 18",
#         capacity=3,
#         occupancy=3,#0
#         services=[2, 5],
# )
# s4=AutoService(
#         name="Вольт Авто",
#         x=510,
#         y=260,
#         address="Энергетический переулок, 4",
#         capacity=4,
#         occupancy=2,#0
#         services=[1, 4],
# )
# s5=AutoService(
#         name="Дорожный Бокс",
#         x=640,
#         y=410,
#         address="Объездная улица, 21",
#         capacity=5,
#         occupancy=0,#0
#         services=[3, 5, 4],
# )
# catalog=[s1,s2,s3,s4,s5]

def load_catalog():
    connection = sqlite3.connect("service_requests.sqlite3")
    try:
        rows = connection.execute("""
            SELECT p.id, p.name, loc.x, loc.y, loc.address,
                   loc.capacity, loc.occupied, ps.service
            FROM providers AS p
            JOIN workshop_locations AS loc ON loc.provider_id = p.id
            JOIN provider_services AS ps ON ps.provider_id = p.id
            ORDER BY p.id, ps.service
        """).fetchall()
    finally:
        connection.close()

    workshops = {}
    for provider_id, name, x, y, address, capacity, occupied, service in rows:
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
        #if service.capacity<=0:
            #continue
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

# best_service=nearest(user_x,user_y,required_service)
# print(best_service.name)
# if best_service is None:
#     provider_id=None
#     reason='Подходящих сервисов нет'
# else:
#     provider_id = best_service.provider_id
#     if best_service.occupancy>=best_service.capacity:
#
#         reason='Свободных мест нет'
#     else:
#         reason='Есть свободные места'
#
# request_id=save_request(user_x,user_y,required_service,provider_id,reason)
#
# print(f'Заявка: {request_id}, Статус: {reason}')




