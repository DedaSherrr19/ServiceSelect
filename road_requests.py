user_x,user_y=int(input()),int(input())
class AutoService:
    def __init__(self, name:str,x: int, y: int, address: str, capacity: int, occupancy: int, services: list[str])->None:
        self.name=name
        self.x=x
        self.y=y
        self.capacity=capacity
        self.address=address
        self.services=services

s1=AutoService(
    name="Motor",
    x=150,
    y=200,
    capacity=5,
    occupancy=0,
    address="Leninskiy_Prospect_15",
    services=["Oil_Refresh","Engine_Tuning"]
)
s2=AutoService(
    name="ProService",
    x=400,
    y=100,
    capacity=5,
    occupancy=0,
    address="ulica_dom",
    services=["Oil_Refresh","Engine_Tuning","Wheels"]
)
catalog=[s1,s2]
def distance (user_x,user_y,service: AutoService):
    return(((service.x-user_x)**2+(service.y-user_y)**2)**0.5)


def nearest(user_x,user_y):
    best_service=None
    best_distance=10000
    for service in catalog:
        if service.capacity<=0:
            continue
        current_distance=distance(user_x,user_y,service)
        if current_distance<best_distance:
                best_distance=current_distance
                best_service=service

    if best_service==None:
        return None
    return best_service.name

if nearest(user_x,user_y)==None:
    print('Не нашлось подзодящего сервиса')
else:
    print(nearest(user_x,user_y))