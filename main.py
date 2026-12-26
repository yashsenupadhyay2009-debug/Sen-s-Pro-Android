
import os
import json
import string
from datetime import datetime
from kivy.utils import platform
from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle


# ---------------- CONFIGURATION ----------------

APP_NAME = "Sen's Pro"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "senspro_data")

os.makedirs(DATA_DIR, exist_ok=True)

Window.clearcolor = (0.96, 0.97, 0.98, 1)

ROWS = 30
COLS = 10

CELL_WIDTH = dp(105)
CELL_HEIGHT = dp(46)

BG = (0.97, 0.98, 0.99, 1)
WHITE = (1, 1, 1, 1)
BLUE = (0.15, 0.37, 0.75, 1)
LIGHT_BLUE = (0.88, 0.93, 1, 1)
GREY = (0.88, 0.90, 0.93, 1)
DARK = (0.12, 0.16, 0.23, 1)


# ---------------- MAIN APPLICATION ----------------

class SensPro(App):



    def build(self):

        self.title = APP_NAME

        self.filename = None
        self.cells = {}
        self.selected_cell = "A1"
        self.cell_buttons = {}

        # Initialize spreadsheet storage
        self.data_dir = os.path.join(
            self.user_data_dir,
            "senspro_data"
        )

        os.makedirs(self.data_dir, exist_ok=True)

        # Permanent root layout
        self.root = BoxLayout(
            orientation="vertical"
        )

        self.show_home()

        return self.root


    # ---------------- UI HELPERS ----------------

    def make_button(self, text, callback, color=BLUE):

        btn = Button(
            text=text,
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=color,
            color=DARK if color == GREY else WHITE,
            font_size=dp(15),
            bold=True
        )

        btn.bind(on_release=callback)

        return btn

    def make_label(self, text, size=17, color=DARK):

        return Label(
            text=text,
            font_size=dp(size),
            color=color,
            size_hint_y=None,
            height=dp(42)
        )

    # ---------------- HOME SCREEN ----------------

    def show_home(self):

        root = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(14)
        )

        root.add_widget(Widget(size_hint_y=0.3))

        root.add_widget(
            self.make_label("Sen's Pro", 32, BLUE)
        )

        root.add_widget(
            self.make_label("Your Personal Spreadsheet", 14)
        )

        root.add_widget(Widget(size_hint_y=0.3))

        root.add_widget(
            self.make_button(
                "+  New Spreadsheet",
                lambda x: self.new_spreadsheet()
            )
        )

        root.add_widget(
            self.make_button(
                "Open Spreadsheet",
                lambda x: self.open_dialog(),
                GREY
            )
        )

        root.add_widget(
            self.make_button(
                "Share Spreadsheet",
                lambda x: self.share_current(),
                GREY
            )
        )

        root.add_widget(Widget(size_hint_y=1))

        root.add_widget(
            self.make_label("Sen's Pro  |  Version 1.0", 12)
        )

        self.root.clear_widgets()
        self.root.add_widget(root)

        return root

    # ---------------- CREATE SPREADSHEET ----------------

    def new_spreadsheet(self):

        self.cells = {}
        self.filename = None

        self.selected_cell = "A1"

        self.show_editor()

    # ---------------- SPREADSHEET EDITOR ----------------

    def show_editor(self):

        self.cell_buttons = {}

        root = BoxLayout(
            orientation="vertical",
            spacing=dp(5),
            padding=dp(8)
        )

        # Top toolbar

        toolbar = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6)
        )

        toolbar.add_widget(
            self.make_button(
                "Home",
                lambda x: self.show_home(),
                GREY
            )
        )

        toolbar.add_widget(
            self.make_button(
                "Save",
                lambda x: self.save_dialog()
            )
        )

        toolbar.add_widget(
            self.make_button(
                "Share",
                lambda x: self.share_current(),
                GREY
            )
        )

        root.add_widget(toolbar)

        # Cell editor

        editbar = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(5)
        )

        self.cell_name = Label(
            text=self.selected_cell,
            size_hint_x=None,
            width=dp(55),
            color=BLUE,
            bold=True
        )

        self.cell_input = TextInput(
            multiline=False,
            size_hint_x=1,
            background_color=WHITE,
            foreground_color=DARK,
            cursor_color=BLUE,
            font_size=dp(16)
        )

        self.cell_input.text = self.cells.get(
            self.selected_cell, ""
        )

        editbar.add_widget(self.cell_name)
        editbar.add_widget(self.cell_input)

        editbar.add_widget(
            self.make_button(
                "Apply",
                lambda x: self.apply_cell(),
            )
        )

        root.add_widget(editbar)

        # Spreadsheet grid

        outer = ScrollView(
            do_scroll_x=True,
            do_scroll_y=False,
            bar_width=dp(4)
        )

        vertical = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(4)
        )

        grid = GridLayout(
            cols=COLS + 1,
            spacing=dp(1),
            size_hint=(None, None),
            width=CELL_WIDTH * (COLS + 1)
        )

        grid.bind(minimum_height=grid.setter("height"))

        # Column headings

        grid.add_widget(self.header_cell("#"))

        for col in range(COLS):

            letter = string.ascii_uppercase[col]

            grid.add_widget(
                self.header_cell(letter)
            )

        # Data rows

        for row in range(1, ROWS + 1):

            grid.add_widget(
                self.header_cell(str(row))
            )

            for col in range(COLS):

                letter = string.ascii_uppercase[col]
                address = f"{letter}{row}"

                value = self.cells.get(address, "")

                btn = Button(
                    text=value,
                    size_hint=(None, None),
                    size=(CELL_WIDTH, CELL_HEIGHT),
                    background_normal="",
                    background_color=WHITE,
                    color=DARK,
                    font_size=dp(14)
                )

                btn.bind(
                    on_release=lambda instance, a=address:
                    self.select_cell(a)
                )

                self.cell_buttons[address] = btn

                grid.add_widget(btn)

        vertical.add_widget(grid)
        outer.add_widget(vertical)

        root.add_widget(outer)

        self.root.clear_widgets()
        self.root.add_widget(root)

        '''self.root.clear_widgets()

        for widget in root.children[:]:
            root.remove_widget(widget)
            self.root.add_widget(widget)'''
    
    def header_cell(self, text):

        return Label(
            text=text,
            size_hint=(None, None),
            size=(CELL_WIDTH, CELL_HEIGHT),
            color=DARK,
            bold=True,
            font_size=dp(14)
        )

    # ---------------- CELL OPERATIONS ----------------

    def select_cell(self, address):

        self.apply_cell()

        self.selected_cell = address

        self.cell_name.text = address

        self.cell_input.text = self.cells.get(
            address, ""
        )

    def apply_cell(self):

        if not hasattr(self, "cell_input"):
            return

        address = self.selected_cell
        value = self.cell_input.text

        if value.strip():

            self.cells[address] = value

        else:

            self.cells.pop(address, None)

        if address in self.cell_buttons:

            self.cell_buttons[address].text = value

    # ---------------- SAVE SYSTEM ----------------

    def save_dialog(self):

        content = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        name_input = TextInput(
            hint_text="Spreadsheet name",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )

        if self.filename:

            name_input.text = os.path.splitext(
                os.path.basename(self.filename)
            )[0]

        content.add_widget(name_input)

        popup = Popup(
            title="Save Spreadsheet",
            content=content,
            size_hint=(0.85, 0.32)
        )

        content.add_widget(
            self.make_button(
                "Save",
                lambda x: (
                    self.save_file(name_input.text),
                    popup.dismiss()
                )
            )
        )

        popup.open()

    def save_file(self, name):

        self.apply_cell()

        name = name.strip()

        if not name:
            return

        # Prevent path traversal and invalid filenames

        safe_name = "".join(
            c for c in name
            if c.isalnum() or c in " _-"
        ).strip()

        if not safe_name:
            return

        path = os.path.join(
            self.data_dir,
            safe_name + ".senpro"
        )

        document = {
            "format": "senpro",
            "version": 1,
            "name": safe_name,
            "modified": datetime.now().isoformat(),
            "sheets": [
                {
                    "name": "Sheet1",
                    "cells": self.cells
                }
            ]
        }

        try:

            with open(path, "w", encoding="utf-8") as file:

                json.dump(
                    document,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            self.filename = path

            print("SAVED:", path)

        except Exception as error:

            print("SAVE ERROR:", error)

    # ---------------- OPEN SYSTEM ----------------

    def open_dialog(self):

        chooser = FileChooserListView(
            path=self.data_dir,
            filters=["*.senpro"],
            dirselect=False
        )

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )

        layout.add_widget(chooser)

        popup = Popup(
            title="Open Spreadsheet",
            content=layout,
            size_hint=(0.95, 0.85)
        )

        layout.add_widget(
            self.make_button(
                "Open Selected File",
                lambda x: self.load_file(
                    chooser.selection[0],
                    popup
                ) if chooser.selection else None
            )
        )

        popup.open()

    def load_file(self, path, popup=None):

        try:

            # Limit file size before reading

            if os.path.getsize(path) > 5 * 1024 * 1024:
                raise ValueError("File is too large.")

            with open(path, "r", encoding="utf-8") as file:

                document = json.load(file)

            if document.get("format") != "senpro":
                raise ValueError("Invalid Sen's Pro file.")

            if document.get("version") != 1:
                raise ValueError("Unsupported file version.")

            sheets = document.get("sheets")

            if not isinstance(sheets, list) or not sheets:
                raise ValueError("Invalid spreadsheet data.")

            loaded_cells = sheets[0].get("cells", {})

            if not isinstance(loaded_cells, dict):
                raise ValueError("Invalid cell data.")

            # Validate cell addresses and values

            import re

            for address, value in loaded_cells.items():

                if not isinstance(address, str):
                    raise ValueError("Invalid cell address.")

                if not re.fullmatch(
                    r"[A-J](?:[1-9]|[12][0-9]|30)",
                    address
                ):
                    raise ValueError("Cell outside supported grid.")

                if not isinstance(value, str):
                    raise ValueError("Invalid cell value.")

            self.cells = loaded_cells
            self.filename = path

            if popup:
                popup.dismiss()

            self.show_editor()

        except Exception as error:

            print("OPEN ERROR:", error)

    # ---------------- FILE SHARING ----------------


    def share_current(self):

        if not self.filename:
            print("SHARE: Save the spreadsheet first.")
            self.save_dialog()
            return

        self.apply_cell()

        name = os.path.splitext(
            os.path.basename(self.filename)
        )[0]

        self.save_file(name)

        if platform == "android":

            try:
                from jnius import autoclass

                PythonActivity = autoclass(
                    "org.kivy.android.PythonActivity"
                )

                Intent = autoclass(
                    "android.content.Intent"
                )

                ContentValues = autoclass(
                    "android.content.ContentValues"
                )

                MediaStoreDownloads = autoclass(
                    "android.provider.MediaStore$Downloads"
                )

                BuildVersion = autoclass(
                    "android.os.Build$VERSION"
                )

                if BuildVersion.SDK_INT < 29:
                    print(
                        "SHARE ERROR: Android 10 or newer is required."
                    )
                    return

                activity = PythonActivity.mActivity
                resolver = activity.getContentResolver()

                filename = os.path.basename(self.filename)

                values = ContentValues()
                values.put("_display_name", filename)
                values.put("mime_type", "application/octet-stream")
                values.put("relative_path", "Download/SensPro")

                uri = resolver.insert(
                    MediaStoreDownloads.EXTERNAL_CONTENT_URI,
                    values
                )

                if uri is None:
                    raise Exception(
                        "Could not create the shared file."
                    )

                with open(self.filename, "rb") as file:
                    data = file.read()

                output = resolver.openOutputStream(uri)

                if output is None:
                    raise Exception(
                        "Could not open the shared file."
                    )

                try:
                    output.write(bytearray(data))
                    output.flush()
                finally:
                    output.close()

                intent = Intent()
                intent.setAction(Intent.ACTION_SEND)
                intent.setType("application/octet-stream")

                intent.putExtra(
                    Intent.EXTRA_STREAM,
                    uri
                )

                intent.addFlags(
                    Intent.FLAG_GRANT_READ_URI_PERMISSION
                )

                chooser = Intent.createChooser(
                    intent,
                    "Share Sen's Pro Spreadsheet"
                )

                activity.startActivity(chooser)

                print("SHARE: Sharing panel opened.")

            except Exception as e:
                print("SHARE ERROR:", e)

        elif platform == "win":

            print("SHARE: Currently running on Windows.")

        else:

            print("SHARE: Unsupported platform.")

    # ---------------- START ----------------


if __name__ == "__main__":

    SensPro().run()
