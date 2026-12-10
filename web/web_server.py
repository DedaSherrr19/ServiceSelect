import sqlite3
import sys
from pathlib import Path

from aiohttp import web

web_folder=Path(__file__).resolve().parent
if not __package__:
    sys.path.insert(0,str(web_folder.parent))

from road_requests import load_catalog,nearest
from request_storage import save_request


async def receive_request(request):
    try:
        data=await request.json()
        x,y,service=data['x'],data['y'],data['service']
    except (ValueError,TypeError,KeyError):
        return web.Response(text='Не удалось прочитать данные заявки.',status=400)

    if (
        type(x) not in (int,float) or not 0<=x<=2822
        or type(y) not in (int,float) or not 0<=y<=1252
        or type(service) is not int or not 1<=service<=5
    ):
        return web.Response(text='Проверь координаты и выбранную услугу.',status=400)

    try:
        workshop=nearest(x,y,service)
        if workshop is None:
            provider_id=None
            name='Подходящий сервис не найден'
            reason=name
        else:
            provider_id=workshop.provider_id
            name=workshop.name
            reason='Есть свободные места' if workshop.occupancy<workshop.capacity else 'Свободных мест нет'

        request_id=save_request(x,y,service,provider_id,reason)
    except sqlite3.Error:
        return web.Response(text='Не удалось сохранить заявку. Попробуй ещё раз.',status=503)

    message=f'Заявка №{request_id} · {reason}'
    has_free_places=None
    if workshop is not None:
        message=f'Заявка №{request_id} · {name} · {reason}'
        has_free_places=workshop.occupancy<workshop.capacity

    return web.json_response({
        'message':message,
        'provider_id':provider_id,
        'has_free_places':has_free_places,
    })


async def list_workshops(request):
    try:
        workshops=load_catalog()
    except sqlite3.Error:
        return web.Response(text='Не удалось загрузить автосервисы.',status=503)

    return web.json_response([
        {'id':workshop.provider_id,'x':workshop.x,'y':workshop.y}
        for workshop in workshops
    ])


async def serve_web_file(request):
    filename=request.match_info['filename']
    if filename not in ('index.html','web_logics.js','ufa.svg','workshop-icon.png'):
        raise web.HTTPNotFound()
    return web.FileResponse(web_folder/filename)


app=web.Application()
app.router.add_post('/requests',receive_request)
app.router.add_get('/workshops',list_workshops)
app.router.add_get('/web/{filename}',serve_web_file)

if __name__=='__main__':
    web.run_app(app,host='127.0.0.1',port=8000)
