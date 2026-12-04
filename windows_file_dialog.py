import os

from PySide6.QtCore import QIdentityProxyModel, Qt
from PySide6.QtWidgets import QFileDialog, QFileSystemModel


class DirectorySelectionModel(QIdentityProxyModel):
    def flags(self, index):
        flags = super().flags(index)
        if index.isValid() and not self.sourceModel().isDir(self.mapToSource(index)):
            flags &= ~(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        return flags


class WindowsFileDialog(QFileDialog):
    def __init__(self, parent, title, start_path, file_mode):
        super().__init__(parent)
        self.setOption(QFileDialog.Option.DontUseNativeDialog)
        self.setWindowTitle(title)
        self.setFileMode(file_mode)

        if file_mode == QFileDialog.FileMode.Directory:
            self.setOption(QFileDialog.Option.ShowDirsOnly, False)
            self.setLabelText(QFileDialog.DialogLabel.Accept, "Select ROOT folder")
            self.setProxyModel(DirectorySelectionModel(self))
        else:
            self.setNameFilter("Metadata files (*.csv *.xlsx)")
            self.findChild(QFileSystemModel).setNameFilterDisables(True)

        if os.path.isdir(start_path):
            self.setDirectory(start_path)
        else:
            directory, filename = os.path.split(start_path)
            self.setDirectory(directory)
            self.selectFile(filename)

    def accept(self):
        paths = self.selectedFiles()
        if self.fileMode() == QFileDialog.FileMode.ExistingFile:
            if paths and os.path.isfile(paths[0]) and not paths[0].lower().endswith((".csv", ".xlsx")):
                self.setLabelText(QFileDialog.DialogLabel.FileName, "Choose a .csv or .xlsx file:")
                return
        elif paths and not os.path.isdir(paths[0]):
            self.setLabelText(QFileDialog.DialogLabel.FileName, "Choose a folder:")
            return
        super().accept()


def select_windows_path(parent, title, start_path, file_mode):
    dialog = WindowsFileDialog(parent, title, start_path, file_mode)
    try:
        return dialog.selectedFiles()[0] if dialog.exec() else ""
    finally:
        dialog.deleteLater()
