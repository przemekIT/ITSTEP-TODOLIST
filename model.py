
from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime
import json, os
from utils import now_iso, parse_iso, iso_or_none, gen_id

DATA_FILE = 'tasks.json'

@dataclass
class Task:
    id: str
    title: str
    description: Optional[str]
    due: Optional[str]  # ISO string or None
    priority: str       # 'wysoki'|'średni'|'niski'
    status: str         # 'oczekujące'|'wykonane'
    created_at: Optional[str]

    def to_dict(self):
        return asdict(self)

    def due_dt(self):
        return parse_iso(self.due)

class TaskModel:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.tasks: List[Task] = []
        self.load()

    def load(self):
        if not os.path.exists(self.path):
            self.tasks = []
            self.save()
            return
        with open(self.path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
        self.tasks = [Task(**t) for t in data]

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False, indent=4)

    def add_task(self, title, description=None, due=None, priority='średni'):
        t = Task(id=gen_id(), title=title, description=description, due=due, priority=priority, status='oczekujące', created_at=now_iso())
        self.tasks.append(t)
        self.save()
        return t

    def delete_task(self, task_id):
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        changed = len(self.tasks) != before
        if changed:
            self.save()
        return changed

    def mark_done(self, task_id):
        for t in self.tasks:
            if t.id == task_id:
                t.status = 'wykonane'
                self.save()
                return True
        return False

    def get_all(self):
        return list(self.tasks)

    def filter(self, priority=None, status=None, due_today=False):
        res = self.tasks
        if priority and priority != 'wszystkie':
            res = [t for t in res if t.priority == priority]
        if status and status != 'wszystkie':
            res = [t for t in res if t.status == status]
        if due_today:
            today = datetime.now().date()
            res = [t for t in res if t.due_dt() is not None and t.due_dt().date() == today]
        res.sort(key=lambda x: (x.due_dt() is None, x.due_dt() or datetime.max))
        return res
