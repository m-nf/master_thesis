# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.10.1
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
from PySide6.QtWidgets import (QAbstractItemView, QAbstractScrollArea, QAbstractSpinBox, QApplication,
    QComboBox, QDateTimeEdit, QFrame, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLayout,
    QLineEdit, QMainWindow, QPlainTextEdit, QPushButton,
    QSizePolicy, QSpacerItem, QStackedWidget, QTabWidget,
    QTableWidget, QTableWidgetItem, QTextBrowser, QVBoxLayout,
    QWidget)
import gui.resources_rc as resources_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.setWindowModality(Qt.WindowModality.NonModal)
        MainWindow.resize(1287, 714)
        MainWindow.setMinimumSize(QSize(350, 350))
        font = QFont()
        font.setPointSize(10)
        MainWindow.setFont(font)
        icon = QIcon()
        icon.addFile(u":/logo_candles.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        MainWindow.setIconSize(QSize(50, 30))
        MainWindow.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        MainWindow.setDocumentMode(False)
        MainWindow.setTabShape(QTabWidget.TabShape.Rounded)
        self.central_widget = QWidget(MainWindow)
        self.central_widget.setObjectName(u"central_widget")
        self.central_widget_hlayout = QHBoxLayout(self.central_widget)
        self.central_widget_hlayout.setSpacing(0)
        self.central_widget_hlayout.setObjectName(u"central_widget_hlayout")
        self.central_widget_hlayout.setContentsMargins(0, 0, 0, 0)
        self.imenu_widget = QWidget(self.central_widget)
        self.imenu_widget.setObjectName(u"imenu_widget")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.imenu_widget.sizePolicy().hasHeightForWidth())
        self.imenu_widget.setSizePolicy(sizePolicy)
        self.imenu_widget.setMinimumSize(QSize(75, 0))
        self.imenu_widget.setMaximumSize(QSize(75, 16777215))
        self.imenu_widget.setStyleSheet(u"#imenu_widget { /* just for the widget, nothing inherits the setting*/\n"
"	border-right: 1px solid;\n"
"	border-right-color: rgb(0, 154, 0);\n"
"	background-color: rgb(255, 255, 255);\n"
"}\n"
"\n"
"QPushButton {\n"
"	border: None;\n"
"	height: 55px;\n"
"	width: 55px;\n"
"}\n"
"\n"
"QPushButton:checked {	\n"
"	border-radius: 3px;	\n"
"	background-color: rgb(221, 240, 160);\n"
"}\n"
"")
        self.verticalLayout_3 = QVBoxLayout(self.imenu_widget)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.imenu_download_button = QPushButton(self.imenu_widget)
        self.imenu_download_button.setObjectName(u"imenu_download_button")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.imenu_download_button.sizePolicy().hasHeightForWidth())
        self.imenu_download_button.setSizePolicy(sizePolicy1)
        self.imenu_download_button.setStyleSheet(u"QPushButton {\n"
"	text-align: center;\n"
"	padding-left: 0px;\n"
"}")
        icon1 = QIcon()
        icon1.addFile(u":/icons_black/icon-download-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.imenu_download_button.setIcon(icon1)
        self.imenu_download_button.setIconSize(QSize(25, 25))
        self.imenu_download_button.setCheckable(True)
        self.imenu_download_button.setChecked(True)
        self.imenu_download_button.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.imenu_download_button)

        self.imenu_backtest_button = QPushButton(self.imenu_widget)
        self.imenu_backtest_button.setObjectName(u"imenu_backtest_button")
        sizePolicy1.setHeightForWidth(self.imenu_backtest_button.sizePolicy().hasHeightForWidth())
        self.imenu_backtest_button.setSizePolicy(sizePolicy1)
        self.imenu_backtest_button.setStyleSheet(u"QPushButton {\n"
"	text-align: center;\n"
"	padding-left: 0px;\n"
"}")
        icon2 = QIcon()
        icon2.addFile(u":/icons_black/icon-backtest-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.imenu_backtest_button.setIcon(icon2)
        self.imenu_backtest_button.setIconSize(QSize(25, 25))
        self.imenu_backtest_button.setCheckable(True)
        self.imenu_backtest_button.setChecked(False)
        self.imenu_backtest_button.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.imenu_backtest_button)

        self.imenu_dbviewer_button = QPushButton(self.imenu_widget)
        self.imenu_dbviewer_button.setObjectName(u"imenu_dbviewer_button")
        sizePolicy1.setHeightForWidth(self.imenu_dbviewer_button.sizePolicy().hasHeightForWidth())
        self.imenu_dbviewer_button.setSizePolicy(sizePolicy1)
        self.imenu_dbviewer_button.setStyleSheet(u"QPushButton {\n"
"	text-align: center;\n"
"	padding-left: 0px;\n"
"}")
        icon3 = QIcon()
        icon3.addFile(u":/icons_black/icon-database-query-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.imenu_dbviewer_button.setIcon(icon3)
        self.imenu_dbviewer_button.setIconSize(QSize(25, 25))
        self.imenu_dbviewer_button.setCheckable(True)
        self.imenu_dbviewer_button.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.imenu_dbviewer_button)

        self.imenu_analysis_button = QPushButton(self.imenu_widget)
        self.imenu_analysis_button.setObjectName(u"imenu_analysis_button")
        sizePolicy1.setHeightForWidth(self.imenu_analysis_button.sizePolicy().hasHeightForWidth())
        self.imenu_analysis_button.setSizePolicy(sizePolicy1)
        self.imenu_analysis_button.setStyleSheet(u"QPushButton {\n"
"	text-align: center;\n"
"	padding-left: 0px;\n"
"}")
        icon4 = QIcon()
        icon4.addFile(u":/icons_black/icon-results-analyze-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.imenu_analysis_button.setIcon(icon4)
        self.imenu_analysis_button.setIconSize(QSize(25, 25))
        self.imenu_analysis_button.setCheckable(True)
        self.imenu_analysis_button.setChecked(False)
        self.imenu_analysis_button.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.imenu_analysis_button)

        self.imenu_settings_button = QPushButton(self.imenu_widget)
        self.imenu_settings_button.setObjectName(u"imenu_settings_button")
        sizePolicy1.setHeightForWidth(self.imenu_settings_button.sizePolicy().hasHeightForWidth())
        self.imenu_settings_button.setSizePolicy(sizePolicy1)
        self.imenu_settings_button.setStyleSheet(u"QPushButton {\n"
"	text-align: center;\n"
"	padding-left: 0px;\n"
"}")
        icon5 = QIcon()
        icon5.addFile(u":/icons_black/icon-settings-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.imenu_settings_button.setIcon(icon5)
        self.imenu_settings_button.setIconSize(QSize(25, 25))
        self.imenu_settings_button.setCheckable(True)
        self.imenu_settings_button.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.imenu_settings_button)

        self.verticalSpacer_7 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_3.addItem(self.verticalSpacer_7)


        self.central_widget_hlayout.addWidget(self.imenu_widget)

        self.tmenu_widget = QWidget(self.central_widget)
        self.tmenu_widget.setObjectName(u"tmenu_widget")
        sizePolicy.setHeightForWidth(self.tmenu_widget.sizePolicy().hasHeightForWidth())
        self.tmenu_widget.setSizePolicy(sizePolicy)
        self.tmenu_widget.setMinimumSize(QSize(244, 0))
        self.tmenu_widget.setMaximumSize(QSize(244, 16777215))
        font1 = QFont()
        font1.setPointSize(9)
        self.tmenu_widget.setFont(font1)
        self.tmenu_widget.setAutoFillBackground(False)
        self.tmenu_widget.setStyleSheet(u"#tmenu_widget { /* just for the widget, nothing inherits the setting*/\n"
"	border-right: 1px solid;\n"
"	border-right-color: rgb(0, 154, 0);\n"
"	background-color: rgb(255, 255, 255);\n"
"}\n"
"\n"
"QPushButton {\n"
"	border: None;\n"
"	height: 55px;\n"
"}\n"
"\n"
"QPushButton:checked {	\n"
"	border-radius: 3px;	\n"
"	background-color: rgb(221, 240, 160);\n"
"}\n"
"")
        self.verticalLayout_2 = QVBoxLayout(self.tmenu_widget)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.tmenu_download_button = QPushButton(self.tmenu_widget)
        self.tmenu_download_button.setObjectName(u"tmenu_download_button")
        font2 = QFont()
        font2.setPointSize(11)
        self.tmenu_download_button.setFont(font2)
        self.tmenu_download_button.setStyleSheet(u"QPushButton {\n"
"	text-align: left;\n"
"	padding-left:20px;\n"
"}")
        self.tmenu_download_button.setIcon(icon1)
        self.tmenu_download_button.setIconSize(QSize(25, 25))
        self.tmenu_download_button.setCheckable(True)
        self.tmenu_download_button.setChecked(True)
        self.tmenu_download_button.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.tmenu_download_button)

        self.tmenu_backtest_button = QPushButton(self.tmenu_widget)
        self.tmenu_backtest_button.setObjectName(u"tmenu_backtest_button")
        self.tmenu_backtest_button.setFont(font2)
        self.tmenu_backtest_button.setStyleSheet(u"QPushButton {\n"
"	text-align: left;\n"
"	padding-left:20px;\n"
"}")
        self.tmenu_backtest_button.setIcon(icon2)
        self.tmenu_backtest_button.setIconSize(QSize(25, 25))
        self.tmenu_backtest_button.setCheckable(True)
        self.tmenu_backtest_button.setChecked(False)
        self.tmenu_backtest_button.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.tmenu_backtest_button)

        self.tmenu_dbviewer_button = QPushButton(self.tmenu_widget)
        self.tmenu_dbviewer_button.setObjectName(u"tmenu_dbviewer_button")
        self.tmenu_dbviewer_button.setFont(font2)
        self.tmenu_dbviewer_button.setStyleSheet(u"QPushButton {\n"
"	text-align: left;\n"
"	padding-left:20px;\n"
"}")
        self.tmenu_dbviewer_button.setIcon(icon3)
        self.tmenu_dbviewer_button.setIconSize(QSize(25, 25))
        self.tmenu_dbviewer_button.setCheckable(True)
        self.tmenu_dbviewer_button.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.tmenu_dbviewer_button)

        self.tmenu_analysis_button = QPushButton(self.tmenu_widget)
        self.tmenu_analysis_button.setObjectName(u"tmenu_analysis_button")
        self.tmenu_analysis_button.setEnabled(True)
        self.tmenu_analysis_button.setFont(font2)
        self.tmenu_analysis_button.setStyleSheet(u"QPushButton {\n"
"	text-align: left;\n"
"	padding-left:20px;\n"
"}")
        self.tmenu_analysis_button.setIcon(icon4)
        self.tmenu_analysis_button.setIconSize(QSize(25, 25))
        self.tmenu_analysis_button.setCheckable(True)
        self.tmenu_analysis_button.setChecked(False)
        self.tmenu_analysis_button.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.tmenu_analysis_button)

        self.tmenu_settings_button = QPushButton(self.tmenu_widget)
        self.tmenu_settings_button.setObjectName(u"tmenu_settings_button")
        self.tmenu_settings_button.setFont(font2)
        self.tmenu_settings_button.setStyleSheet(u"QPushButton {\n"
"	text-align: left;\n"
"	padding-left:20px;\n"
"}")
        self.tmenu_settings_button.setIcon(icon5)
        self.tmenu_settings_button.setIconSize(QSize(25, 25))
        self.tmenu_settings_button.setCheckable(True)
        self.tmenu_settings_button.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.tmenu_settings_button)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_2.addItem(self.verticalSpacer)


        self.central_widget_hlayout.addWidget(self.tmenu_widget)

        self.main_screen_widget = QWidget(self.central_widget)
        self.main_screen_widget.setObjectName(u"main_screen_widget")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.main_screen_widget.sizePolicy().hasHeightForWidth())
        self.main_screen_widget.setSizePolicy(sizePolicy2)
        self.main_screen_widget.setStyleSheet(u"background-color: rgb(252, 252, 252);  /* 252,252,252 */")
        self.verticalLayout = QVBoxLayout(self.main_screen_widget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.titles_layout = QHBoxLayout()
        self.titles_layout.setSpacing(40)
        self.titles_layout.setObjectName(u"titles_layout")
        self.titles_layout.setContentsMargins(9, 9, -1, -1)
        self.menu_switch_button = QPushButton(self.main_screen_widget)
        self.menu_switch_button.setObjectName(u"menu_switch_button")
        self.menu_switch_button.setMinimumSize(QSize(30, 30))
        self.menu_switch_button.setMaximumSize(QSize(30, 30))
        self.menu_switch_button.setStyleSheet(u"QPushButton {\n"
"	border: None;\n"
"}")
        icon6 = QIcon()
        icon6.addFile(u":/icons_black/icon-menu-hamburger-medium-black-bw.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.menu_switch_button.setIcon(icon6)
        self.menu_switch_button.setIconSize(QSize(30, 30))
        self.menu_switch_button.setCheckable(True)
        self.menu_switch_button.setAutoExclusive(False)

        self.titles_layout.addWidget(self.menu_switch_button, 0, Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignTop)

        self.page_title_label = QLabel(self.main_screen_widget)
        self.page_title_label.setObjectName(u"page_title_label")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.page_title_label.sizePolicy().hasHeightForWidth())
        self.page_title_label.setSizePolicy(sizePolicy3)
        font3 = QFont()
        font3.setPointSize(22)
        self.page_title_label.setFont(font3)
        self.page_title_label.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignTop)

        self.titles_layout.addWidget(self.page_title_label, 0, Qt.AlignmentFlag.AlignVCenter)

        self.logo_widget = QWidget(self.main_screen_widget)
        self.logo_widget.setObjectName(u"logo_widget")
        self.logo_widget.setMinimumSize(QSize(250, 65))
        self.logo_text_label = QLabel(self.logo_widget)
        self.logo_text_label.setObjectName(u"logo_text_label")
        self.logo_text_label.setGeometry(QRect(70, 20, 171, 31))
        font4 = QFont()
        font4.setFamilies([u"Sans Serif Collection"])
        font4.setPointSize(16)
        font4.setBold(True)
        font4.setStrikeOut(False)
        font4.setKerning(True)
        self.logo_text_label.setFont(font4)
        self.logo_text_label.setWordWrap(False)
        self.logo_icon_label = QLabel(self.logo_widget)
        self.logo_icon_label.setObjectName(u"logo_icon_label")
        self.logo_icon_label.setGeometry(QRect(20, 10, 51, 31))
        self.logo_icon_label.setPixmap(QPixmap(u":/logo_candles.png"))
        self.logo_icon_label.setScaledContents(True)

        self.titles_layout.addWidget(self.logo_widget, 0, Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTop)


        self.verticalLayout.addLayout(self.titles_layout)

        self.sw_layout_widget = QWidget(self.main_screen_widget)
        self.sw_layout_widget.setObjectName(u"sw_layout_widget")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.sw_layout_widget.sizePolicy().hasHeightForWidth())
        self.sw_layout_widget.setSizePolicy(sizePolicy4)
        self.sw_lwidget_layout = QHBoxLayout(self.sw_layout_widget)
        self.sw_lwidget_layout.setSpacing(0)
        self.sw_lwidget_layout.setObjectName(u"sw_lwidget_layout")
        self.sw_lwidget_layout.setContentsMargins(25, 5, 25, 25)
        self.stacked_widget = QStackedWidget(self.sw_layout_widget)
        self.stacked_widget.setObjectName(u"stacked_widget")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.stacked_widget.sizePolicy().hasHeightForWidth())
        self.stacked_widget.setSizePolicy(sizePolicy5)
        self.stacked_widget.setAutoFillBackground(False)
        self.stacked_widget.setStyleSheet(u"#stacked_widget > QWidget {\n"
"	border-style: solid;\n"
"	border-color: rgb(218, 218, 218);\n"
"	border-width: 1px;\n"
"	border-radius: 8px;\n"
"}\n"
"")
        self.stacked_widget.setFrameShape(QFrame.Shape.NoFrame)
        self.stacked_widget.setFrameShadow(QFrame.Shadow.Sunken)
        self.stacked_widget.setLineWidth(1)
        self.download_page_widget = QWidget()
        self.download_page_widget.setObjectName(u"download_page_widget")
        self.download_page_widget.setStyleSheet(u"QWidget {\n"
"	background-color: rgb(255, 255, 255);\n"
"}\n"
"")
        self.dl_page_hlayout = QHBoxLayout(self.download_page_widget)
        self.dl_page_hlayout.setSpacing(60)
        self.dl_page_hlayout.setObjectName(u"dl_page_hlayout")
        self.dl_page_hlayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.dl_page_hlayout.setContentsMargins(26, 21, 46, 46)
        self.dl_grid_layout = QGridLayout()
        self.dl_grid_layout.setSpacing(9)
        self.dl_grid_layout.setObjectName(u"dl_grid_layout")
        self.dl_grid_layout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.dl_grid_layout.setContentsMargins(0, 0, 0, 0)
        self.verticalSpacer_4 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.dl_grid_layout.addItem(self.verticalSpacer_4, 10, 1, 1, 1)

        self.dl_to_datetime_edit = QDateTimeEdit(self.download_page_widget)
        self.dl_to_datetime_edit.setObjectName(u"dl_to_datetime_edit")
        self.dl_to_datetime_edit.setMinimumSize(QSize(0, 25))
        self.dl_to_datetime_edit.setMaximumSize(QSize(135, 25))
        self.dl_to_datetime_edit.setFont(font)
        self.dl_to_datetime_edit.setWrapping(False)
        self.dl_to_datetime_edit.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.dl_to_datetime_edit.setTime(QTime(0, 0, 0))
        self.dl_to_datetime_edit.setMinimumDateTime(QDateTime(QDate(1900, 1, 1), QTime(0, 0, 0)))
        self.dl_to_datetime_edit.setCurrentSection(QDateTimeEdit.Section.DaySection)
        self.dl_to_datetime_edit.setTimeSpec(Qt.TimeSpec.LocalTime)

        self.dl_grid_layout.addWidget(self.dl_to_datetime_edit, 7, 1, 1, 1)

        self.dl_symbol_text_edit = QPlainTextEdit(self.download_page_widget)
        self.dl_symbol_text_edit.setObjectName(u"dl_symbol_text_edit")
        sizePolicy.setHeightForWidth(self.dl_symbol_text_edit.sizePolicy().hasHeightForWidth())
        self.dl_symbol_text_edit.setSizePolicy(sizePolicy)
        self.dl_symbol_text_edit.setMinimumSize(QSize(400, 0))
        self.dl_symbol_text_edit.setMaximumSize(QSize(400, 16777215))
        self.dl_symbol_text_edit.setFont(font)
        self.dl_symbol_text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.dl_symbol_text_edit.setFrameShadow(QFrame.Shadow.Plain)
        self.dl_symbol_text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.dl_symbol_text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.dl_symbol_text_edit.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.dl_symbol_text_edit.setUndoRedoEnabled(False)

        self.dl_grid_layout.addWidget(self.dl_symbol_text_edit, 4, 1, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.dl_save_conf_button = QPushButton(self.download_page_widget)
        self.dl_save_conf_button.setObjectName(u"dl_save_conf_button")
        self.dl_save_conf_button.setMinimumSize(QSize(130, 25))
        font5 = QFont()
        font5.setPointSize(10)
        font5.setWeight(QFont.Weight.DemiBold)
        self.dl_save_conf_button.setFont(font5)

        self.dl_grid_layout.addWidget(self.dl_save_conf_button, 11, 0, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(71, 50, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.dl_grid_layout.addItem(self.verticalSpacer_2, 1, 1, 1, 1)

        self.label_13 = QLabel(self.download_page_widget)
        self.label_13.setObjectName(u"label_13")
        self.label_13.setMinimumSize(QSize(0, 25))
        self.label_13.setMaximumSize(QSize(16777215, 25))
        self.label_13.setFont(font5)

        self.dl_grid_layout.addWidget(self.label_13, 5, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.dl_type_label = QLabel(self.download_page_widget)
        self.dl_type_label.setObjectName(u"dl_type_label")
        self.dl_type_label.setEnabled(False)
        self.dl_type_label.setMinimumSize(QSize(0, 25))
        self.dl_type_label.setMaximumSize(QSize(16777215, 25))
        self.dl_type_label.setFont(font5)

        self.dl_grid_layout.addWidget(self.dl_type_label, 3, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.dl_source_combo_box = QComboBox(self.download_page_widget)
        self.dl_source_combo_box.setObjectName(u"dl_source_combo_box")
        self.dl_source_combo_box.setMinimumSize(QSize(400, 25))
        self.dl_source_combo_box.setFont(font)
        self.dl_source_combo_box.setStyleSheet(u"")
        self.dl_source_combo_box.setEditable(False)
        self.dl_source_combo_box.setFrame(False)

        self.dl_grid_layout.addWidget(self.dl_source_combo_box, 2, 1, 1, 1)

        self.label_7 = QLabel(self.download_page_widget)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setMinimumSize(QSize(0, 25))
        self.label_7.setMaximumSize(QSize(16777215, 25))
        self.label_7.setFont(font5)

        self.dl_grid_layout.addWidget(self.label_7, 6, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.dl_config_combo_box = QComboBox(self.download_page_widget)
        self.dl_config_combo_box.setObjectName(u"dl_config_combo_box")
        self.dl_config_combo_box.setMinimumSize(QSize(400, 25))
        self.dl_config_combo_box.setFont(font)
        self.dl_config_combo_box.setStyleSheet(u"")
        self.dl_config_combo_box.setEditable(False)
        self.dl_config_combo_box.setFrame(False)

        self.dl_grid_layout.addWidget(self.dl_config_combo_box, 0, 1, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.verticalSpacer_3 = QSpacerItem(20, 30, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.dl_grid_layout.addItem(self.verticalSpacer_3, 8, 1, 1, 1)

        self.label_12 = QLabel(self.download_page_widget)
        self.label_12.setObjectName(u"label_12")
        self.label_12.setMinimumSize(QSize(0, 25))
        self.label_12.setMaximumSize(QSize(16777215, 25))
        self.label_12.setFont(font5)

        self.dl_grid_layout.addWidget(self.label_12, 4, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.dl_from_datetime_edit = QDateTimeEdit(self.download_page_widget)
        self.dl_from_datetime_edit.setObjectName(u"dl_from_datetime_edit")
        self.dl_from_datetime_edit.setMinimumSize(QSize(0, 25))
        self.dl_from_datetime_edit.setMaximumSize(QSize(135, 25))
        self.dl_from_datetime_edit.setFont(font)
        self.dl_from_datetime_edit.setWrapping(False)
        self.dl_from_datetime_edit.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.dl_from_datetime_edit.setTime(QTime(0, 0, 0))
        self.dl_from_datetime_edit.setMinimumDateTime(QDateTime(QDate(1899, 12, 31), QTime(0, 0, 0)))
        self.dl_from_datetime_edit.setMaximumTime(QTime(0, 59, 59))
        self.dl_from_datetime_edit.setMinimumTime(QTime(0, 0, 0))
        self.dl_from_datetime_edit.setCurrentSection(QDateTimeEdit.Section.DaySection)
        self.dl_from_datetime_edit.setTimeSpec(Qt.TimeSpec.LocalTime)

        self.dl_grid_layout.addWidget(self.dl_from_datetime_edit, 6, 1, 1, 1)

        self.line = QFrame(self.download_page_widget)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.dl_grid_layout.addWidget(self.line, 9, 0, 1, 3)

        self.verticalSpacer_5 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.dl_grid_layout.addItem(self.verticalSpacer_5, 12, 1, 1, 1)

        self.label_17 = QLabel(self.download_page_widget)
        self.label_17.setObjectName(u"label_17")
        self.label_17.setMinimumSize(QSize(0, 25))
        self.label_17.setMaximumSize(QSize(16777215, 25))
        self.label_17.setFont(font5)
        self.label_17.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.label_17.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.dl_grid_layout.addWidget(self.label_17, 2, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.label_15 = QLabel(self.download_page_widget)
        self.label_15.setObjectName(u"label_15")
        self.label_15.setMinimumSize(QSize(0, 25))
        self.label_15.setMaximumSize(QSize(16777215, 25))
        self.label_15.setFont(font5)

        self.dl_grid_layout.addWidget(self.label_15, 7, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.dl_type_combo_box = QComboBox(self.download_page_widget)
        self.dl_type_combo_box.setObjectName(u"dl_type_combo_box")
        self.dl_type_combo_box.setEnabled(False)
        self.dl_type_combo_box.setMinimumSize(QSize(400, 25))
        self.dl_type_combo_box.setFont(font)
        self.dl_type_combo_box.setFrame(False)

        self.dl_grid_layout.addWidget(self.dl_type_combo_box, 3, 1, 1, 1)

        self.dl_load_button = QPushButton(self.download_page_widget)
        self.dl_load_button.setObjectName(u"dl_load_button")
        self.dl_load_button.setMinimumSize(QSize(80, 25))
        self.dl_load_button.setMaximumSize(QSize(80, 16777215))
        self.dl_load_button.setFont(font5)

        self.dl_grid_layout.addWidget(self.dl_load_button, 0, 2, 1, 1)

        self.dl_dwnl_button = QPushButton(self.download_page_widget)
        self.dl_dwnl_button.setObjectName(u"dl_dwnl_button")
        self.dl_dwnl_button.setMinimumSize(QSize(90, 25))
        self.dl_dwnl_button.setMaximumSize(QSize(90, 16777215))
        self.dl_dwnl_button.setFont(font5)

        self.dl_grid_layout.addWidget(self.dl_dwnl_button, 11, 1, 1, 1)

        self.label_16 = QLabel(self.download_page_widget)
        self.label_16.setObjectName(u"label_16")
        self.label_16.setMinimumSize(QSize(130, 25))
        self.label_16.setMaximumSize(QSize(120, 25))
        self.label_16.setFont(font5)

        self.dl_grid_layout.addWidget(self.label_16, 0, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.dl_timef_text_edit = QPlainTextEdit(self.download_page_widget)
        self.dl_timef_text_edit.setObjectName(u"dl_timef_text_edit")
        sizePolicy.setHeightForWidth(self.dl_timef_text_edit.sizePolicy().hasHeightForWidth())
        self.dl_timef_text_edit.setSizePolicy(sizePolicy)
        self.dl_timef_text_edit.setMinimumSize(QSize(400, 0))
        self.dl_timef_text_edit.setMaximumSize(QSize(400, 16777215))
        self.dl_timef_text_edit.setFont(font)
        self.dl_timef_text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.dl_timef_text_edit.setFrameShadow(QFrame.Shadow.Plain)
        self.dl_timef_text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.dl_timef_text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.dl_timef_text_edit.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.dl_timef_text_edit.setUndoRedoEnabled(False)

        self.dl_grid_layout.addWidget(self.dl_timef_text_edit, 5, 1, 1, 1, Qt.AlignmentFlag.AlignTop)


        self.dl_page_hlayout.addLayout(self.dl_grid_layout)

        self.dl_page_vlayout = QVBoxLayout()
        self.dl_page_vlayout.setSpacing(6)
        self.dl_page_vlayout.setObjectName(u"dl_page_vlayout")
        self.dl_page_vlayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.label_45 = QLabel(self.download_page_widget)
        self.label_45.setObjectName(u"label_45")
        self.label_45.setMinimumSize(QSize(0, 25))
        self.label_45.setMaximumSize(QSize(16777215, 25))
        self.label_45.setFont(font5)

        self.dl_page_vlayout.addWidget(self.label_45)

        self.dl_help_text_browser = QTextBrowser(self.download_page_widget)
        self.dl_help_text_browser.setObjectName(u"dl_help_text_browser")
        self.dl_help_text_browser.setMinimumSize(QSize(100, 100))
        self.dl_help_text_browser.setMaximumSize(QSize(450, 16777215))
        self.dl_help_text_browser.setFont(font)
        self.dl_help_text_browser.setFrameShape(QFrame.Shape.NoFrame)

        self.dl_page_vlayout.addWidget(self.dl_help_text_browser)

        self.label_18 = QLabel(self.download_page_widget)
        self.label_18.setObjectName(u"label_18")
        sizePolicy6 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(self.label_18.sizePolicy().hasHeightForWidth())
        self.label_18.setSizePolicy(sizePolicy6)
        self.label_18.setMinimumSize(QSize(50, 25))
        self.label_18.setMaximumSize(QSize(16777215, 25))
        self.label_18.setFont(font5)

        self.dl_page_vlayout.addWidget(self.label_18, 0, Qt.AlignmentFlag.AlignTop)

        self.dl_status_text_browser = QTextBrowser(self.download_page_widget)
        self.dl_status_text_browser.setObjectName(u"dl_status_text_browser")
        sizePolicy2.setHeightForWidth(self.dl_status_text_browser.sizePolicy().hasHeightForWidth())
        self.dl_status_text_browser.setSizePolicy(sizePolicy2)
        self.dl_status_text_browser.setMinimumSize(QSize(100, 350))
        self.dl_status_text_browser.setMaximumSize(QSize(450, 700))
        self.dl_status_text_browser.setFont(font)
        self.dl_status_text_browser.setStyleSheet(u"")
        self.dl_status_text_browser.setFrameShape(QFrame.Shape.NoFrame)
        self.dl_status_text_browser.setFrameShadow(QFrame.Shadow.Sunken)

        self.dl_page_vlayout.addWidget(self.dl_status_text_browser)

        self.verticalSpacer_6 = QSpacerItem(20, 5, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding)

        self.dl_page_vlayout.addItem(self.verticalSpacer_6)

        self.dl_page_vlayout.setStretch(3, 1)

        self.dl_page_hlayout.addLayout(self.dl_page_vlayout)

        self.stacked_widget.addWidget(self.download_page_widget)
        self.backtest_page_widget = QWidget()
        self.backtest_page_widget.setObjectName(u"backtest_page_widget")
        self.bt_page_hlayout = QHBoxLayout(self.backtest_page_widget)
        self.bt_page_hlayout.setSpacing(50)
        self.bt_page_hlayout.setObjectName(u"bt_page_hlayout")
        self.bt_page_hlayout.setContentsMargins(26, 21, 26, 21)
        self.bt_grid_layout = QGridLayout()
        self.bt_grid_layout.setSpacing(9)
        self.bt_grid_layout.setObjectName(u"bt_grid_layout")
        self.bt_grid_layout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.bt_grid_layout.setContentsMargins(0, 0, 0, 0)
        self.label_14 = QLabel(self.backtest_page_widget)
        self.label_14.setObjectName(u"label_14")
        self.label_14.setMinimumSize(QSize(0, 25))
        self.label_14.setMaximumSize(QSize(16777215, 25))
        self.label_14.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_14, 6, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.bt_load_button = QPushButton(self.backtest_page_widget)
        self.bt_load_button.setObjectName(u"bt_load_button")
        self.bt_load_button.setMinimumSize(QSize(80, 25))
        self.bt_load_button.setMaximumSize(QSize(80, 16777215))
        self.bt_load_button.setFont(font5)

        self.bt_grid_layout.addWidget(self.bt_load_button, 0, 2, 1, 1)

        self.bt_save_conf_button = QPushButton(self.backtest_page_widget)
        self.bt_save_conf_button.setObjectName(u"bt_save_conf_button")
        self.bt_save_conf_button.setMinimumSize(QSize(130, 25))
        self.bt_save_conf_button.setFont(font5)

        self.bt_grid_layout.addWidget(self.bt_save_conf_button, 12, 0, 1, 1)

        self.bt_config_combo_box = QComboBox(self.backtest_page_widget)
        self.bt_config_combo_box.setObjectName(u"bt_config_combo_box")
        self.bt_config_combo_box.setMinimumSize(QSize(400, 25))
        self.bt_config_combo_box.setFont(font)
        self.bt_config_combo_box.setStyleSheet(u"")
        self.bt_config_combo_box.setEditable(False)
        self.bt_config_combo_box.setFrame(False)

        self.bt_grid_layout.addWidget(self.bt_config_combo_box, 0, 1, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.label_21 = QLabel(self.backtest_page_widget)
        self.label_21.setObjectName(u"label_21")
        self.label_21.setMinimumSize(QSize(0, 25))
        self.label_21.setMaximumSize(QSize(16777215, 25))
        self.label_21.setFont(font5)
        self.label_21.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.label_21.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.bt_grid_layout.addWidget(self.label_21, 3, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.bt_source_combo_box = QComboBox(self.backtest_page_widget)
        self.bt_source_combo_box.setObjectName(u"bt_source_combo_box")
        self.bt_source_combo_box.setMinimumSize(QSize(400, 25))
        self.bt_source_combo_box.setFont(font)
        self.bt_source_combo_box.setStyleSheet(u"")
        self.bt_source_combo_box.setEditable(False)
        self.bt_source_combo_box.setFrame(False)

        self.bt_grid_layout.addWidget(self.bt_source_combo_box, 3, 1, 1, 1)

        self.label_8 = QLabel(self.backtest_page_widget)
        self.label_8.setObjectName(u"label_8")
        self.label_8.setMinimumSize(QSize(0, 25))
        self.label_8.setMaximumSize(QSize(16777215, 25))
        self.label_8.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_8, 7, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.verticalSpacer_15 = QSpacerItem(20, 30, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.bt_grid_layout.addItem(self.verticalSpacer_15, 9, 1, 1, 1)

        self.bt_run_bt_button = QPushButton(self.backtest_page_widget)
        self.bt_run_bt_button.setObjectName(u"bt_run_bt_button")
        self.bt_run_bt_button.setMinimumSize(QSize(110, 25))
        self.bt_run_bt_button.setMaximumSize(QSize(110, 16777215))
        self.bt_run_bt_button.setFont(font5)

        self.bt_grid_layout.addWidget(self.bt_run_bt_button, 12, 1, 1, 1)

        self.bt_type_label = QLabel(self.backtest_page_widget)
        self.bt_type_label.setObjectName(u"bt_type_label")
        self.bt_type_label.setEnabled(False)
        self.bt_type_label.setMinimumSize(QSize(0, 25))
        self.bt_type_label.setMaximumSize(QSize(16777215, 25))
        self.bt_type_label.setFont(font5)

        self.bt_grid_layout.addWidget(self.bt_type_label, 4, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.verticalSpacer_14 = QSpacerItem(71, 50, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.bt_grid_layout.addItem(self.verticalSpacer_14, 1, 1, 1, 1)

        self.label_20 = QLabel(self.backtest_page_widget)
        self.label_20.setObjectName(u"label_20")
        self.label_20.setMinimumSize(QSize(0, 25))
        self.label_20.setMaximumSize(QSize(16777215, 25))
        self.label_20.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_20, 5, 0, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.bt_from_datetime_edit = QDateTimeEdit(self.backtest_page_widget)
        self.bt_from_datetime_edit.setObjectName(u"bt_from_datetime_edit")
        self.bt_from_datetime_edit.setMinimumSize(QSize(0, 25))
        self.bt_from_datetime_edit.setMaximumSize(QSize(135, 25))
        self.bt_from_datetime_edit.setFont(font)
        self.bt_from_datetime_edit.setWrapping(False)
        self.bt_from_datetime_edit.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.bt_from_datetime_edit.setTime(QTime(0, 0, 0))
        self.bt_from_datetime_edit.setMinimumDateTime(QDateTime(QDate(1899, 12, 31), QTime(0, 0, 0)))
        self.bt_from_datetime_edit.setMaximumTime(QTime(0, 59, 59))
        self.bt_from_datetime_edit.setMinimumTime(QTime(0, 0, 0))
        self.bt_from_datetime_edit.setCurrentSection(QDateTimeEdit.Section.DaySection)
        self.bt_from_datetime_edit.setTimeSpec(Qt.TimeSpec.LocalTime)

        self.bt_grid_layout.addWidget(self.bt_from_datetime_edit, 7, 1, 1, 1)

        self.line_5 = QFrame(self.backtest_page_widget)
        self.line_5.setObjectName(u"line_5")
        self.line_5.setFrameShape(QFrame.Shape.HLine)
        self.line_5.setFrameShadow(QFrame.Shadow.Sunken)

        self.bt_grid_layout.addWidget(self.line_5, 10, 0, 1, 3)

        self.bt_symbol_text_edit = QPlainTextEdit(self.backtest_page_widget)
        self.bt_symbol_text_edit.setObjectName(u"bt_symbol_text_edit")
        sizePolicy.setHeightForWidth(self.bt_symbol_text_edit.sizePolicy().hasHeightForWidth())
        self.bt_symbol_text_edit.setSizePolicy(sizePolicy)
        self.bt_symbol_text_edit.setMinimumSize(QSize(400, 0))
        self.bt_symbol_text_edit.setMaximumSize(QSize(400, 16777215))
        self.bt_symbol_text_edit.setFont(font)
        self.bt_symbol_text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.bt_symbol_text_edit.setFrameShadow(QFrame.Shadow.Plain)
        self.bt_symbol_text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bt_symbol_text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bt_symbol_text_edit.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.bt_symbol_text_edit.setUndoRedoEnabled(False)

        self.bt_grid_layout.addWidget(self.bt_symbol_text_edit, 5, 1, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.verticalSpacer_16 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.bt_grid_layout.addItem(self.verticalSpacer_16, 13, 1, 1, 1)

        self.bt_to_datetime_edit = QDateTimeEdit(self.backtest_page_widget)
        self.bt_to_datetime_edit.setObjectName(u"bt_to_datetime_edit")
        self.bt_to_datetime_edit.setMinimumSize(QSize(0, 25))
        self.bt_to_datetime_edit.setMaximumSize(QSize(135, 25))
        self.bt_to_datetime_edit.setFont(font)
        self.bt_to_datetime_edit.setWrapping(False)
        self.bt_to_datetime_edit.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.bt_to_datetime_edit.setTime(QTime(0, 0, 0))
        self.bt_to_datetime_edit.setMinimumDateTime(QDateTime(QDate(1900, 1, 1), QTime(0, 0, 0)))
        self.bt_to_datetime_edit.setCurrentSection(QDateTimeEdit.Section.DaySection)
        self.bt_to_datetime_edit.setTimeSpec(Qt.TimeSpec.LocalTime)

        self.bt_grid_layout.addWidget(self.bt_to_datetime_edit, 8, 1, 1, 1)

        self.bt_timef_text_edit = QPlainTextEdit(self.backtest_page_widget)
        self.bt_timef_text_edit.setObjectName(u"bt_timef_text_edit")
        sizePolicy.setHeightForWidth(self.bt_timef_text_edit.sizePolicy().hasHeightForWidth())
        self.bt_timef_text_edit.setSizePolicy(sizePolicy)
        self.bt_timef_text_edit.setMinimumSize(QSize(400, 0))
        self.bt_timef_text_edit.setMaximumSize(QSize(400, 16777215))
        self.bt_timef_text_edit.setFont(font)
        self.bt_timef_text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.bt_timef_text_edit.setFrameShadow(QFrame.Shadow.Plain)
        self.bt_timef_text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bt_timef_text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bt_timef_text_edit.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.bt_timef_text_edit.setUndoRedoEnabled(False)

        self.bt_grid_layout.addWidget(self.bt_timef_text_edit, 6, 1, 1, 1, Qt.AlignmentFlag.AlignTop)

        self.bt_type_combo_box = QComboBox(self.backtest_page_widget)
        self.bt_type_combo_box.setObjectName(u"bt_type_combo_box")
        self.bt_type_combo_box.setEnabled(False)
        self.bt_type_combo_box.setMinimumSize(QSize(400, 25))
        self.bt_type_combo_box.setFont(font)
        self.bt_type_combo_box.setFrame(False)

        self.bt_grid_layout.addWidget(self.bt_type_combo_box, 4, 1, 1, 1)

        self.verticalSpacer_13 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.bt_grid_layout.addItem(self.verticalSpacer_13, 11, 1, 1, 1)

        self.label_22 = QLabel(self.backtest_page_widget)
        self.label_22.setObjectName(u"label_22")
        self.label_22.setMinimumSize(QSize(0, 25))
        self.label_22.setMaximumSize(QSize(16777215, 25))
        self.label_22.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_22, 8, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.label_23 = QLabel(self.backtest_page_widget)
        self.label_23.setObjectName(u"label_23")
        self.label_23.setMinimumSize(QSize(130, 25))
        self.label_23.setMaximumSize(QSize(120, 25))
        self.label_23.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_23, 0, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter)

        self.label_3 = QLabel(self.backtest_page_widget)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setMinimumSize(QSize(0, 25))
        self.label_3.setMaximumSize(QSize(16777215, 25))
        self.label_3.setFont(font5)

        self.bt_grid_layout.addWidget(self.label_3, 2, 0, 1, 1)

        self.bt_strategy_combo_box = QComboBox(self.backtest_page_widget)
        self.bt_strategy_combo_box.setObjectName(u"bt_strategy_combo_box")
        self.bt_strategy_combo_box.setMinimumSize(QSize(400, 25))
        self.bt_strategy_combo_box.setFont(font)
        self.bt_strategy_combo_box.setFrame(False)

        self.bt_grid_layout.addWidget(self.bt_strategy_combo_box, 2, 1, 1, 1)


        self.bt_page_hlayout.addLayout(self.bt_grid_layout)

        self.bt_page_vlayout = QVBoxLayout()
        self.bt_page_vlayout.setSpacing(6)
        self.bt_page_vlayout.setObjectName(u"bt_page_vlayout")
        self.bt_page_vlayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.label_46 = QLabel(self.backtest_page_widget)
        self.label_46.setObjectName(u"label_46")
        self.label_46.setMinimumSize(QSize(0, 25))
        self.label_46.setMaximumSize(QSize(16777215, 25))
        self.label_46.setFont(font5)

        self.bt_page_vlayout.addWidget(self.label_46)

        self.bt_strat_param_text_edit = QPlainTextEdit(self.backtest_page_widget)
        self.bt_strat_param_text_edit.setObjectName(u"bt_strat_param_text_edit")
        self.bt_strat_param_text_edit.setMinimumSize(QSize(100, 245))
        self.bt_strat_param_text_edit.setFont(font)
        self.bt_strat_param_text_edit.setMouseTracking(True)
        self.bt_strat_param_text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.bt_strat_param_text_edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)

        self.bt_page_vlayout.addWidget(self.bt_strat_param_text_edit)

        self.label_19 = QLabel(self.backtest_page_widget)
        self.label_19.setObjectName(u"label_19")
        sizePolicy6.setHeightForWidth(self.label_19.sizePolicy().hasHeightForWidth())
        self.label_19.setSizePolicy(sizePolicy6)
        self.label_19.setMinimumSize(QSize(50, 25))
        self.label_19.setMaximumSize(QSize(16777215, 25))
        self.label_19.setFont(font5)

        self.bt_page_vlayout.addWidget(self.label_19, 0, Qt.AlignmentFlag.AlignTop)

        self.bt_status_text_browser = QTextBrowser(self.backtest_page_widget)
        self.bt_status_text_browser.setObjectName(u"bt_status_text_browser")
        sizePolicy2.setHeightForWidth(self.bt_status_text_browser.sizePolicy().hasHeightForWidth())
        self.bt_status_text_browser.setSizePolicy(sizePolicy2)
        self.bt_status_text_browser.setMinimumSize(QSize(100, 246))
        self.bt_status_text_browser.setMaximumSize(QSize(16777215, 16777215))
        self.bt_status_text_browser.setFont(font)
        self.bt_status_text_browser.setStyleSheet(u"")
        self.bt_status_text_browser.setFrameShape(QFrame.Shape.NoFrame)
        self.bt_status_text_browser.setFrameShadow(QFrame.Shadow.Sunken)

        self.bt_page_vlayout.addWidget(self.bt_status_text_browser)

        self.bt_page_vlayout.setStretch(3, 1)

        self.bt_page_hlayout.addLayout(self.bt_page_vlayout)

        self.stacked_widget.addWidget(self.backtest_page_widget)
        self.dbviewer_page_widget = QWidget()
        self.dbviewer_page_widget.setObjectName(u"dbviewer_page_widget")
        self.dbviewer_page_vlayout = QVBoxLayout(self.dbviewer_page_widget)
        self.dbviewer_page_vlayout.setSpacing(20)
        self.dbviewer_page_vlayout.setObjectName(u"dbviewer_page_vlayout")
        self.dbviewer_page_vlayout.setContentsMargins(26, 21, 26, 30)
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(15)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.label_2 = QLabel(self.dbviewer_page_widget)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setMinimumSize(QSize(0, 25))
        self.label_2.setMaximumSize(QSize(150, 25))
        self.label_2.setFont(font5)

        self.horizontalLayout.addWidget(self.label_2)

        self.dv_table_combo_box = QComboBox(self.dbviewer_page_widget)
        self.dv_table_combo_box.setObjectName(u"dv_table_combo_box")
        self.dv_table_combo_box.setMinimumSize(QSize(0, 25))
        self.dv_table_combo_box.setMaximumSize(QSize(16777215, 25))
        self.dv_table_combo_box.setFont(font)

        self.horizontalLayout.addWidget(self.dv_table_combo_box)

        self.dv_load_button = QPushButton(self.dbviewer_page_widget)
        self.dv_load_button.setObjectName(u"dv_load_button")
        self.dv_load_button.setMinimumSize(QSize(90, 25))
        self.dv_load_button.setMaximumSize(QSize(90, 25))
        self.dv_load_button.setFont(font5)

        self.horizontalLayout.addWidget(self.dv_load_button)

        self.horizontalLayout.setStretch(1, 1)

        self.dbviewer_page_vlayout.addLayout(self.horizontalLayout)

        self.dv_table_widget = QTableWidget(self.dbviewer_page_widget)
        self.dv_table_widget.setObjectName(u"dv_table_widget")
        self.dv_table_widget.setFont(font)
        self.dv_table_widget.setFrameShape(QFrame.Shape.NoFrame)
        self.dv_table_widget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dv_table_widget.setProperty(u"showDropIndicator", False)
        self.dv_table_widget.setDragDropOverwriteMode(False)
        self.dv_table_widget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.dv_table_widget.setSortingEnabled(False)
        self.dv_table_widget.setCornerButtonEnabled(False)
        self.dv_table_widget.setSupportedDragActions(Qt.DropAction.IgnoreAction)

        self.dbviewer_page_vlayout.addWidget(self.dv_table_widget)

        self.dv_delete_button = QPushButton(self.dbviewer_page_widget)
        self.dv_delete_button.setObjectName(u"dv_delete_button")
        sizePolicy1.setHeightForWidth(self.dv_delete_button.sizePolicy().hasHeightForWidth())
        self.dv_delete_button.setSizePolicy(sizePolicy1)
        self.dv_delete_button.setMinimumSize(QSize(0, 25))
        self.dv_delete_button.setMaximumSize(QSize(100, 25))
        self.dv_delete_button.setFont(font5)

        self.dbviewer_page_vlayout.addWidget(self.dv_delete_button)

        self.stacked_widget.addWidget(self.dbviewer_page_widget)
        self.results_page_widget = QWidget()
        self.results_page_widget.setObjectName(u"results_page_widget")
        self.results_page_hlayout = QVBoxLayout(self.results_page_widget)
        self.results_page_hlayout.setSpacing(15)
        self.results_page_hlayout.setObjectName(u"results_page_hlayout")
        self.results_page_hlayout.setContentsMargins(26, 20, 26, 20)
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setSpacing(15)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.label_4 = QLabel(self.results_page_widget)
        self.label_4.setObjectName(u"label_4")
        sizePolicy1.setHeightForWidth(self.label_4.sizePolicy().hasHeightForWidth())
        self.label_4.setSizePolicy(sizePolicy1)
        self.label_4.setMinimumSize(QSize(0, 25))
        self.label_4.setMaximumSize(QSize(130, 25))
        self.label_4.setFont(font5)

        self.horizontalLayout_2.addWidget(self.label_4)

        self.results_config_combo_box = QComboBox(self.results_page_widget)
        self.results_config_combo_box.setObjectName(u"results_config_combo_box")
        sizePolicy3.setHeightForWidth(self.results_config_combo_box.sizePolicy().hasHeightForWidth())
        self.results_config_combo_box.setSizePolicy(sizePolicy3)
        self.results_config_combo_box.setMinimumSize(QSize(400, 25))
        self.results_config_combo_box.setMaximumSize(QSize(16777215, 25))
        self.results_config_combo_box.setFont(font)
        self.results_config_combo_box.setStyleSheet(u"")
        self.results_config_combo_box.setEditable(False)
        self.results_config_combo_box.setFrame(False)

        self.horizontalLayout_2.addWidget(self.results_config_combo_box)

        self.results_load_conf_button = QPushButton(self.results_page_widget)
        self.results_load_conf_button.setObjectName(u"results_load_conf_button")
        self.results_load_conf_button.setMinimumSize(QSize(90, 25))
        self.results_load_conf_button.setMaximumSize(QSize(90, 25))
        self.results_load_conf_button.setFont(font5)

        self.horizontalLayout_2.addWidget(self.results_load_conf_button)


        self.results_page_hlayout.addLayout(self.horizontalLayout_2)

        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setVerticalSpacing(6)
        self.results_save_conf_button = QPushButton(self.results_page_widget)
        self.results_save_conf_button.setObjectName(u"results_save_conf_button")
        self.results_save_conf_button.setMinimumSize(QSize(135, 25))
        self.results_save_conf_button.setFont(font5)

        self.gridLayout.addWidget(self.results_save_conf_button, 0, 4, 1, 1)

        self.results_symbol_line_edit = QLineEdit(self.results_page_widget)
        self.results_symbol_line_edit.setObjectName(u"results_symbol_line_edit")
        self.results_symbol_line_edit.setMinimumSize(QSize(0, 25))
        self.results_symbol_line_edit.setMaximumSize(QSize(160000, 25))
        self.results_symbol_line_edit.setFont(font)
        self.results_symbol_line_edit.setFrame(False)

        self.gridLayout.addWidget(self.results_symbol_line_edit, 1, 1, 1, 1)

        self.results_strategy_line_edit = QLineEdit(self.results_page_widget)
        self.results_strategy_line_edit.setObjectName(u"results_strategy_line_edit")
        self.results_strategy_line_edit.setMinimumSize(QSize(0, 25))
        self.results_strategy_line_edit.setMaximumSize(QSize(160000, 25))
        self.results_strategy_line_edit.setFont(font)
        self.results_strategy_line_edit.setFrame(False)

        self.gridLayout.addWidget(self.results_strategy_line_edit, 0, 1, 1, 1)

        self.results_timeframe_line_edit = QLineEdit(self.results_page_widget)
        self.results_timeframe_line_edit.setObjectName(u"results_timeframe_line_edit")
        self.results_timeframe_line_edit.setMinimumSize(QSize(0, 25))
        self.results_timeframe_line_edit.setMaximumSize(QSize(160000, 25))
        self.results_timeframe_line_edit.setFont(font)
        self.results_timeframe_line_edit.setFrame(False)

        self.gridLayout.addWidget(self.results_timeframe_line_edit, 0, 3, 1, 1)

        self.label_5 = QLabel(self.results_page_widget)
        self.label_5.setObjectName(u"label_5")
        sizePolicy1.setHeightForWidth(self.label_5.sizePolicy().hasHeightForWidth())
        self.label_5.setSizePolicy(sizePolicy1)
        self.label_5.setMinimumSize(QSize(0, 25))
        self.label_5.setMaximumSize(QSize(16777215, 25))
        self.label_5.setFont(font5)

        self.gridLayout.addWidget(self.label_5, 0, 0, 1, 1)

        self.label_25 = QLabel(self.results_page_widget)
        self.label_25.setObjectName(u"label_25")
        sizePolicy1.setHeightForWidth(self.label_25.sizePolicy().hasHeightForWidth())
        self.label_25.setSizePolicy(sizePolicy1)
        self.label_25.setMinimumSize(QSize(0, 25))
        self.label_25.setMaximumSize(QSize(16777215, 25))
        self.label_25.setFont(font5)

        self.gridLayout.addWidget(self.label_25, 1, 0, 1, 1)

        self.label_24 = QLabel(self.results_page_widget)
        self.label_24.setObjectName(u"label_24")
        sizePolicy1.setHeightForWidth(self.label_24.sizePolicy().hasHeightForWidth())
        self.label_24.setSizePolicy(sizePolicy1)
        self.label_24.setMinimumSize(QSize(0, 25))
        self.label_24.setMaximumSize(QSize(16777215, 25))
        self.label_24.setFont(font5)

        self.gridLayout.addWidget(self.label_24, 0, 2, 1, 1)

        self.results_load_results_button = QPushButton(self.results_page_widget)
        self.results_load_results_button.setObjectName(u"results_load_results_button")
        self.results_load_results_button.setMinimumSize(QSize(135, 25))
        self.results_load_results_button.setMaximumSize(QSize(90, 25))
        font6 = QFont()
        font6.setPointSize(10)
        font6.setWeight(QFont.Weight.DemiBold)
        font6.setKerning(True)
        self.results_load_results_button.setFont(font6)
        self.results_load_results_button.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        self.gridLayout.addWidget(self.results_load_results_button, 1, 4, 1, 1)


        self.results_page_hlayout.addLayout(self.gridLayout)

        self.results_table_widget = QTableWidget(self.results_page_widget)
        self.results_table_widget.setObjectName(u"results_table_widget")
        self.results_table_widget.setFont(font)
        self.results_table_widget.setFrameShape(QFrame.Shape.NoFrame)
        self.results_table_widget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.results_table_widget.setProperty(u"showDropIndicator", False)
        self.results_table_widget.setDragDropOverwriteMode(False)
        self.results_table_widget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.results_table_widget.setCornerButtonEnabled(False)
        self.results_table_widget.setSupportedDragActions(Qt.DropAction.IgnoreAction)

        self.results_page_hlayout.addWidget(self.results_table_widget)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setSpacing(6)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.results_delete_button = QPushButton(self.results_page_widget)
        self.results_delete_button.setObjectName(u"results_delete_button")
        self.results_delete_button.setMinimumSize(QSize(90, 25))
        self.results_delete_button.setMaximumSize(QSize(90, 25))
        self.results_delete_button.setFont(font5)

        self.horizontalLayout_3.addWidget(self.results_delete_button)

        self.results_show_button = QPushButton(self.results_page_widget)
        self.results_show_button.setObjectName(u"results_show_button")
        self.results_show_button.setMinimumSize(QSize(110, 25))
        self.results_show_button.setMaximumSize(QSize(135, 25))
        self.results_show_button.setFont(font5)

        self.horizontalLayout_3.addWidget(self.results_show_button)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer)


        self.results_page_hlayout.addLayout(self.horizontalLayout_3)

        self.stacked_widget.addWidget(self.results_page_widget)
        self.settings_page_widget = QWidget()
        self.settings_page_widget.setObjectName(u"settings_page_widget")
        self.settings_page_widget.setStyleSheet(u"QWidget {\n"
"	background-color: rgb(255, 255, 255);\n"
"}\n"
"\n"
"")
        self.settings_page_grid_layout = QGridLayout(self.settings_page_widget)
        self.settings_page_grid_layout.setObjectName(u"settings_page_grid_layout")
        self.settings_page_grid_layout.setHorizontalSpacing(15)
        self.settings_page_grid_layout.setVerticalSpacing(6)
        self.settings_page_grid_layout.setContentsMargins(26, 21, 46, 46)
        self.verticalSpacer_9 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.settings_page_grid_layout.addItem(self.verticalSpacer_9, 13, 0, 1, 1)

        self.label_34 = QLabel(self.settings_page_widget)
        self.label_34.setObjectName(u"label_34")
        sizePolicy7 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.label_34.sizePolicy().hasHeightForWidth())
        self.label_34.setSizePolicy(sizePolicy7)
        self.label_34.setMinimumSize(QSize(0, 25))
        self.label_34.setMaximumSize(QSize(16777215, 25))
        self.label_34.setFont(font5)

        self.settings_page_grid_layout.addWidget(self.label_34, 18, 0, 1, 1)

        self.line_2 = QFrame(self.settings_page_widget)
        self.line_2.setObjectName(u"line_2")
        self.line_2.setMinimumSize(QSize(714, 5))
        self.line_2.setMaximumSize(QSize(160000, 5))
        self.line_2.setFrameShape(QFrame.Shape.HLine)
        self.line_2.setFrameShadow(QFrame.Shadow.Sunken)

        self.settings_page_grid_layout.addWidget(self.line_2, 1, 0, 1, 4)

        self.verticalSpacer_8 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.settings_page_grid_layout.addItem(self.verticalSpacer_8, 4, 0, 1, 1)

        self.st_token_line_edit = QLineEdit(self.settings_page_widget)
        self.st_token_line_edit.setObjectName(u"st_token_line_edit")
        self.st_token_line_edit.setMinimumSize(QSize(0, 25))
        self.st_token_line_edit.setMaximumSize(QSize(16777215, 25))
        self.st_token_line_edit.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_token_line_edit, 22, 1, 1, 3)

        self.verticalSpacer_11 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.settings_page_grid_layout.addItem(self.verticalSpacer_11, 25, 0, 1, 1)

        self.st_data_line_edit = QLineEdit(self.settings_page_widget)
        self.st_data_line_edit.setObjectName(u"st_data_line_edit")
        self.st_data_line_edit.setMinimumSize(QSize(0, 25))
        self.st_data_line_edit.setMaximumSize(QSize(160000, 25))
        self.st_data_line_edit.setFont(font)
        self.st_data_line_edit.setFrame(False)

        self.settings_page_grid_layout.addWidget(self.st_data_line_edit, 12, 1, 1, 2)

        self.label_31 = QLabel(self.settings_page_widget)
        self.label_31.setObjectName(u"label_31")
        self.label_31.setMinimumSize(QSize(0, 25))
        self.label_31.setMaximumSize(QSize(16777215, 25))
        font7 = QFont()
        font7.setPointSize(10)
        font7.setBold(True)
        self.label_31.setFont(font7)

        self.settings_page_grid_layout.addWidget(self.label_31, 14, 0, 1, 1)

        self.st_port_line_edit = QLineEdit(self.settings_page_widget)
        self.st_port_line_edit.setObjectName(u"st_port_line_edit")
        self.st_port_line_edit.setMinimumSize(QSize(0, 25))
        self.st_port_line_edit.setMaximumSize(QSize(16777215, 25))
        self.st_port_line_edit.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_port_line_edit, 18, 1, 1, 3)

        self.label_30 = QLabel(self.settings_page_widget)
        self.label_30.setObjectName(u"label_30")
        self.label_30.setMinimumSize(QSize(0, 25))
        self.label_30.setMaximumSize(QSize(16777215, 25))
        self.label_30.setFont(font7)

        self.settings_page_grid_layout.addWidget(self.label_30, 0, 0, 1, 1)

        self.st_browse_db_button = QPushButton(self.settings_page_widget)
        self.st_browse_db_button.setObjectName(u"st_browse_db_button")
        self.st_browse_db_button.setMinimumSize(QSize(0, 25))
        self.st_browse_db_button.setMaximumSize(QSize(16777215, 25))
        self.st_browse_db_button.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_browse_db_button, 2, 3, 1, 1)

        self.st_save_button = QPushButton(self.settings_page_widget)
        self.st_save_button.setObjectName(u"st_save_button")
        self.st_save_button.setMinimumSize(QSize(180, 25))
        self.st_save_button.setMaximumSize(QSize(120, 25))
        self.st_save_button.setFont(font5)

        self.settings_page_grid_layout.addWidget(self.st_save_button, 24, 0, 1, 2)

        self.st_browse_data_button = QPushButton(self.settings_page_widget)
        self.st_browse_data_button.setObjectName(u"st_browse_data_button")
        self.st_browse_data_button.setMinimumSize(QSize(0, 25))
        self.st_browse_data_button.setMaximumSize(QSize(16777215, 25))
        self.st_browse_data_button.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_browse_data_button, 12, 3, 1, 1)

        self.verticalSpacer_10 = QSpacerItem(20, 50, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.settings_page_grid_layout.addItem(self.verticalSpacer_10, 23, 0, 1, 1)

        self.label_32 = QLabel(self.settings_page_widget)
        self.label_32.setObjectName(u"label_32")
        self.label_32.setMinimumSize(QSize(0, 25))
        self.label_32.setMaximumSize(QSize(16777215, 25))
        self.label_32.setFont(font7)

        self.settings_page_grid_layout.addWidget(self.label_32, 5, 0, 1, 1)

        self.label_35 = QLabel(self.settings_page_widget)
        self.label_35.setObjectName(u"label_35")
        sizePolicy7.setHeightForWidth(self.label_35.sizePolicy().hasHeightForWidth())
        self.label_35.setSizePolicy(sizePolicy7)
        self.label_35.setMinimumSize(QSize(0, 25))
        self.label_35.setMaximumSize(QSize(16777215, 25))
        self.label_35.setFont(font5)

        self.settings_page_grid_layout.addWidget(self.label_35, 22, 0, 1, 1)

        self.line_4 = QFrame(self.settings_page_widget)
        self.line_4.setObjectName(u"line_4")
        self.line_4.setMinimumSize(QSize(714, 5))
        self.line_4.setMaximumSize(QSize(160000, 5))
        self.line_4.setFrameShape(QFrame.Shape.HLine)
        self.line_4.setFrameShadow(QFrame.Shadow.Sunken)

        self.settings_page_grid_layout.addWidget(self.line_4, 6, 0, 1, 4)

        self.line_3 = QFrame(self.settings_page_widget)
        self.line_3.setObjectName(u"line_3")
        self.line_3.setMinimumSize(QSize(714, 5))
        self.line_3.setMaximumSize(QSize(845, 5))
        self.line_3.setFrameShape(QFrame.Shape.HLine)
        self.line_3.setFrameShadow(QFrame.Shadow.Sunken)

        self.settings_page_grid_layout.addWidget(self.line_3, 15, 0, 1, 4)

        self.st_host_line_edit = QLineEdit(self.settings_page_widget)
        self.st_host_line_edit.setObjectName(u"st_host_line_edit")
        self.st_host_line_edit.setMinimumSize(QSize(0, 25))
        self.st_host_line_edit.setMaximumSize(QSize(16777215, 25))
        self.st_host_line_edit.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_host_line_edit, 16, 1, 1, 3)

        self.label = QLabel(self.settings_page_widget)
        self.label.setObjectName(u"label")
        sizePolicy7.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy7)
        self.label.setFont(font5)

        self.settings_page_grid_layout.addWidget(self.label, 12, 0, 1, 1)

        self.label_33 = QLabel(self.settings_page_widget)
        self.label_33.setObjectName(u"label_33")
        sizePolicy7.setHeightForWidth(self.label_33.sizePolicy().hasHeightForWidth())
        self.label_33.setSizePolicy(sizePolicy7)
        self.label_33.setMinimumSize(QSize(0, 25))
        self.label_33.setMaximumSize(QSize(16777215, 25))
        self.label_33.setFont(font5)

        self.settings_page_grid_layout.addWidget(self.label_33, 16, 0, 1, 1)

        self.label_36 = QLabel(self.settings_page_widget)
        self.label_36.setObjectName(u"label_36")
        sizePolicy7.setHeightForWidth(self.label_36.sizePolicy().hasHeightForWidth())
        self.label_36.setSizePolicy(sizePolicy7)
        self.label_36.setMinimumSize(QSize(0, 25))
        self.label_36.setMaximumSize(QSize(16777215, 25))
        self.label_36.setFont(font5)
        self.label_36.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        self.settings_page_grid_layout.addWidget(self.label_36, 2, 0, 1, 1)

        self.st_db_line_edit = QLineEdit(self.settings_page_widget)
        self.st_db_line_edit.setObjectName(u"st_db_line_edit")
        self.st_db_line_edit.setMinimumSize(QSize(0, 25))
        self.st_db_line_edit.setMaximumSize(QSize(16777215, 25))
        self.st_db_line_edit.setFont(font)

        self.settings_page_grid_layout.addWidget(self.st_db_line_edit, 2, 1, 1, 2)

        self.settings_page_grid_layout.setColumnStretch(2, 1)
        self.stacked_widget.addWidget(self.settings_page_widget)

        self.sw_lwidget_layout.addWidget(self.stacked_widget)


        self.verticalLayout.addWidget(self.sw_layout_widget)


        self.central_widget_hlayout.addWidget(self.main_screen_widget)

        MainWindow.setCentralWidget(self.central_widget)

        self.retranslateUi(MainWindow)
        self.menu_switch_button.toggled.connect(self.tmenu_widget.setHidden)
        self.menu_switch_button.toggled.connect(self.imenu_widget.setVisible)

        self.stacked_widget.setCurrentIndex(3)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Backtesting.py", None))
#if QT_CONFIG(tooltip)
        MainWindow.setToolTip("")
#endif // QT_CONFIG(tooltip)
        self.imenu_download_button.setText("")
        self.imenu_backtest_button.setText("")
        self.imenu_dbviewer_button.setText("")
        self.imenu_analysis_button.setText("")
        self.imenu_settings_button.setText("")
        self.tmenu_download_button.setText(QCoreApplication.translate("MainWindow", u"  Download", None))
        self.tmenu_backtest_button.setText(QCoreApplication.translate("MainWindow", u"Backtest", None))
        self.tmenu_dbviewer_button.setText(QCoreApplication.translate("MainWindow", u"Database Viewer", None))
        self.tmenu_analysis_button.setText(QCoreApplication.translate("MainWindow", u"  Results Analysis", None))
        self.tmenu_settings_button.setText(QCoreApplication.translate("MainWindow", u"  Settings", None))
        self.menu_switch_button.setText("")
        self.page_title_label.setText(QCoreApplication.translate("MainWindow", u"Download", None))
        self.logo_text_label.setText(QCoreApplication.translate("MainWindow", u"Backtesting.py", None))
        self.logo_icon_label.setText("")
#if QT_CONFIG(statustip)
        self.dl_to_datetime_edit.setStatusTip("")
#endif // QT_CONFIG(statustip)
        self.dl_to_datetime_edit.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd/MM/yyyy hh:mm:ss", None))
#if QT_CONFIG(tooltip)
        self.dl_symbol_text_edit.setToolTip("")
#endif // QT_CONFIG(tooltip)
        self.dl_save_conf_button.setText(QCoreApplication.translate("MainWindow", u"Save configuration", None))
        self.label_13.setText(QCoreApplication.translate("MainWindow", u"Timeframe:", None))
        self.dl_type_label.setText(QCoreApplication.translate("MainWindow", u"Asset type:", None))
        self.dl_source_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select data source...", None))
        self.label_7.setText(QCoreApplication.translate("MainWindow", u"From:", None))
        self.dl_config_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select configuration...", None))
        self.label_12.setText(QCoreApplication.translate("MainWindow", u"Symbol:", None))
#if QT_CONFIG(statustip)
        self.dl_from_datetime_edit.setStatusTip("")
#endif // QT_CONFIG(statustip)
        self.dl_from_datetime_edit.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd/MM/yyyy hh:mm:ss", None))
        self.label_17.setText(QCoreApplication.translate("MainWindow", u"Data source:", None))
        self.label_15.setText(QCoreApplication.translate("MainWindow", u"To:", None))
        self.dl_type_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select asset type...", None))
        self.dl_load_button.setText(QCoreApplication.translate("MainWindow", u"Load", None))
        self.dl_dwnl_button.setText(QCoreApplication.translate("MainWindow", u"Download", None))
        self.label_16.setText(QCoreApplication.translate("MainWindow", u"Load configuration:", None))
#if QT_CONFIG(tooltip)
        self.dl_timef_text_edit.setToolTip("")
#endif // QT_CONFIG(tooltip)
        self.label_45.setText(QCoreApplication.translate("MainWindow", u"Help:", None))
        self.label_18.setText(QCoreApplication.translate("MainWindow", u"Status panel:", None))
        self.dl_status_text_browser.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:10pt; font-weight:400; font-style:normal;\">\n"
"<p style=\"-qt-paragraph-type:empty; margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><br /></p></body></html>", None))
        self.label_14.setText(QCoreApplication.translate("MainWindow", u"Timeframe:", None))
        self.bt_load_button.setText(QCoreApplication.translate("MainWindow", u"Load", None))
        self.bt_save_conf_button.setText(QCoreApplication.translate("MainWindow", u"Save configuration", None))
        self.bt_config_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select configuration...", None))
        self.label_21.setText(QCoreApplication.translate("MainWindow", u"Data source:", None))
        self.bt_source_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select data source...", None))
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"Data from:", None))
        self.bt_run_bt_button.setText(QCoreApplication.translate("MainWindow", u"Run backtest", None))
        self.bt_type_label.setText(QCoreApplication.translate("MainWindow", u"Asset type:", None))
        self.label_20.setText(QCoreApplication.translate("MainWindow", u"Symbol:", None))
#if QT_CONFIG(statustip)
        self.bt_from_datetime_edit.setStatusTip("")
#endif // QT_CONFIG(statustip)
        self.bt_from_datetime_edit.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd/MM/yyyy hh:mm:ss", None))
#if QT_CONFIG(tooltip)
        self.bt_symbol_text_edit.setToolTip("")
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.bt_to_datetime_edit.setStatusTip("")
#endif // QT_CONFIG(statustip)
        self.bt_to_datetime_edit.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd/MM/yyyy hh:mm:ss", None))
#if QT_CONFIG(tooltip)
        self.bt_timef_text_edit.setToolTip("")
#endif // QT_CONFIG(tooltip)
        self.bt_type_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select asset type...", None))
        self.label_22.setText(QCoreApplication.translate("MainWindow", u"Data to:", None))
        self.label_23.setText(QCoreApplication.translate("MainWindow", u"Load configuration:", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Strategy:", None))
        self.bt_strategy_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select strategy...", None))
        self.label_46.setText(QCoreApplication.translate("MainWindow", u"Strategy parameters:", None))
        self.label_19.setText(QCoreApplication.translate("MainWindow", u"Status panel:", None))
        self.bt_status_text_browser.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:10pt; font-weight:400; font-style:normal;\">\n"
"<p style=\"-qt-paragraph-type:empty; margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><br /></p></body></html>", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Select table:", None))
        self.dv_table_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select a table...", None))
        self.dv_load_button.setText(QCoreApplication.translate("MainWindow", u"Load", None))
        self.dv_delete_button.setText(QCoreApplication.translate("MainWindow", u"Delete", None))
        self.label_4.setText(QCoreApplication.translate("MainWindow", u"Select configuration:", None))
        self.results_config_combo_box.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Select configuration...", None))
        self.results_load_conf_button.setText(QCoreApplication.translate("MainWindow", u"Load", None))
        self.results_save_conf_button.setText(QCoreApplication.translate("MainWindow", u"Save configuration", None))
        self.label_5.setText(QCoreApplication.translate("MainWindow", u"Strategies:", None))
        self.label_25.setText(QCoreApplication.translate("MainWindow", u"Symbols:", None))
        self.label_24.setText(QCoreApplication.translate("MainWindow", u"Timeframes:", None))
        self.results_load_results_button.setText(QCoreApplication.translate("MainWindow", u"Load results", None))
        self.results_delete_button.setText(QCoreApplication.translate("MainWindow", u"Delete", None))
        self.results_show_button.setText(QCoreApplication.translate("MainWindow", u"Show results", None))
        self.label_34.setText(QCoreApplication.translate("MainWindow", u"Port:", None))
        self.label_31.setText(QCoreApplication.translate("MainWindow", u"Server", None))
        self.label_30.setText(QCoreApplication.translate("MainWindow", u"Database", None))
        self.st_browse_db_button.setText(QCoreApplication.translate("MainWindow", u"Browse", None))
        self.st_save_button.setText(QCoreApplication.translate("MainWindow", u"Apply changes and save", None))
        self.st_browse_data_button.setText(QCoreApplication.translate("MainWindow", u"Browse", None))
        self.label_32.setText(QCoreApplication.translate("MainWindow", u"Data", None))
        self.label_35.setText(QCoreApplication.translate("MainWindow", u"Authorizaton token:", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Data folder path:", None))
        self.label_33.setText(QCoreApplication.translate("MainWindow", u"Host:", None))
        self.label_36.setText(QCoreApplication.translate("MainWindow", u"Database file path:", None))
    # retranslateUi

