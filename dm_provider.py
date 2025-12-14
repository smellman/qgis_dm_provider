from qgis.core import QgsProject
from qgis.gui import QgisInterface
from qgis.PyQt.QtWidgets import QAction
from typing import List, Optional
from .ui.dm_open_dialog import DmOpenDialog
from .dm_reader.parser import parser


class DMProvider:
    """QGIS 公共測量成果(DM) プロバイダ"""

    def __init__(self, iface: QgisInterface):
        """コンストラクタ"""
        self.iface = iface
        self.name = "DMProvider"
        self.description = "QGIS 公共測量成果(DM) プロバイダ"
        self.actions: List[QAction] = []  # type: ignore

        self.toolbar = self.iface.addToolBar("DM")
        self.toolbar.setObjectName("DMProviderToolbar")

        self.dm_open_dialog: Optional[DmOpenDialog] = None

    def initGui(self) -> None:
        """QGIS GUI 初期化"""
        open_dm_action = QAction("DMファイルを開く", self.iface.mainWindow())
        open_dm_action.triggered.connect(self.open_dm_dialog)
        self.iface.addPluginToMenu("&DMProvider", open_dm_action)
        self.toolbar.addAction(open_dm_action)
        self.actions.append(open_dm_action)

    def open_dm_dialog(self) -> None:
        """DMファイルを開くダイアログを表示"""
        if self.dm_open_dialog is None:
            self.dm_open_dialog = DmOpenDialog(self.iface.mainWindow())
        self.dm_open_dialog.show()
        self.dm_open_dialog.raise_()
        self.dm_open_dialog.activateWindow()
        if self.dm_open_dialog.exec_():
            path, epsg = self.dm_open_dialog.values()
            crs_authid = f"EPSG:{epsg}"
            project = QgsProject.instance()
            parser(path, crs_authid, project)

    def unload(self) -> None:
        self.clearActions()

    def clearActions(self) -> None:
        """Clear all actions from the toolbar."""
        for action in self.actions:
            self.iface.removeToolBarIcon(action)
        self.actions = []
