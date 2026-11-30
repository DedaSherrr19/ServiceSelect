user_x,user_y=int(input()),int(input())
class AutoService:
    def __init__(self, name:str,x: int, y: int, address: str, services: list[str])->None:
        self.name=name
        self.x=x
        self.y=y
        self.address=address
        self.services=services

s1=AutoService(
    name="Motor",
    x = 150,
    y = 200,
    address="Leninskiy_Prospect_15",
    services=["Oil_Refresh","Engine_Tuning"]
)
s2=AutoService(
    name="ProService",
    x = 400,
    y = 100,
    address="ulica_dom",
    services=["Oil_Refresh","Engine_Tuning","Wheels"]
)
catalog=[s1,s2]
def distance (user_x,user_y,service: AutoService):
    return(((service.x-user_x)**2+(service.y-user_y)**2)**0.5)


def nearest(user_x,user_y):
    max=10000
    for service in catalog:
        if distance(user_x,user_y,service)<max:
            max=distance(user_x,user_y,service)
            res=service
    return res.name


print(nearest(user_x,user_y))