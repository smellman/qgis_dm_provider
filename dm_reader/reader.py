import abc
from qgis.core import QgsVectorLayer


class DMReader(abc.ABC):
    @abc.abstractmethod
    def read_head(self, line: str) -> None:
        pass

    @abc.abstractmethod
    def read_body(self, line: str) -> None:
        pass

    @abc.abstractmethod
    def output(self, crs: str) -> QgsVectorLayer:
        pass
