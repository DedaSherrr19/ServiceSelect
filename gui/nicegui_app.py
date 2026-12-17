import sqlite3
from nicegui import app,run,ui

from algoritms.address_catalog import initialize_address_catalog,load_addresses
from algoritms.request_storage import save_request
from algoritms.road_requests import load_catalog,nearest


app.add_static_file(url_path='/assets/ufa.svg',local_file='web/ufa.svg')
app.add_static_file(url_path='/assets/workshop-icon.png',local_file='web/workshop-icon.png')

ui.add_css("""
    body, .q-btn, .q-field, .q-menu { font-family: system-ui, sans-serif; }
    body.body--dark { background: #151618; color: #f3f4f6; }
    .service-page { max-width: 860px; gap: 12px; }
    .page-title { font-size: clamp(24px, 5vw, 30px); font-weight: 650; line-height: 1.15; }
    .address-fields { grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: 8px; }
    .status-text { font-size: 14px; color: #bec2c9; }
    .request-result { font-size: 16px; white-space: pre-line; }
    .status-text:empty, .request-result:empty { display: none; }
    .map-viewport {
        height: min(384px, 44vw, 55vh);
        container-type: size;
        overflow: auto;
        overflow-anchor: none;
        overscroll-behavior: contain;
        background: #16191d;
        border-radius: 6px;
    }
    .map-frame { box-sizing: border-box; width: 100%; }
    .zoom-controls {
        position: absolute;
        right: 12px;
        bottom: 12px;
        display: flex;
        gap: 6px;
        z-index: 20;
    }
    .zoom-controls .q-btn {
        width: 44px;
        height: 44px;
        min-height: 44px;
        font-size: 22px;
        background: #242629;
        border: 1px solid #44474d;
    }
""",shared=True)


async def prepare_address_catalog():
    await run.io_bound(initialize_address_catalog)


app.on_startup(prepare_address_catalog)

map_width=2822
map_height=1252

services={
    1:'Проблема с электрикой',
    2:'Перегрев двигателя',
    3:'Проблема с колесом',
    4:'Двигатель не запускается',
    5:'Не знаю, в чём проблема',
}

gray='#a4abb4'
green='#42cf83'
yellow='#f2c94c'


def register_request(x,y,service):
    workshop=nearest(x,y,service)

    if workshop is None:
        reason='Подходящий сервис не найден'
        request_id=save_request(x,y,service,None,reason)
        return f'Заявка №{request_id}\n{reason}.',None,None

    if workshop.occupancy<workshop.capacity:
        reason='Есть свободные места'
        color=green
    else:
        reason='Свободных мест нет'
        color=yellow

    request_id=save_request(x,y,service,workshop.provider_id,reason)
    message=f'Заявка №{request_id}\n{workshop.name}. {reason}.'
    return message,workshop.provider_id,color


