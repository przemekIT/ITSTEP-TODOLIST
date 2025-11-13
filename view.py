
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from controller import Controller
from model import TaskModel
from utils import parse_iso, iso_or_none

class AddTaskDialog(simpledialog.Dialog):
    def body(self, master):
        tk.Label(master, text='Tytuł:').grid(row=0, sticky='w')
        self.title_var = tk.Entry(master, width=40)
        self.title_var.grid(row=0, column=1)
        tk.Label(master, text='Opis:').grid(row=1, sticky='w')
        self.desc_var = tk.Entry(master, width=40)
        self.desc_var.grid(row=1, column=1)
        tk.Label(master, text='Termin (YYYY-MM-DD HH:MM) - opcjonalnie:').grid(row=2, sticky='w')
        self.due_var = tk.Entry(master, width=40)
        self.due_var.grid(row=2, column=1)
        tk.Label(master, text='Priorytet:').grid(row=3, sticky='w')
        self.priority_cb = ttk.Combobox(master, values=['wysoki','średni','niski'], state='readonly')
        self.priority_cb.current(1)
        self.priority_cb.grid(row=3, column=1)
        return self.title_var

    def apply(self):
        self.result = {
            'title': self.title_var.get().strip(),
            'description': self.desc_var.get().strip() or None,
            'due': None,
            'priority': self.priority_cb.get()
        }
        raw = self.due_var.get().strip()
        if raw:
            try:
                dt = datetime.fromisoformat(raw) if 'T' in raw else datetime.strptime(raw, '%Y-%m-%d %H:%M')
                self.result['due'] = dt.isoformat()
            except Exception:
                messagebox.showwarning('Błąd', 'Niepoprawny format daty. Użyj YYYY-MM-DD HH:MM lub ISO.')
                self.result = None

class MainView(tk.Frame):
    def __init__(self, master, controller: Controller):
        super().__init__(master)
        self.master = master
        self.controller = controller
        self.pack(fill='both', expand=True)
        self.create_widgets()
        self.refresh()

        self.check_notifications()

    def create_widgets(self):
        top = tk.Frame(self)
        top.pack(fill='x', padx=8, pady=6)
        tk.Button(top, text='Dodaj', command=self.on_add).pack(side='left')
        tk.Button(top, text='Usuń', command=self.on_delete).pack(side='left', padx=6)
        tk.Button(top, text='Oznacz jako wykonane', command=self.on_mark_done).pack(side='left')

        tk.Label(top, text='Priorytet:').pack(side='left', padx=(12,0))
        self.priority_filter = ttk.Combobox(top, values=['wszystkie','wysoki','średni','niski'], state='readonly', width=8)
        self.priority_filter.current(0); self.priority_filter.pack(side='left')
        tk.Label(top, text='Status:').pack(side='left', padx=(8,0))
        self.status_filter = ttk.Combobox(top, values=['wszystkie','oczekujące','wykonane'], state='readonly', width=12)
        self.status_filter.current(0); self.status_filter.pack(side='left')

        tk.Button(top, text='Filtruj', command=self.refresh).pack(side='left', padx=6)
        tk.Button(top, text='Pokaż na dziś', command=self.on_today).pack(side='left')

        cols = ('title','due','priority','status')
        self.tree = ttk.Treeview(self, columns=cols, show='headings', selectmode='browse')
        for c, h in zip(cols, ['Tytuł','Termin','Priorytet','Status']):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=150)
        self.tree.pack(fill='both', expand=True, padx=8, pady=8)

        self.tree.bind('<Double-1>', self.on_show_details)

    def refresh(self):
        priority = self.priority_filter.get() or 'wszystkie'
        status = self.status_filter.get() or 'wszystkie'
        tasks = self.controller.get_tasks(priority=priority, status=status, due_today=False)
        for i in self.tree.get_children():
            self.tree.delete(i)
        for t in tasks:
            due = t.due or ''
            self.tree.insert('', 'end', iid=t.id, values=(t.title, due, t.priority, t.status))
            if t.status == 'wykonane':
                self.tree.item(t.id, tags=('done',))
            elif t.priority == 'wysoki':
                self.tree.item(t.id, tags=('high',))
            elif t.priority == 'średni':
                self.tree.item(t.id, tags=('med',))
            else:
                self.tree.item(t.id, tags=('low',))
        self.tree.tag_configure('done', foreground='gray')
        self.tree.tag_configure('high', foreground='red')
        self.tree.tag_configure('med', foreground='orange')
        self.tree.tag_configure('low', foreground='green')

    def on_add(self):
        dlg = AddTaskDialog(self.master, title='Dodaj zadanie')
        if dlg.result:
            self.controller.add_task(dlg.result['title'], dlg.result['description'], dlg.result['due'], dlg.result['priority'])
            self.refresh()

    def on_delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Info', 'Wybierz zadanie do usunięcia.')
            return
        task_id = sel[0]
        if messagebox.askyesno('Usuń', 'Na pewno usunąć zadanie?'):
            self.controller.delete_task(task_id)
            self.refresh()

    def on_mark_done(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Info', 'Wybierz zadanie.')
            return
        task_id = sel[0]
        self.controller.mark_done(task_id)
        self.refresh()

    def on_today(self):
        priority = self.priority_filter.get() or 'wszystkie'
        status = self.status_filter.get() or 'wszystkie'
        tasks = self.controller.get_tasks(priority=priority, status=status, due_today=True)
        for i in self.tree.get_children():
            self.tree.delete(i)
        for t in tasks:
            due = t.due or ''
            self.tree.insert('', 'end', iid=t.id, values=(t.title, due, t.priority, t.status))

    def on_show_details(self, event):
        sel = self.tree.selection()
        if not sel: return
        t = None
        for it in self.controller.model.get_all():
            if it.id == sel[0]:
                t = it; break
        if not t: return
        txt = f"Tytuł: {t.title}\nOpis: {t.description or ''}\nTermin: {t.due or ''}\nPriorytet: {t.priority}\nStatus: {t.status}"
        messagebox.showinfo('Szczegóły zadania', txt)

    def check_notifications(self):
        tasks = self.controller.get_due_notifications()
        if tasks:
            s = '\n'.join([f"{t.title} — termin: {t.due or ''}" for t in tasks])
            messagebox.showwarning('Powiadomienia - zadania bliskie terminu', s)
