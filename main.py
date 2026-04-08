import sys
from gui import PasswordManagerApp
import tkinter as tk


def run_gui():
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()


def run_cli():
    from cli import main
    main()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        run_cli()
    else:
        run_gui()