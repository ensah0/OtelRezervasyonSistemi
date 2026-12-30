from PyQt5.QtWidgets import (
    QHeaderView,
    QTableWidgetItem,
    QMessageBox,
    QAbstractItemView
)

from models.customer import (
    add_customer,
    check_customer,
    get_all_customers,
    update_customer,
    delete_customer
)
from ui.i18n import fold, tr


class CustomerPage:

    def __init__(self, ui):

        self.ui = ui
        self.selected_identity_number = None

        self.table = self.ui.tblCustomers

        self.setup_table()
        self.connect_buttons()
        self.load_customers()

    # Tablo ayarları
    def setup_table(self):

        self.table.setColumnCount(6)

        self.retranslate()

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.itemSelectionChanged.connect(
            self.select_customer
        )

    # Sütun başlıklarını etkin dilde yaz
    def retranslate(self):

        self.table.setHorizontalHeaderLabels([
            tr("Müşteri No"),
            tr("Ad Soyad"),
            tr("Telefon"),
            tr("E-Posta"),
            tr("TC Kimlik No"),
            tr("Kayıt Tarihi")
        ])

    # Buton bağlantıları
    def connect_buttons(self):

        self.ui.btnAddCustomer.clicked.connect(
            self.add
        )

        self.ui.btnUpdateCustomer.clicked.connect(
            self.update
        )

        self.ui.btnDeleteCustomer.clicked.connect(
            self.delete
        )

        self.ui.btnClearCustomer.clicked.connect(
            self.clear_form
        )

        self.ui.txtSearchCustomer.textChanged.connect(
            self.search
        )

    # Müşterileri tabloya yükle
    def load_customers(self):

        # Arama kutusu doluysa süzgeç korunur
        self.search(self.ui.txtSearchCustomer.text())

    # Verilen müşterileri tabloya yaz
    def fill_table(self, customers):

        self.table.setRowCount(0)

        for customer in customers:

            row = self.table.rowCount()
            self.table.insertRow(row)

            created_at = customer.get("created_at")

            if created_at:
                created_at = created_at.strftime("%d.%m.%Y")
            else:
                created_at = "-"

            values = [
                customer.get("customer_no", "-"),
                customer.get("full_name", ""),
                customer.get("phone", ""),
                customer.get("email", ""),
                customer.get("identity_number", ""),
                created_at
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                self.table.setItem(
                    row,
                    column,
                    item
                )

    # Bilgilerde sorun varsa uyarı göster
    def show_problem(self, full_name, phone, email, identity, old_identity=None):

        problem = check_customer(
            full_name, phone, email, identity,
            check_identity=identity != old_identity
        )

        if problem:
            QMessageBox.warning(self.ui, tr("Eksik Bilgi"), tr(problem))

        return problem is not None

    # Yeni müşteri ekle
    def add(self):

        full_name = self.ui.txtCustomerFullName.text().strip()
        phone = self.ui.txtCustomerPhone.text().strip()
        email = self.ui.txtCustomerEmail.text().strip()
        identity_number = self.ui.txtCustomerIdentity.text().strip()
        address = self.ui.txtCustomerAddress.toPlainText().strip()

        if self.show_problem(full_name, phone, email, identity_number):
            return

        result = add_customer(
            full_name,
            phone,
            email,
            identity_number,
            address
        )

        if result:

            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr("Müşteri başarıyla eklendi.")
            )

            self.load_customers()
            self.clear_form()

        else:

            QMessageBox.warning(
                self.ui,
                tr("Hata"),
                tr("Bu TC kimlik numarası zaten kayıtlı.")
            )

    # Tablodan müşteri seç
    def select_customer(self):

        row = self.table.currentRow()

        if row < 0 or not self.table.selectedItems():
            return

        self.selected_identity_number = (
            self.table.item(row, 4).text()
        )

        self.ui.txtCustomerFullName.setText(
            self.table.item(row, 1).text()
        )

        self.ui.txtCustomerPhone.setText(
            self.table.item(row, 2).text()
        )

        self.ui.txtCustomerEmail.setText(
            self.table.item(row, 3).text()
        )

        self.ui.txtCustomerIdentity.setText(
            self.selected_identity_number
        )

        # Adres bilgisini MongoDB'den al
        customer = next(
            (
                c for c in get_all_customers()
                if c.get("identity_number") == self.selected_identity_number
            ),
            None
        )

        if customer:
            self.ui.txtCustomerAddress.setPlainText(
                customer.get("address", "")
            )

    # Müşteri güncelle
    def update(self):

        if not self.selected_identity_number:

            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Önce tablodan bir müşteri seçin.")
            )

            return

        full_name = self.ui.txtCustomerFullName.text().strip()
        phone = self.ui.txtCustomerPhone.text().strip()
        email = self.ui.txtCustomerEmail.text().strip()
        identity_number = self.ui.txtCustomerIdentity.text().strip()
        address = self.ui.txtCustomerAddress.toPlainText().strip()

        # Eski kayıtlardaki TC numarası değişmedikçe yeniden denetlenmez
        if self.show_problem(
            full_name, phone, email,
            identity_number, self.selected_identity_number
        ):
            return

        result = update_customer(
            self.selected_identity_number,
            full_name,
            phone,
            email,
            address,
            identity_number
        )

        if result:

            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr("Müşteri bilgileri güncellendi.")
            )

            self.load_customers()
            self.clear_form()

        else:

            QMessageBox.warning(
                self.ui,
                tr("Hata"),
                tr("Bu TC kimlik numarası zaten kayıtlı.")
            )

    # Müşteri sil
    def delete(self):

        if not self.selected_identity_number:

            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Önce silinecek müşteriyi seçin.")
            )

            return

        answer = QMessageBox.question(
            self.ui,
            tr("Müşteri Sil"),
            tr("Seçili müşteriyi silmek istediğinize emin misiniz?"),
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            result = delete_customer(
                self.selected_identity_number
            )

            if result:

                self.load_customers()
                self.clear_form()

                QMessageBox.information(
                    self.ui,
                    tr("Başarılı"),
                    tr("Müşteri silindi.")
                )

            else:
                QMessageBox.warning(
                    self.ui,
                    tr("Silinemedi"),
                    tr("Bu müşterinin süren veya gelecek rezervasyonu var.")
                )

    # Müşteri arama
    def search(self, text):

        text = fold(text)

        self.fill_table([
            customer for customer in get_all_customers()
            if text in fold(" ".join([
                str(customer.get("customer_no", "")),
                str(customer.get("full_name", "")),
                str(customer.get("phone", "")),
                str(customer.get("identity_number", ""))
            ]))
        ])

    # Formu temizle
    def clear_form(self):

        self.ui.txtCustomerFullName.clear()
        self.ui.txtCustomerPhone.clear()
        self.ui.txtCustomerEmail.clear()
        self.ui.txtCustomerIdentity.clear()
        self.ui.txtCustomerAddress.clear()

        self.selected_identity_number = None

        self.table.clearSelection()
