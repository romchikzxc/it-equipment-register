"""Карточки техники и журнал выдачи. Все операции выполняются в транзакции."""
import sqlite3


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE IF NOT EXISTS devices(
                tag TEXT PRIMARY KEY, title TEXT NOT NULL, place TEXT NOT NULL,
                holder TEXT NOT NULL DEFAULT '');
            CREATE TABLE IF NOT EXISTS events(
                id INTEGER PRIMARY KEY, tag TEXT REFERENCES devices(tag),
                stamp TEXT DEFAULT (datetime('now','localtime')), action TEXT NOT NULL);
        """)

    def register(self, tag, title, place):
        tag, title, place = tag.strip().upper(), title.strip(), place.strip()
        if not all((tag, title, place)):
            raise ValueError('Укажите номер, название и место хранения.')
        try:
            with self.db:
                self.db.execute('INSERT INTO devices(tag,title,place) VALUES(?,?,?)',
                                (tag, title, place))
                self.record(tag, 'Постановка на учёт')
        except sqlite3.IntegrityError as exc:
            raise ValueError('Инвентарный номер уже занят.') from exc

    def record(self, tag, text):
        self.db.execute('INSERT INTO events(tag,action) VALUES(?,?)', (tag, text))

    def issue(self, tag, holder):
        holder = holder.strip()
        if not holder:
            raise ValueError('Введите получателя.')
        with self.db:
            result = self.db.execute("UPDATE devices SET holder=? WHERE tag=? AND holder=''",
                                     (holder, tag))
            if not result.rowcount:
                raise ValueError('Устройство не найдено или уже выдано.')
            self.record(tag, 'Выдача: ' + holder)

    def release(self, tag):
        with self.db:
            result = self.db.execute("UPDATE devices SET holder='' WHERE tag=? AND holder<>''",
                                     (tag,))
            if not result.rowcount:
                raise ValueError('Нет активной выдачи.')
            self.record(tag, 'Возврат на склад')

    def rows(self):
        return self.db.execute('SELECT tag,title,place,holder FROM devices ORDER BY tag').fetchall()

    def history(self, tag):
        return self.db.execute('SELECT stamp,action FROM events WHERE tag=? ORDER BY id DESC',
                               (tag,)).fetchall()
