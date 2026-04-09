import sys
import psutil
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QHBoxLayout, QWidget
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

class SubstrateOverlay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        screen = QApplication.primaryScreen().geometry()
        w, h = 850, 45
        x = (screen.width() - w) // 2
        y = screen.height() - h - 60
        self.setGeometry(x, y, w, h)

        cw = QWidget(self)
        cw.setStyleSheet("""
            background-color: rgba(11, 17, 32, 0.85);
            border: 1px solid #38bdf8;
            border-radius: 4px;
        """)
        self.setCentralWidget(cw)

        layout = QHBoxLayout(cw)
        layout.setContentsMargins(20, 0, 20, 0)

        font = QFont("JetBrains Mono", 11, QFont.Weight.Bold)

        self.lbl_cpu = QLabel("CPU: 0%")
        self.lbl_ram = QLabel("RAM: 0%")
        self.lbl_disk = QLabel("DISK: 0%")
        self.lbl_net = QLabel("▼ 0.0 KB/s  ▲ 0.0 KB/s")

        for lbl in [self.lbl_cpu, self.lbl_ram, self.lbl_disk, self.lbl_net]:
            lbl.setFont(font)
            lbl.setStyleSheet("color: #06b6d4; border: none; background: transparent;")
            layout.addWidget(lbl, alignment=Qt.AlignmentFlag.AlignCenter)

        self.net_io_start = psutil.net_io_counters()

        # Real-time metrics loop
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_metrics)
        self.timer.start(1000)

        # EPHEMERAL CLICK-OFF DAEMON
        self.grace_ticks = 3  # Gives the OS 1.5 seconds to establish initial focus
        self.focus_timer = QTimer()
        self.focus_timer.timeout.connect(self.enforce_click_off)
        self.focus_timer.start(500)

    def update_metrics(self):
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent

            net_io_now = psutil.net_io_counters()
            dl = (net_io_now.bytes_recv - self.net_io_start.bytes_recv) / 1024
            ul = (net_io_now.bytes_sent - self.net_io_start.bytes_sent) / 1024
            self.net_io_start = net_io_now

            self.lbl_cpu.setText(f"CPU: {cpu}%")
            self.lbl_ram.setText(f"RAM: {ram}%")
            self.lbl_disk.setText(f"DISK: {disk}%")
            self.lbl_net.setText(f"▼ {dl:.1f} KB/s  ▲ {ul:.1f} KB/s")
        except Exception:
            pass

    def enforce_click_off(self):
        if self.grace_ticks > 0:
            self.grace_ticks -= 1
            return
        # If Kubuntu reports this is no longer the active window, self-terminate
        if not self.isActiveWindow():
            self.close()

    # Manual backup kill-switch
    def mousePressEvent(self, event):
        self.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = SubstrateOverlay()
    w.show()
    w.activateWindow()
    w.raise_()
    sys.exit(app.exec())