async def user_page():
    selected_point=None
    zoom_level=1.0
    submitting=False

    workshop_markers={}

    def place_marker(marker,x,y):
        left=x/map_width*100
        top=y/map_height*100
        marker.style(f'left:{left}%;top:{top}%')

    def set_point(x,y):
        nonlocal selected_point
        selected_point=(x,y)

        place_marker(user_marker,x,y)
        user_marker.set_visibility(True)

        label=f'X = {x:.2f}, Y = {y:.2f}'
        position_label.set_text(label)

    def select_point(event):
        street_select.set_value(None)
        set_point(event.image_x,event.image_y)

    def select_street(event):
        nonlocal selected_point
        houses=addresses.get(event.value,{})
        house_select.set_options(list(houses),value=None)
        house_select.set_enabled(bool(houses))

        selected_point=None
        user_marker.set_visibility(False)
        position_label.set_text('Выбери дом или нажми на карту.' if houses
                                else 'Выбери улицу и дом или нажми на карту.')

    def select_house(event):
        street=street_select.value
        house=event.value
        point=addresses.get(street,{}).get(house)
        if point is None:
            return

        x,y=point
        set_point(x,y)
        position_label.set_text('')
        user_marker.run_method('scrollIntoView',{'block':'nearest','inline':'nearest','container':'nearest'})

    def change_zoom(factor):
        nonlocal zoom_level
        zoom_level=max(1,min(8,zoom_level*factor))

        if zoom_level==1:
            map_frame.style('width:100%;padding:0')
        else:
            map_frame.style(f'width:{(zoom_level+1)*100}%;padding:50cqh 50cqw')

        x,y=selected_point or (map_width/2,map_height/2)
        place_marker(zoom_target,x,y)
        zoom_target.run_method('scrollIntoView',{'block':'center','inline':'center','container':'nearest'})

        zoom_in.set_enabled(zoom_level<8)
        zoom_out.set_enabled(zoom_level>1)

    async def submit_request():
        nonlocal submitting
        if submitting:
            return

        if selected_point is None:
            position_label.set_text('Сначала выбери улицу и дом или нажми на карту.')
            return

        x,y=selected_point

        service=problem_select.value

        submitting=True
        submit_button.disable()
        result_label.set_text('Подбираем автосервис…')

        try:
            message,provider_id,color=await run.io_bound(
                register_request,x,y,service,
            )
            result_label.set_text(message)

            for marker in workshop_markers.values():
                marker.style(f'background-color:{gray}')

            marker=workshop_markers.get(provider_id)
            if marker is not None:
                marker.style(f'background-color:{color}')

        except sqlite3.Error:
            result_label.set_text('Не удалось сохранить заявку. Попробуй ещё раз.')

        finally:
            submitting=False
            submit_button.enable()

    try:
        catalog=await run.io_bound(load_catalog)
        catalog_message=''
    except sqlite3.Error:
        catalog=[]
        catalog_message='Не удалось загрузить автосервисы.'

    try:
        addresses=await run.io_bound(load_addresses)
    except sqlite3.Error:
        addresses={}

    ui.dark_mode(True)

    with ui.column().classes('service-page w-full mx-auto'):
        ui.label('Подбор автосервиса').classes('page-title').props('role=heading aria-level=1')

        with ui.element('div').classes('address-fields grid w-full'):
            street_options={street:street.removeprefix('улица ') for street in addresses}
            street_select=ui.select(street_options,label='Улица',on_change=select_street).classes('w-full').props('outlined dense')
            street_select.set_enabled(bool(addresses))
            house_select=ui.select([],label='Дом',on_change=select_house).classes('w-full').props('outlined dense')
            house_select.disable()
        if not addresses:
            ui.label('Справочник недоступен. Укажи место на карте.')

        with ui.element('div').classes('relative w-full'):
            with ui.element('div').classes('map-viewport'):
                with ui.element('div').classes('map-frame') as map_frame:
                    with ui.element('div').classes('map-canvas relative w-full').style('aspect-ratio:2822/1252'):
                        ui.interactive_image(
                            '/assets/ufa.svg',
                            on_mouse=select_point,
                        ).classes('w-full').props('role=img aria-label="Карта Уфы"')

                        for workshop in catalog:
                            marker=ui.element('span').classes(
                                'absolute w-7 h-7 pointer-events-none'
                            ).style(
                                f'background-color:{gray};'
                                'mask:url(/assets/workshop-icon.png) center / contain no-repeat;'
                                'transform:translate(-50%,-50%)'
                            )
                            place_marker(marker,workshop.x,workshop.y)
                            workshop_markers[workshop.provider_id]=marker

                        user_marker=ui.element('span').classes(
                            'user-marker absolute z-10 w-4 h-4 rounded-full bg-blue-500 '
                            'border-2 border-white pointer-events-none'
                        ).style('transform:translate(-50%,-50%)')
                        user_marker.set_visibility(False)
                        zoom_target=ui.element('span').classes('absolute pointer-events-none').style(
                            'width:1px;height:1px;opacity:0;transform:translate(-50%,-50%)'
                        ).props('aria-hidden=true')
            with ui.element('div').classes('zoom-controls').props('role=group aria-label="Масштаб карты"'):
                zoom_in=ui.button('+',on_click=lambda: change_zoom(1.5),color=None).props(
                    'flat aria-label="Приблизить карту"'
                )
                zoom_out=ui.button('−',on_click=lambda: change_zoom(1/1.5),color=None).props(
                    'flat aria-label="Отдалить карту"'
                )
                zoom_out.disable()

        position_label=ui.label('Выбери улицу и дом или нажми на карту.').classes('status-text').props('role=status')
        problem_select=ui.select(services,label='Что случилось?',value=5).classes('w-full').props('outlined')
        submit_button=ui.button('Подобрать автосервис',on_click=submit_request).props('unelevated no-caps')
        result_label=ui.label(catalog_message).classes('request-result').props('role=status')


if __name__=='__main__':
    ui.run(root=user_page,host='127.0.0.1',port=8000,reload=False,show=False)
