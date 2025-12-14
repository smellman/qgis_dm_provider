from qgis.PyQt.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QComboBox,
    QMessageBox,
)
from qgis.core import QgsCoordinateReferenceSystem


class DmOpenDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DMファイルを開く")
        self.resize(520, 120)

        # --- file row
        file_row = QHBoxLayout()
        file_row.addWidget(QLabel("DMファイル:"))
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("DMファイルを選択してください")
        file_row.addWidget(self.path_edit)

        self.browse_btn = QPushButton("参照…")
        self.browse_btn.clicked.connect(self._browse)
        file_row.addWidget(self.browse_btn)

        # --- epsg row
        epsg_row = QHBoxLayout()
        epsg_row.addWidget(QLabel("EPSG:"))
        self.epsg_combo = QComboBox()
        self.epsg_combo.setEditable(True)
        self.epsg_combo.setInsertPolicy(QComboBox.NoInsert)

        # よく使う（必要に応じて追加）
        for epsg in ["6677", "6678", "6679", "4326", "3857"]:
            self.epsg_combo.addItem(epsg)
        self.epsg_combo.setCurrentText("6677")
        epsg_row.addWidget(self.epsg_combo, 1)

        # --- buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.open_btn = QPushButton("開く")
        self.open_btn.clicked.connect(self._accept)
        btn_row.addWidget(self.open_btn)

        cancel_btn = QPushButton("キャンセル")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        # --- layout
        layout = QVBoxLayout()
        layout.addLayout(file_row)
        layout.addLayout(epsg_row)
        layout.addLayout(btn_row)
        self.setLayout(layout)

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "DMファイルを選択", "", "DM files (*.*)"
        )
        if path:
            self.path_edit.setText(path)

    def _accept(self):
        path = self.path_edit.text().strip()
        epsg_text = self.epsg_combo.currentText().strip().replace("EPSG:", "")

        if not path:
            QMessageBox.warning(self, "入力不足", "DMファイルを選択してください。")
            return

        if not epsg_text.isdigit():
            QMessageBox.warning(
                self, "入力エラー", "EPSGコードは数値で入力してください。"
            )
            return

        crs = QgsCoordinateReferenceSystem.fromEpsgId(int(epsg_text))
        if not crs.isValid():
            QMessageBox.warning(
                self, "入力エラー", "有効なEPSGコードを入力してください。"
            )
            return

        self._path = path
        self._epsg = int(epsg_text)
        self.accept()

    def values(self):
        """Dialog accept後に呼ぶ想定"""
        return self._path, self._epsg
