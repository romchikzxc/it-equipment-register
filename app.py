import sqlite3
import sys
from pathlib import Path
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QInputDialog, QMessageBox, QGridLayout, QComboBox)
from model import Store

STYLE = """
QWidget{font: 15px 'DejaVu Sans'; color:#1e364b; background:#f4f7fa}
QLabel{padding:7px} QLabel#title{font-size:22px;font-weight:bold;color:#173c60}
QTableWidget,QLineEdit,QComboBox{background:white;border:1px solid #b3c4cf;padding:8px}
QHeaderView::section{background:#d4e5ee;padding:8px;border:0}
QPushButton{background:#12675e;color:white;border:0;border-radius:5px;padding:12px}
QPushButton:hover{background:#214863}
"""

class Window(QWidget):
    def __init__(self, db):
        super().__init__()
        self.store = db
        self.setWindowTitle('Инвентарь')
        self.resize(920, 502)
        col = QVBoxLayout(self)
        col.addWidget(QLabel('РЕЕСТР ТЕХНИКИ     /     ИТ-ОТДЕЛ', objectName='title'))
        self.query = QLineEdit(placeholderText='Поиск по номеру, названию, месту или получателю')
        col.addWidget(self.query)
        self.grid = QTableWidget(0, 5)
        self.grid.setHorizontalHeaderLabels(['Номер','Устройство','Хранение','Состояние','Получатель'])
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.grid.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.grid.setSelectionMode(QAbstractItemView.SingleSelection)
        self.grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.grid.verticalHeader().hide()
        col.addWidget(self.grid)
        self.summary = QLabel()
        col.addWidget(self.summary)
        row = QHBoxLayout()
        col.addLayout(row)
        for name, action in [('Добавить',self.add),('Выдать',self.issue),
                             ('Вернуть',self.release),('Журнал',self.history)]:
            btn = QPushButton(name)
            btn.clicked.connect(lambda _, f=action: self.run(f))
            row.addWidget(btn)
        self.query.textChanged.connect(self.refresh)
        self.refresh()

    def refresh(self):
        term = self.query.text().strip().casefold()
        rows = [r for r in self.store.rows() if term in ' '.join(r).casefold()]
        self.grid.setRowCount(0)
        self.grid.setRowCount(len(rows))
        for i,(tag,title,place,holder) in enumerate(rows):
            for j,val in enumerate([tag,title,place,'Выдано' if holder else 'На складе',holder or '—']):
                self.grid.setItem(i,j,QTableWidgetItem(val))
        count = sum(bool(x[3]) for x in rows)
        self.summary.setText(f'Найдено: {len(rows)}      На складе: {len(rows)-count}      Выдано: {count}')

    def selected(self):
        i = self.grid.currentRow()
        if i < 0:
            raise ValueError('Выберите строку в реестре.')
        return self.grid.item(i,0).text()

    def run(self, action):
        try:
            action()
            self.refresh()
        except (ValueError, sqlite3.Error) as exc:
            QMessageBox.warning(self, 'Проверка', str(exc))

    def add(self):
        answers = []
        for label in ['Инвентарный номер','Название устройства','Место хранения']:
            text, ok = QInputDialog.getText(self, 'Новая карточка', label)
            if not ok:
                return
            answers.append(text)
        self.store.register(*answers)
        self.query.clear()

    def issue(self):
        tag = self.selected()
        name, ok = QInputDialog.getText(self, tag, 'Получатель или код подразделения')
        if ok:
            self.store.issue(tag, name)

    def release(self):
        self.store.release(self.selected())

    def history(self):
        tag = self.selected()
        data = self.store.history(tag)
        QMessageBox.information(self, tag, '\n'.join(t+'   '+s for t,s in data))


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Window(Store(str(Path(__file__).with_name('local.sqlite3'))))
    window.show()
    sys.exit(app.exec_())
