import tkinter as tk
from tkinter import ttk
import sqlite3
from request_storage import database_path
window=tk.Tk()
window.title("Журнал")
window.geometry("900x600")
tabs=ttk.Notebook(window)
tabs.pack(fill='both',expand=True)
request_tab=ttk.Frame(tabs,padding='10')
workshop_tab=ttk.Frame(tabs,padding='10')
tabs.add(request_tab,text='Заявки')
tabs.add(workshop_tab,text='Загруженность сервисов')

columns=('№','Время','Координаты','Услуга','Автосервис','Статус')
request_table=ttk.Treeview(request_tab,columns=columns,show='headings')
widths=(50,160,110,150,150,145)

for column,width in zip(columns,widths):
    request_table.heading(column,text=column)
    request_table.column(column,width=width)
request_table.pack(fill="both", expand=True)

# connection=sqlite3.connect("service_requests.sqlite3")
# rows=connection.execute("""
#     SELECT r.id, r.created_at, r.x, r.y, r.service, p.name, r.decision
#     FROM road_requests AS r
#     LEFT JOIN providers AS p ON p.id=r.provider_id
#     ORDER BY r.id DESC
# """).fetchall()
# connection.close()

services={1:"Автоэлектрика",2:"Система охлаждения",3:"Шиномонтаж",4:"Система запуска",5:"Общая диагностика",}
decisions = {0:"Ожидает решения",1:"Одобрена",2:"Отклонена",}
def refresh_requests():
    connection=sqlite3.connect(database_path)
    rows = connection.execute("""
        SELECT r.id, r.created_at,r.x,r.y,r.service, p.name, r.decision
        FROM road_requests AS r
        LEFT JOIN providers AS p ON p.id = r.provider_id
        ORDER BY r.id
    """).fetchall()
    connection.close()

    for request_id, created_at,x,y,service,workshop,decision in rows:
        row_id=str(request_id)
        values=(request_id,created_at,(x,y),services[service],workshop or "—",decisions[decision],)

        if request_table.exists(row_id):
            request_table.item(row_id,values=values)
        else:
            request_table.insert("",0,iid=row_id,values=values)

    window.after(1000,refresh_requests)



workshop_columns=('Автосервис','Адрес','Всего мест','Занято','Свободно')
workshop_widths=('170','260','100','90','90')

workshop_table=ttk.Treeview(workshop_tab,columns=workshop_columns,show='headings',)
for column, width in zip(workshop_columns,workshop_widths):
    workshop_table.heading(column,text=column)
    workshop_table.column(column,width=width)

workshop_table.pack(fill="both",expand=True)

connection=sqlite3.connect(database_path)
workshop_rows=connection.execute("""
    SELECT p.id,p.name,loc.address,loc.capacity,loc.occupied,
           loc.capacity-loc.occupied AS free_places
    FROM providers AS p
    JOIN workshop_locations AS loc ON loc.provider_id=p.id
    ORDER BY p.id
""").fetchall()
connection.close()

for provider_id, name, address, capacity, occupied, free_places in workshop_rows:
    workshop_table.insert(
        "",
        "end",
        iid=str(provider_id),
        values=(name,address,capacity,occupied,free_places),
    )


def release_place():
    selected=workshop_table.selection()
    if not selected:
        workshop_message.config(text='Сначала выбери автосервис.')
        return
    provider_id=selected[0]

    connection=sqlite3.connect(database_path)
    cursor=connection.execute("""
        UPDATE workshop_locations
        SET occupied=occupied-1
        WHERE provider_id=? AND occupied>0
    """, (provider_id,))

    if cursor.rowcount==0:
        connection.close()
        workshop_message.config(text="Занятых мест уже нет.")
        return

    occupied, free_places = connection.execute("""
        SELECT occupied,capacity-occupied
        FROM workshop_locations
        WHERE provider_id=?
    """, (provider_id,)).fetchone()

    connection.commit()
    connection.close()

    workshop_table.set(provider_id,"Занято",occupied)
    workshop_table.set(provider_id,"Свободно",free_places)
    workshop_message.config(text="Одно место освобождено.")


ttk.Button(
    workshop_tab,
    text="Освободить место",
    command=release_place,
).pack(anchor="w", pady=5)

workshop_message=ttk.Label(workshop_tab, text="")
workshop_message.pack(anchor="w")




def approve_request():
    selected=request_table.selection()
    if not selected:
        request_message.config(text='Сначала выбери заявку.')
        return
    request_id=selected[0]

    connection=sqlite3.connect(database_path)
    request=connection.execute(
        "SELECT provider_id FROM road_requests WHERE id = ? AND decision = 0",
        (request_id,),
    ).fetchone()
    if request is None:
        connection.close()
        request_message.config(text='По этой заявке уже принято решение или она не найдена.')
        return
    provider_id=request[0]
    if provider_id is None:
        connection.close()
        request_message.config(text='У заявки нет рекомендованного автосервиса.')
        return
    cursor=connection.execute("""
        UPDATE workshop_locations
        SET occupied = occupied + 1
        WHERE provider_id = ? AND occupied < capacity
    """, (provider_id,))

    if cursor.rowcount==0:
        connection.close()
        request_message.config(
            text="Свободных мест нет. Заявка остаётся в ожидании."
        )
        return

    decision_update=connection.execute(
        'UPDATE road_requests SET decision=1 WHERE id=? AND decision=0',
        (request_id,),
    )
    if decision_update.rowcount==0:
        connection.rollback()
        connection.close()
        request_message.config(text='По этой заявке уже принято решение.')
        return

    occupied, free_places=connection.execute("""
        SELECT occupied,capacity-occupied
        FROM workshop_locations
        WHERE provider_id=?
    """,(provider_id,)).fetchone()

    connection.commit()
    connection.close()

    request_table.set(request_id,"Статус","Одобрена")
    workshop_table.set(str(provider_id),"Занято",occupied)
    workshop_table.set(str(provider_id),"Свободно",free_places)
    request_message.config(text="Заявка одобрена.")


ttk.Button(
    request_tab,
    text="Одобрить",
    command=approve_request,
).pack(anchor="w", pady=5)

request_message = ttk.Label(request_tab, text="")
request_message.pack(anchor="w")



def reject_request():
    selected=request_table.selection()
    if not selected:
        request_message.config(text="Сначала выбери заявку.")
        return

    request_id=selected[0]

    connection=sqlite3.connect(database_path)
    cursor=connection.execute("""
        UPDATE road_requests
        SET decision=2
        WHERE id=? AND decision=0
    """,(request_id,))
    connection.commit()
    connection.close()

    if cursor.rowcount==1:
        request_table.set(request_id,"Статус","Отклонена")
        request_message.config(text="Заявка отклонена.")
    else:
        request_message.config(text="По этой заявке уже принято решение.")


ttk.Button(
    request_tab,
    text="Отклонить",
    command=reject_request,
).pack(anchor="w",pady=5)



refresh_requests()
window.mainloop()