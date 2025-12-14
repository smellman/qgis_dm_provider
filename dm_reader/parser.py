from dm_reader.zukaku_reader import ZukakuReader
from dm_reader.reader import DMReader
from qgis.core import QgsProject


def parser(dm_file: str, crs: str, project: QgsProject) -> None:
    current_reader: DMReader | None = None
    with open(dm_file, "r", encoding="cp932") as f:
        for line in f:
            # 行末の改行を除き、足りなければスペースでパディング
            b = line.rstrip("\r\n").ljust(84, " ")
            if line.startswith("M "):
                zukaku = ZukakuReader()
                current_reader = zukaku
                zukaku.read_head(b)
            elif line.startswith("I "):
                if current_reader is not None:
                    vl = current_reader.output(crs)
                    project.addMapLayer(vl)
                current_reader = None
            elif line.startswith("H "):
                if current_reader is not None:
                    vl = current_reader.output(crs)
                    project.addMapLayer(vl)
                current_reader = None
            elif line.startswith("E"):
                if current_reader is not None:
                    vl = current_reader.output(crs)
                    project.addMapLayer(vl)
                current_reader = None
            else:
                if current_reader is not None:
                    current_reader.read_body(b)
