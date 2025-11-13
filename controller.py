
from model import TaskModel
from utils import parse_iso, within_next_hour
from datetime import datetime

class Controller:
    def __init__(self, model: TaskModel):
        self.model = model

    def add_task(self, title, description, due_iso, priority):
        return self.model.add_task(title, description, due_iso, priority)

    def delete_task(self, task_id):
        return self.model.delete_task(task_id)

    def mark_done(self, task_id):
        return self.model.mark_done(task_id)

    def get_tasks(self, priority=None, status=None, due_today=False):
        return self.model.filter(priority=priority, status=status, due_today=due_today)

    def get_due_notifications(self):
        res = []
        for t in self.model.get_all():
            dt = t.due_dt()
            if dt:
                if dt.date() == datetime.now().date() or within_next_hour(dt):
                    res.append(t)
        return res
