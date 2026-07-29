import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl   # ✅ Import nécessaire

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Deux Google indépendants")

        # Layout horizontal
        central_widget = QWidget()
        layout = QHBoxLayout(central_widget)

        # Vue gauche
        view_left = QWebEngineView()
        view_left.load(QUrl("https://www.google.com"))   # ✅ QUrl au lieu de str

        # Vue droite
        view_right = QWebEngineView()
        view_right.load(QUrl("https://www.google.com"))  # ✅ QUrl au lieu de str

        # Ajouter les deux vues au layout
        layout.addWidget(view_left)
        layout.addWidget(view_right)

        self.setCentralWidget(central_widget)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
