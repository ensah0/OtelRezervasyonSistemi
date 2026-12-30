from PyQt5.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QHeaderView, QLabel,
    QMessageBox, QTableWidget, QTableWidgetItem, QVBoxLayout
)

from models.migration import KNOWN, get_pending, resolve
from ui.i18n import format_date, tr


# Durumu belirsiz eski kayıtları yöneticiye sorar
def review_pending(window, settings_page, on_change):
    pending = get_pending()

    if not pending or settings_page.role() != "Admin":
        return

    dialog = QDialog(window)
    dialog.setWindowTitle(tr("Eski Kayıtları Onaylayın"))
    dialog.resize(780, 420)
    layout = QVBoxLayout(dialog)
    note = QLabel(tr(
        "Bu kayıtların durumu kesin değil. Doğru durumu seçin; "
        "emin olmadıklarınızı sonraya bırakın."
    ))
    note.setWordWrap(True)
    layout.addWidget(note)

    table = QTableWidget(len(pending), 6)
    table.setHorizontalHeaderLabels([tr(t) for t in (
        "Müşteri", "Oda", "Giriş", "Çıkış", "Eski Durum", "Yeni Durum"
    )])
    table.setEditTriggers(QTableWidget.NoEditTriggers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    combos = []

    for row, r in enumerate(pending):
        values = (
            r.get("customer_name", ""), r.get("room_number", ""),
            format_date(r.get("check_in", "")),
            format_date(r.get("check_out", "")),
            r.get("legacy_status", r.get("status", ""))
        )
        for column, value in enumerate(values):
            table.setItem(row, column, QTableWidgetItem(str(value)))
        combo = QComboBox()
        combo.addItem(tr("Sonra karar ver"), None)
        for status in KNOWN:
            combo.addItem(tr(status), status)
        table.setCellWidget(row, 5, combo)
        combos.append((str(r["_id"]), combo))

    layout.addWidget(table)
    buttons = QDialogButtonBox()
    buttons.addButton(tr("Kaydet"), QDialogButtonBox.AcceptRole)
    buttons.addButton(tr("Sonra"), QDialogButtonBox.RejectRole)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)

    if dialog.exec_() != QDialog.Accepted:
        return

    errors = []
    for reservation_id, combo in combos:
        if combo.currentData():
            ok, message = resolve(reservation_id, combo.currentData())
            if not ok:
                errors.append(f"{reservation_id[-6:].upper()}: {tr(message)}")

    on_change()
    if errors:
        QMessageBox.warning(window, tr("Uyarı"), "\n".join(errors))
