
import unittest
import os
import json
from model import TaskModel, Task

class TestTaskModel(unittest.TestCase):
    def setUp(self):
        self.testfile = 'test_tasks.json'
        if os.path.exists(self.testfile):
            os.remove(self.testfile)
        self.model = TaskModel(path=self.testfile)

    def tearDown(self):
        if os.path.exists(self.testfile):
            os.remove(self.testfile)

    def test_add_and_load(self):
        t = self.model.add_task('Test', 'desc', None, 'niski')
        self.assertEqual(len(self.model.get_all()), 1)
        m2 = TaskModel(path=self.testfile)
        self.assertEqual(len(m2.get_all()), 1)
        self.assertEqual(m2.get_all()[0].title, 'Test')

    def test_delete(self):
        t = self.model.add_task('ToDel', None, None, 'średni')
        self.assertTrue(self.model.delete_task(t.id))
        self.assertEqual(len(self.model.get_all()), 0)

    def test_mark_done(self):
        t = self.model.add_task('DoIt', None, None, 'wysoki')
        self.assertTrue(self.model.mark_done(t.id))
        self.assertEqual(self.model.get_all()[0].status, 'wykonane')

if __name__ == '__main__':
    unittest.main()
