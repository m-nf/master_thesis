# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form_setup_window.ui'
##
## Created by: Qt User Interface Compiler version 6.9.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPushButton, QRadioButton, QSizePolicy, QSpacerItem,
    QStackedWidget, QVBoxLayout, QWidget)
import gui.resources_rc as resources_rc

class Ui_FormSetupWindow(object):
    def setupUi(self, FormSetupWindow):
        if not FormSetupWindow.objectName():
            FormSetupWindow.setObjectName(u"FormSetupWindow")
        FormSetupWindow.resize(833, 400)
        FormSetupWindow.setMinimumSize(QSize(833, 400))
        FormSetupWindow.setMaximumSize(QSize(833, 400))
        font = QFont()
        font.setPointSize(10)
        FormSetupWindow.setFont(font)
        icon = QIcon()
        icon.addFile(u":/logo_candles.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        FormSetupWindow.setWindowIcon(icon)
        FormSetupWindow.setIconSize(QSize(50, 30))
        self.central_widget = QWidget(FormSetupWindow)
        self.central_widget.setObjectName(u"central_widget")
        self.central_widget.setStyleSheet(u"background-color: rgb(255, 255, 255);")
        self.central_widget_vlayout = QVBoxLayout(self.central_widget)
        self.central_widget_vlayout.setSpacing(15)
        self.central_widget_vlayout.setObjectName(u"central_widget_vlayout")
        self.central_widget_vlayout.setContentsMargins(25, 20, 25, 20)
        self.rad_button_hlayout = QHBoxLayout()
        self.rad_button_hlayout.setObjectName(u"rad_button_hlayout")
        self.lm_rad_button = QRadioButton(self.central_widget)
        self.lm_rad_button.setObjectName(u"lm_rad_button")
        self.lm_rad_button.setMinimumSize(QSize(0, 25))
        self.lm_rad_button.setMaximumSize(QSize(16777215, 25))
        font1 = QFont()
        font1.setPointSize(10)
        font1.setWeight(QFont.Weight.DemiBold)
        self.lm_rad_button.setFont(font1)
        self.lm_rad_button.setChecked(True)

        self.rad_button_hlayout.addWidget(self.lm_rad_button)

        self.rm_rad_button = QRadioButton(self.central_widget)
        self.rm_rad_button.setObjectName(u"rm_rad_button")
        self.rm_rad_button.setMinimumSize(QSize(0, 25))
        self.rm_rad_button.setMaximumSize(QSize(16777215, 25))
        self.rm_rad_button.setFont(font1)

        self.rad_button_hlayout.addWidget(self.rm_rad_button)


        self.central_widget_vlayout.addLayout(self.rad_button_hlayout)

        self.line = QFrame(self.central_widget)
        self.line.setObjectName(u"line")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.line.sizePolicy().hasHeightForWidth())
        self.line.setSizePolicy(sizePolicy)
        self.line.setMinimumSize(QSize(120, 5))
        self.line.setMaximumSize(QSize(16777215, 5))
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.central_widget_vlayout.addWidget(self.line)

        self.stacked_widget = QStackedWidget(self.central_widget)
        self.stacked_widget.setObjectName(u"stacked_widget")
        self.local_page_widget = QWidget()
        self.local_page_widget.setObjectName(u"local_page_widget")
        self.local_page_grid_layout = QGridLayout(self.local_page_widget)
        self.local_page_grid_layout.setObjectName(u"local_page_grid_layout")
        self.local_page_grid_layout.setHorizontalSpacing(15)
        self.local_page_grid_layout.setVerticalSpacing(10)
        self.local_page_grid_layout.setContentsMargins(0, 5, 0, 0)
        self.lm_browse_data_button = QPushButton(self.local_page_widget)
        self.lm_browse_data_button.setObjectName(u"lm_browse_data_button")
        self.lm_browse_data_button.setMinimumSize(QSize(0, 25))
        self.lm_browse_data_button.setMaximumSize(QSize(16777215, 25))
        self.lm_browse_data_button.setFont(font)

        self.local_page_grid_layout.addWidget(self.lm_browse_data_button, 3, 2, 1, 1)

        self.label_4 = QLabel(self.local_page_widget)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setMinimumSize(QSize(0, 25))
        self.label_4.setMaximumSize(QSize(16777215, 25))
        self.label_4.setFont(font1)

        self.local_page_grid_layout.addWidget(self.label_4, 3, 0, 1, 1)

        self.lm_browse_db_button = QPushButton(self.local_page_widget)
        self.lm_browse_db_button.setObjectName(u"lm_browse_db_button")
        self.lm_browse_db_button.setMinimumSize(QSize(0, 25))
        self.lm_browse_db_button.setMaximumSize(QSize(16777215, 25))
        self.lm_browse_db_button.setFont(font)

        self.local_page_grid_layout.addWidget(self.lm_browse_db_button, 2, 2, 1, 1)

        self.lm_port_line_edit = QLineEdit(self.local_page_widget)
        self.lm_port_line_edit.setObjectName(u"lm_port_line_edit")
        self.lm_port_line_edit.setMinimumSize(QSize(0, 25))
        self.lm_port_line_edit.setMaximumSize(QSize(16777215, 25))
        self.lm_port_line_edit.setFont(font)

        self.local_page_grid_layout.addWidget(self.lm_port_line_edit, 1, 1, 1, 2)

        self.lm_host_line_edit = QLineEdit(self.local_page_widget)
        self.lm_host_line_edit.setObjectName(u"lm_host_line_edit")
        self.lm_host_line_edit.setEnabled(False)
        self.lm_host_line_edit.setMinimumSize(QSize(0, 25))
        self.lm_host_line_edit.setMaximumSize(QSize(16777215, 25))
        self.lm_host_line_edit.setFont(font)
        self.lm_host_line_edit.setReadOnly(True)

        self.local_page_grid_layout.addWidget(self.lm_host_line_edit, 0, 1, 1, 2)

        self.lm_db_path_line_edit = QLineEdit(self.local_page_widget)
        self.lm_db_path_line_edit.setObjectName(u"lm_db_path_line_edit")
        self.lm_db_path_line_edit.setMinimumSize(QSize(0, 25))
        self.lm_db_path_line_edit.setMaximumSize(QSize(16777215, 25))
        self.lm_db_path_line_edit.setFont(font)

        self.local_page_grid_layout.addWidget(self.lm_db_path_line_edit, 2, 1, 1, 1)

        self.lm_data_path_line_edit = QLineEdit(self.local_page_widget)
        self.lm_data_path_line_edit.setObjectName(u"lm_data_path_line_edit")
        self.lm_data_path_line_edit.setMinimumSize(QSize(0, 25))
        self.lm_data_path_line_edit.setMaximumSize(QSize(16777215, 25))
        self.lm_data_path_line_edit.setFont(font)

        self.local_page_grid_layout.addWidget(self.lm_data_path_line_edit, 3, 1, 1, 1)

        self.label_3 = QLabel(self.local_page_widget)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setMinimumSize(QSize(0, 25))
        self.label_3.setMaximumSize(QSize(16777215, 25))
        self.label_3.setFont(font1)

        self.local_page_grid_layout.addWidget(self.label_3, 2, 0, 1, 1)

        self.label = QLabel(self.local_page_widget)
        self.label.setObjectName(u"label")
        self.label.setMinimumSize(QSize(0, 25))
        self.label.setMaximumSize(QSize(16777215, 25))
        self.label.setFont(font1)

        self.local_page_grid_layout.addWidget(self.label, 0, 0, 1, 1)

        self.label_2 = QLabel(self.local_page_widget)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setMinimumSize(QSize(0, 25))
        self.label_2.setMaximumSize(QSize(16777215, 25))
        self.label_2.setFont(font1)

        self.local_page_grid_layout.addWidget(self.label_2, 1, 0, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.local_page_grid_layout.addItem(self.verticalSpacer, 4, 1, 1, 1)

        self.stacked_widget.addWidget(self.local_page_widget)
        self.remote_page_widget = QWidget()
        self.remote_page_widget.setObjectName(u"remote_page_widget")
        self.remote_page_form_layout = QFormLayout(self.remote_page_widget)
        self.remote_page_form_layout.setObjectName(u"remote_page_form_layout")
        self.remote_page_form_layout.setHorizontalSpacing(15)
        self.remote_page_form_layout.setVerticalSpacing(10)
        self.remote_page_form_layout.setContentsMargins(0, 5, 0, 0)
        self.label_5 = QLabel(self.remote_page_widget)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setMinimumSize(QSize(0, 25))
        self.label_5.setMaximumSize(QSize(16777215, 25))
        self.label_5.setFont(font1)

        self.remote_page_form_layout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.rm_host_line_edit = QLineEdit(self.remote_page_widget)
        self.rm_host_line_edit.setObjectName(u"rm_host_line_edit")
        self.rm_host_line_edit.setMinimumSize(QSize(0, 25))
        self.rm_host_line_edit.setMaximumSize(QSize(16777215, 25))
        self.rm_host_line_edit.setFont(font)

        self.remote_page_form_layout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.rm_host_line_edit)

        self.label_8 = QLabel(self.remote_page_widget)
        self.label_8.setObjectName(u"label_8")
        self.label_8.setMinimumSize(QSize(0, 25))
        self.label_8.setMaximumSize(QSize(16777215, 25))
        self.label_8.setFont(font1)

        self.remote_page_form_layout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_8)

        self.rm_port_line_edit = QLineEdit(self.remote_page_widget)
        self.rm_port_line_edit.setObjectName(u"rm_port_line_edit")
        self.rm_port_line_edit.setMinimumSize(QSize(0, 25))
        self.rm_port_line_edit.setMaximumSize(QSize(16777215, 25))
        self.rm_port_line_edit.setFont(font)

        self.remote_page_form_layout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.rm_port_line_edit)

        self.label_7 = QLabel(self.remote_page_widget)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setMinimumSize(QSize(0, 25))
        self.label_7.setMaximumSize(QSize(16777215, 25))
        self.label_7.setFont(font1)

        self.remote_page_form_layout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_7)

        self.rm_db_path_line_edit = QLineEdit(self.remote_page_widget)
        self.rm_db_path_line_edit.setObjectName(u"rm_db_path_line_edit")
        self.rm_db_path_line_edit.setMinimumSize(QSize(0, 25))
        self.rm_db_path_line_edit.setMaximumSize(QSize(16777215, 25))
        self.rm_db_path_line_edit.setFont(font)

        self.remote_page_form_layout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.rm_db_path_line_edit)

        self.stacked_widget.addWidget(self.remote_page_widget)

        self.central_widget_vlayout.addWidget(self.stacked_widget)

        self.continue_button = QPushButton(self.central_widget)
        self.continue_button.setObjectName(u"continue_button")
        self.continue_button.setMinimumSize(QSize(120, 30))
        self.continue_button.setMaximumSize(QSize(120, 30))
        font2 = QFont()
        font2.setPointSize(11)
        font2.setWeight(QFont.Weight.DemiBold)
        self.continue_button.setFont(font2)

        self.central_widget_vlayout.addWidget(self.continue_button, 0, Qt.AlignmentFlag.AlignRight)

        FormSetupWindow.setCentralWidget(self.central_widget)

        self.retranslateUi(FormSetupWindow)

        self.stacked_widget.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(FormSetupWindow)
    # setupUi

    def retranslateUi(self, FormSetupWindow):
        FormSetupWindow.setWindowTitle(QCoreApplication.translate("FormSetupWindow", u"Backtesting.py", None))
        self.lm_rad_button.setText(QCoreApplication.translate("FormSetupWindow", u"Local mode (local GUI and server)", None))
        self.rm_rad_button.setText(QCoreApplication.translate("FormSetupWindow", u"Remote mode (local GUI and remote server)", None))
        self.lm_browse_data_button.setText(QCoreApplication.translate("FormSetupWindow", u"Browse", None))
        self.label_4.setText(QCoreApplication.translate("FormSetupWindow", u"Data folder path:", None))
        self.lm_browse_db_button.setText(QCoreApplication.translate("FormSetupWindow", u"Browse", None))
        self.lm_host_line_edit.setText(QCoreApplication.translate("FormSetupWindow", u"127.0.0.1", None))
        self.lm_host_line_edit.setPlaceholderText("")
        self.label_3.setText(QCoreApplication.translate("FormSetupWindow", u"Database path:", None))
        self.label.setText(QCoreApplication.translate("FormSetupWindow", u"Host:", None))
        self.label_2.setText(QCoreApplication.translate("FormSetupWindow", u"Port:", None))
        self.label_5.setText(QCoreApplication.translate("FormSetupWindow", u"Host:", None))
        self.label_8.setText(QCoreApplication.translate("FormSetupWindow", u"Port:", None))
        self.label_7.setText(QCoreApplication.translate("FormSetupWindow", u"Authorization token:", None))
        self.continue_button.setText(QCoreApplication.translate("FormSetupWindow", u"Continue", None))
    # retranslateUi

