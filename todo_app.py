import json
from datetime import datetime


# Model

class TodoModel:
    def __init__(self):
        self.filename = "zadania.json"
        self.tasks = self.load_tasks()

    def load_tasks(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_tasks(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, indent=4, ensure_ascii=False)

    def add_task(self, title, deadline, priority):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        task = {
            "title": title,
            "deadline": deadline,
            "priority": priority,
            "created": now,
            "status": "oczekujące"
        }
        self.tasks.append(task)
        self.save_tasks()

    def get_tasks(self):
        return self.tasks

    def remove_task(self, index):
        try:
            self.tasks.pop(index)
            self.save_tasks()
            return True
        except:
            return False



# View

class TodoView:
    @staticmethod
    def show_tasks(tasks):
        if not tasks:
            print("Brak zadań.")
        else:
            print("\nLista zadań:")
            for i, t in enumerate(tasks):
                print(f"{i+1}. {t['title']} | termin: {t['deadline']} | priorytet: {t['priority']} | status: {t['status']}")
        print()

    @staticmethod
    def show_message(msg):
        print(msg)
        print()



# Controller

class TodoController:
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def add_task(self):
        title = input("Podaj tytuł zadania: ")
        deadline = input("Podaj termin (np. 2025-12-01): ")
        priority = input("Priorytet (wysoki/średni/niski): ")

        self.model.add_task(title, deadline, priority)
        self.view.show_message("Dodano zadanie!")

    def show_tasks(self):
        tasks = self.model.get_tasks()
        self.view.show_tasks(tasks)

    def remove_task(self):
        index = int(input("Podaj numer zadania do usunięcia: ")) - 1
        if self.model.remove_task(index):
            self.view.show_message("Usunięto zadanie!")
        else:
            self.view.show_message("Błędny numer zadania!")



# Uruchomienie aplikacji

if __name__ == "__main__":
    controller = TodoController(TodoModel(), TodoView())

    while True:
        print("1. Dodaj zadanie")
        print("2. Pokaż zadania")
        print("3. Usuń zadanie")
        print("4. Wyjście")

        choice = input("Wybierz opcję: ")

        if choice == "1":
            controller.add_task()
        elif choice == "2":
            controller.show_tasks()
        elif choice == "3":
            controller.remove_task()
        elif choice == "4":
            print("Zamykanie programu...")
            break
        else:
            print("Niepoprawny wybór.\n")