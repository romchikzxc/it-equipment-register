from unittest import TestCase
from model import Store


class Inventory(TestCase):
    def setUp(self):
        self.s = Store(':memory:')
        self.s.register('pc-01','ПК','А1')

    def test_id(self):
        with self.assertRaises(ValueError):
            self.s.register(' PC-01 ','ПК','А1')

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.s.register('02',' ','А1')

    def test_twice(self):
        self.s.issue('PC-01','Отдел А')
        with self.assertRaises(ValueError):
            self.s.issue('PC-01','Отдел Б')
        self.assertEqual(self.s.rows()[0][3],'Отдел А')

    def test_return(self):
        self.s.issue('PC-01','Отдел А')
        self.s.release('PC-01')
        self.assertEqual(self.s.rows()[0][3],'')
        self.assertEqual(len(self.s.history('PC-01')),3)

    def test_invalid_return(self):
        with self.assertRaises(ValueError):
            self.s.release('PC-01')

    def test_blank_holder(self):
        with self.assertRaises(ValueError):
            self.s.issue('PC-01',' ')
