import tkinter as tk

from manager_gui import build_manager
from user_gui import build_user


if __name__ == "__main__":
    user_window = tk.Tk()
    manager_window = tk.Toplevel(user_window)

    refresh_requests = build_manager(manager_window)
    build_user(user_window, refresh_requests)

    user_window.mainloop()