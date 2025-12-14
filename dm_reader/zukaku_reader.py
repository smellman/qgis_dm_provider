from typing import List, Tuple
from dm_reader.reader import DMReader
from qgis.core import (
    QgsVectorLayer,
    QgsField,
    QgsPointXY,
    QgsFeature,
    QgsGeometry,
)
from PyQt5.QtCore import QVariant


class ZukakuReader(DMReader):
    """
    図郭Readerクラス

    sample:
    M 3377-135                      500                               010
     129192  27767 129502  28102  0   666   1410  1 129502  27767 129192  28102

    0000000000                                                            000
                                               0   0   0   0   0   0   0   0
    """

    def __init__(self):
        # 図郭ヘッダ部分
        self.sheet_id: str | None = None
        self.sheet_name: str | None = None
        self.map_level: str | None = None
        self.title: str | None = None
        self.revision: str | None = None
        self.version_flag: str | None = None
        self.spare_flag: str | None = None
        self.spare: str | None = None
        # 図郭ボディ部分
        self.polygon_points: List[Tuple[int, int]] = []
        self.element_count: int = 0
        self.record_count: int = 0
        self.other_count: int = 0
        self.line_count: int = 0

    def read_head(self, line: str) -> None:
        """
        図郭レコード(a)（レコードタイプ M）の 1 行を
        「バイト位置」で固定長パースする。

        仕様（バイト数）:
            A2 : レコードタイプ          [0:2]
            A8 : 図郭識別番号            [2:10]
            A20: 図郭名称                [10:30]
            I5 : 地図情報レベル          [30:35]
            A30: タイトル名              [35:65]
            I2 : 修正回数                [65:67]
            I1 : バージョン番号          [67:68]
            I1 : 空き領域区分            [68:69]
            15X: 空き領域                [69:84]
        """
        print(f"ZukakuReader reading head: {line.strip()}")
        self.sheet_id = line[2:10].strip()
        self.sheet_name = line[10:30].strip()
        self.map_level = line[30:35].strip()
        self.title = line[35:65].strip()
        self.revision = line[65:67].strip()
        self.version_flag = line[67:68].strip()
        self.spare_flag = line[68:69].strip()
        self.spare = line[69:84].strip()
        self.line_count += 1

    def read_body(self, line: str) -> str:
        print(f"ZukakuReader reading body: {line.strip()}")
        if self.line_count == 1:
            splits = line.strip().split()
            if len(splits) == 11:
                x1 = int(splits[0])
                y1 = int(splits[1])
                x2 = int(splits[7])
                y2 = int(splits[8])
                x3 = int(splits[2])
                y3 = int(splits[3])
                x4 = int(splits[9])
                y4 = int(splits[10])
                self.polygon_points.append((x1, y1))
                self.polygon_points.append((x2, y2))
                self.polygon_points.append((x3, y3))
                self.polygon_points.append((x4, y4))
                self.element_count = int(splits[4])
                self.record_count = int(splits[5])
                self.other_count = int(splits[6])
            elif len(splits) == 12:
                # 最後の数字で場合分け
                last = int(splits[-1])
                if last == 1:
                    x1 = int(splits[0])
                    y1 = int(splits[1])
                    x2 = int(splits[7])
                    y2 = int(splits[8])
                    x3 = int(splits[2])
                    y3 = int(splits[3])
                    x4 = int(splits[9])
                    y4 = int(splits[10])
                    self.polygon_points.append((x1, y1))
                    self.polygon_points.append((x2, y2))
                    self.polygon_points.append((x3, y3))
                    self.polygon_points.append((x4, y4))
                else:
                    # 例外？パターン
                    x1 = int(splits[0])
                    y1 = int(splits[1])
                    x2 = int(splits[8])
                    y2 = int(splits[9])
                    x3 = int(splits[2])
                    y3 = int(splits[3])
                    x4 = int(splits[10])
                    y4 = int(splits[11])
                    self.polygon_points.append((x1, y1))
                    self.polygon_points.append((x2, y2))
                    self.polygon_points.append((x3, y3))
                    self.polygon_points.append((x4, y4))
        self.line_count += 1

    def output(self, crs: str) -> QgsVectorLayer:
        vl = QgsVectorLayer(f"Polygon?crs={crs}", "Zukaku", "memory")
        pr = vl.dataProvider()
        fields = vl.fields()
        fields.append(QgsField("sheet_id", QVariant.String))
        fields.append(QgsField("sheet_name", QVariant.String))
        fields.append(QgsField("map_level", QVariant.String))
        fields.append(QgsField("title", QVariant.String))
        pr.addAttributes(fields)
        vl.updateFields()
        # polygon_points からポリゴンを作成してフィーチャ追加
        if len(self.polygon_points) >= 4:
            ring = []
            for x, y in self.polygon_points:
                ring.append(QgsPointXY(y, x))
            # 閉ループにする
            ring.append(
                QgsPointXY(self.polygon_points[0][1], self.polygon_points[0][0])
            )
            f = QgsFeature(vl.fields())
            f.setGeometry(QgsGeometry.fromPolygonXY([ring]))
            f.setAttribute("sheet_id", self.sheet_id)
            f.setAttribute("sheet_name", self.sheet_name)
            f.setAttribute("map_level", self.map_level)
            f.setAttribute("title", self.title)
            pr.addFeature(f)
        return vl
