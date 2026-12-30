import os
from html import escape

from PyQt5.QtCore import QDate
from PyQt5.QtGui import QTextDocument
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtWidgets import (
    QAbstractItemView, QFileDialog, QHeaderView,
    QMessageBox, QTableWidgetItem
)

from models.report import get_completed_stays, get_expected_revenue
from models.settings import get_settings
from ui.currency import convert, money, show
from ui.i18n import format_date, tr


class ReportPage:

    def __init__(self, ui):

        self.ui = ui
        self.stays = []
        self.table = self.ui.tblReport

        today = QDate.currentDate()
        self.ui.dateReportStart.setDate(QDate(today.year(), today.month(), 1))
        self.ui.dateReportEnd.setDate(today)

        self.setup_table()

        self.ui.dateReportStart.dateChanged.connect(self.start_changed)
        self.ui.dateReportEnd.dateChanged.connect(self.end_changed)
        self.ui.btnExportPdf.clicked.connect(self.export_pdf)

    def headers(self):

        return [
            tr("No"), tr("Müşteri"), tr("Oda"), tr("Giriş"),
            tr("Çıkış"), tr("Gece"), tr("Gecelik"), tr("Tutar")
        ]

    def setup_table(self):

        self.table.setColumnCount(8)
        self.retranslate()

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)

        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

    def retranslate(self):

        self.table.setHorizontalHeaderLabels(self.headers())

    # Başlangıç bitişi geçerse diğer tarih de ona çekilir
    def start_changed(self, date):

        if date > self.ui.dateReportEnd.date():
            self.ui.dateReportEnd.setDate(date)
        self.load_report()

    def end_changed(self, date):

        if date < self.ui.dateReportStart.date():
            self.ui.dateReportStart.setDate(date)
        self.load_report()

    def period(self):

        return (
            self.ui.dateReportStart.date().toString("yyyy-MM-dd"),
            self.ui.dateReportEnd.date().toString("yyyy-MM-dd")
        )

    # Özet kartlarında ve PDF'te kullanılan değerler
    def summary(self):

        total = sum(convert(s["total"], s["rates"]) for s in self.stays)
        nights = sum(s["nights"] for s in self.stays)

        return [
            (tr("Toplam Gelir"), show(total)),
            (tr("Tamamlanan Konaklama"), str(len(self.stays))),
            (tr("Ortalama Gecelik Gelir"), show(total / nights if nights else 0)),
            (tr("Beklenen Gelir"), money(get_expected_revenue()))
        ]

    def row_values(self, stay):

        return [
            stay["no"],
            stay["customer_name"],
            str(stay["room_number"]),
            format_date(stay["check_in"]),
            format_date(stay["check_out"]),
            str(stay["nights"]),
            money(stay["nightly_price"], stay["rates"]),
            money(stay["total"], stay["rates"])
        ]

    def load_report(self):

        self.stays = get_completed_stays(*self.period())

        labels = (
            self.ui.lblReportTotal, self.ui.lblReportCount,
            self.ui.lblReportAverage, self.ui.lblReportExpected
        )
        for label, (_, value) in zip(labels, self.summary()):
            label.setText(value)

        self.table.setRowCount(len(self.stays))

        for row, stay in enumerate(self.stays):
            for column, value in enumerate(self.row_values(stay)):
                self.table.setItem(row, column, QTableWidgetItem(value))

    def report_html(self):

        def row(tag, values):
            return "<tr>" + "".join(
                f"<{tag}>{escape(str(v))}</{tag}>" for v in values
            ) + "</tr>"

        hotel = escape(get_settings().get("hotel_name", "RESERVO"))
        start, end = (format_date(d) for d in self.period())
        summary = "".join(row("td", item) for item in self.summary())
        rows = "".join(row("td", self.row_values(s)) for s in self.stays)

        return f"""
            <h1 style="color:#059669">{hotel}</h1>
            <h2>{escape(tr("Gelir Raporu"))}</h2>
            <p>{start} - {end}</p>
            <table border="1" cellspacing="0" cellpadding="6">{summary}</table>
            <br>
            <table border="1" cellspacing="0" cellpadding="5" width="100%">
                <thead>{row("th", self.headers())}</thead>
                {rows}
            </table>
            <p style="color:#64748B">{escape(tr("Oluşturma tarihi"))}:
            {QDate.currentDate().toString("dd.MM.yyyy")}</p>
        """

    def export_pdf(self):

        # Ekran açıkken değişen kayıtlar da rapora girsin
        self.load_report()

        start, end = self.period()
        path, _ = QFileDialog.getSaveFileName(
            self.ui, tr("PDF Olarak Kaydet"),
            os.path.join(
                os.path.expanduser("~"), f"gelir_raporu_{start}_{end}.pdf"
            ),
            "PDF (*.pdf)"
        )

        if not path:
            return

        if not path.lower().endswith(".pdf"):
            path += ".pdf"

        # Dosya başka programda açıksa veya klasöre yazılamıyorsa uyar
        try:
            with open(path, "ab"):
                pass
        except OSError as error:
            QMessageBox.warning(
                self.ui, tr("Hata"), f"{tr('PDF kaydedilemedi.')}\n{error}"
            )
            return

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setPageSize(QPrinter.A4)
        printer.setOutputFileName(path)

        document = QTextDocument()
        document.setHtml(self.report_html())
        document.print_(printer)

        QMessageBox.information(
            self.ui, tr("Başarılı"), f"{tr('Rapor kaydedildi:')}\n{path}"
        )
