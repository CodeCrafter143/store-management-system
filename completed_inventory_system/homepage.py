import tkinter as tk
import sys
import subprocess
import os


def add_home_button(window, current_window=None):
    """
    Adds a 'Dashboard' button to any page.
    Clicking it closes the current window and relaunches dashboard.py cleanly.

    Parameters:
        window        : the current Tk or Toplevel window
        current_window: pass this if the page is a Toplevel window.
                        If None, defaults to `window`.
    """

    def go_to_dashboard():
        target = current_window if current_window else window

        # Get the path to dashboard.py (same folder as this script)
        dashboard_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "dashboard.py"
        )

        # Launch dashboard.py as a fresh separate process
        subprocess.Popen([sys.executable, dashboard_path])

        # Destroy the entire current app (all windows)
        try:
            root = target.winfo_toplevel()
            root.destroy()
        except Exception:
            pass

    btn = tk.Button(
        window,
        text="🏠  Dashboard",
        command=go_to_dashboard,
        font=("Times New Roman", 12, "bold"),
        bg="#151571",
        fg="#ffffff",
        activebackground="#ffffff",
        activeforeground="#f7fbf7",
        relief="groove",
        bd=2,
        padx=10,
        pady=5,
        cursor="hand2",
    )

    btn.place(x=15, y=30, relwidth=0.1, relheight=0.04)

    return btn
