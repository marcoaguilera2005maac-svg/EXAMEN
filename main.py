import sys
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.uic import loadUi

class HiloLlenado(QThread):
    actualizar = pyqtSignal(int) 
    terminado = pyqtSignal()

    def __init__(self, capacidad, velocidad=20):
        super().__init__()
        self.capacidad = capacidad
        self.velocidad = velocidad
        self.corriendo = True

    def run(self):
        import time
        litros = 0
        while litros < self.capacidad and self.corriendo:
            time.sleep(1)
            litros = min(litros + self.velocidad, self.capacidad)
            self.actualizar.emit(litros)
        if self.corriendo:
            self.terminado.emit()

    def detener(self):
        self.corriendo = False

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loadUi("main.ui", self)
        self.hilo = None
        self.btnIniciar.clicked.connect(self.iniciar_detener)

    def iniciar_detener(self):
        if self.hilo and self.hilo.isRunning():
            # Detener
            self.hilo.detener()
            self.hilo.wait()
            self.btnIniciar.setText("Iniciar")
            return
        try:
            capacidad = int(self.txtCapacidadGalon.text())
            litros_llenar = int(self.txtLitrosLlenar.text())
        except ValueError:
            self.lblEstado.setText("Ingresa valores válidos")
            return

        if litros_llenar > capacidad:
            self.lblEstado.setText("Litros > capacidad")
            return
        
        self.progressBar.setMaximum(capacidad)
        self.progressBar.setValue(0)
        self.lblEstado.setText("Llenando...")
        self.btnIniciar.setText("Detener")

        # Iniciar hilo
        self.hilo = HiloLlenado(capacidad=litros_llenar, velocidad=20)
        self.hilo.actualizar.connect(self.actualizar_ui)
        self.hilo.terminado.connect(self.llenado_completo)
        self.hilo.start()

    def actualizar_ui(self, litros):
        self.progressBar.setValue(litros)
        self.lblEstado.setText(f"Llenado: {litros} L")

    def llenado_completo(self):
        self.lblEstado.setText("¡Llenado completo!")
        self.btnIniciar.setText("Iniciar")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())