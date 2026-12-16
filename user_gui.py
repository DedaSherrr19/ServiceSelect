import tkinter as tk
from tkinter import ttk
from road_requests import nearest
from request_storage import save_request

window=tk.Tk()
window.title("Подбор автосервиса")
window.geometry("900x600")

form=ttk.Frame(window,padding=12)
form.pack(fill="both",expand=True)

coordinates=ttk.Frame(form)
coordinates.pack(fill="x",pady=(0,10))

ttk.Label(coordinates,text="X").pack(side="left")
x_entry=ttk.Entry(coordinates,width=12)
x_entry.pack(side="left",padx=(5,15))

ttk.Label(coordinates,text="Y").pack(side="left")
y_entry=ttk.Entry(coordinates,width=12)
y_entry.pack(side="left",padx=5)

ttk.Label(form,text="Что случилось?").pack(anchor="w")

problems = (
    "Проблема с электрикой",
    "Перегрев двигателя",
    "Проблема с колесом",
    "Двигатель не запускается",
    "Не знаю, в чём проблема",
)

problem_box=ttk.Combobox(form, values=problems,state="readonly")
problem_box.pack(fill="x",pady=6)
problem_box.current(4)

def send_request():
    try:
        x = float(x_entry.get())
        y = float(y_entry.get())
    except ValueError:
        result_label.config(text="Введите корректные координаты!")
        return

    service=problem_box.current() + 1
    workshop=nearest(x, y, service)

    if workshop is None:
        provider_id = None
        reason="Подходящий сервис не найден"
    else:
        provider_id=workshop.provider_id
        if workshop.occupancy < workshop.capacity:
            reason="Есть свободные места"
        else:
            reason="Свободных мест нет"

    request_id=save_request(x, y, service, provider_id, reason)
    
    if workshop is not None:
        name = workshop.name
    else:
        name = "—"
    result_label.config(text=f"Заявка №{request_id}\n{name}\n{reason}")


ttk.Button(form, text="Отправить", command=send_request).pack(anchor="w")

result_label = ttk.Label(form)

result_label.pack(anchor="w")

window.mainloop()