import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sqlite3
import shutil
from validators import (
    check_room_number, check_switch_number, check_port_number,
    check_dc_number, check_corridor_number, check_floor_number
)
from lang import get_text
import logging

logging.basicConfig(
    filename=os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "itsearch.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class Room:
    def __init__(self, id, room_number, switch_number, port_number,
                 data_center_number, corridor, floor, photo_path):
        self.id = id
        self.room_number = room_number
        self.switch_number = switch_number
        self.port_number = port_number
        self.data_center_number = data_center_number
        self.corridor = corridor
        self.floor = floor
        self.photo_path = photo_path


class BaseForm(ttk.Frame):
    def __init__(self, parent, db_name, custom_font, title_font):
        super().__init__(parent)
        self.db_name = db_name
        self.custom_font = custom_font
        self.title_font = title_font

    def show_error(self, message):
        messagebox.showerror(get_text("en", "error"), message)
        logging.error(f"Error displayed: {message}")

    def show_info(self, message):
        messagebox.showinfo(get_text("en", "success"), message)
        logging.info(f"Info displayed: {message}")


class RoomEditForm(BaseForm):
    def __init__(self, parent, db_name, custom_font, title_font, room,
                 language, conn, app):
        super().__init__(parent, db_name, custom_font, title_font)
        self.room = room
        self.language = language
        self.conn = conn
        self.app = app  # Reference to DataCenterApp
        self.entries = {}
        self.photo_path = tk.StringVar(value=room.photo_path or "")
        self.pack(fill="both", expand=True, padx=10, pady=10)
        self.create_widgets()
        logging.info("RoomEditForm initialized")

    def create_widgets(self):
        try:
            form_frame = ttk.LabelFrame(
                self,
                text=get_text(self.language, "edit_room"),
                padding=10
            )
            form_frame.pack(fill="both", expand=True)

            # Condition label (dynamic, shown on focus)
            self.condition_label = ttk.Label(
                form_frame,
                text="",
                font=self.custom_font,
                foreground="#2E7D32",
                background="white",
                padding=(0, 5)
            )
            self.condition_label.grid(row=0, column=0, columnspan=3, pady=5)

            condition_texts = {
                "room_number": "110-679" if self.language == "en" else "۱۱۰-۶۷۹",
                "switch_number": "Non-empty, unique with Port" if self.language == "en" else "غیرخالی، غیرتکراری با پورت",
                "port_number": "1-48" if self.language == "en" else "۱-۴۸",
                "data_center_number": "1-9" if self.language == "en" else "۱-۹",
                "corridor": "1-7" if self.language == "en" else "۱-۷",
                "floor": "1-6" if self.language == "en" else "۱-۶",
            }

            fields = [
                ("floor", check_floor_number, "floor", str(self.room.floor)),
                ("corridor", check_corridor_number,
                 "corridor", str(self.room.corridor)),
                ("room_number", check_room_number,
                 "room_number", self.room.room_number),
                ("switch_number", check_switch_number,
                 "switch_number", str(self.room.switch_number)),
                ("port_number", check_port_number,
                 "port_number", str(self.room.port_number)),
                ("data_center_number", check_dc_number,
                 "data_center_number", self.room.data_center_number or ""),
            ]

            for idx, (field, validator, label_key, value) in enumerate(fields):
                label = ttk.Label(
                    form_frame,
                    text=get_text(self.language, label_key),
                    font=self.custom_font
                )
                label.grid(row=idx*2+1, column=1, padx=5, pady=5, sticky="e")
                entry = ttk.Entry(form_frame, font=self.custom_font)
                entry.insert(0, value)
                entry.grid(row=idx*2+1, column=0, padx=5, pady=5, sticky="ew")
                self.entries[field] = entry
                error_label = ttk.Label(
                    form_frame,
                    text="",
                    foreground="red",
                    font=("Arial", 10)
                )
                error_label.grid(row=idx*2+2, column=0,
                                 columnspan=2, sticky="w")
                self.entries[f"{field}_error"] = error_label
                entry.bind("<FocusIn>", lambda e,
                           f=field: self.show_condition(f, condition_texts))
                entry.bind("<FocusOut>", lambda e: self.clear_condition())
                logging.info(f"Added binding for field {field}")

            photo_label = ttk.Label(
                form_frame,
                text=get_text(self.language, "photo_path"),
                font=self.custom_font
            )
            photo_label.grid(row=len(fields)*2+1, column=1,
                             padx=5, pady=5, sticky="e")
            photo_entry = ttk.Entry(
                form_frame,
                textvariable=self.photo_path,
                font=self.custom_font
            )
            photo_entry.grid(row=len(fields)*2+1, column=0,
                             padx=5, pady=5, sticky="ew")
            photo_button = ttk.Button(
                form_frame,
                text=get_text(self.language, "select_photo"),
                style="Primary.TButton",
                command=self.select_photo
            )
            photo_button.grid(row=len(fields)*2+1, column=2, padx=5, pady=5)

            buttons_frame = ttk.Frame(form_frame)
            buttons_frame.grid(row=len(fields)*2+2,
                               column=0, columnspan=3, pady=10)

            submit_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "submit"),
                style="Success.TButton",
                command=self.submit
            )
            submit_button.pack(side="left", padx=5)

            cancel_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "cancel"),
                style="Danger.TButton",
                command=self.cancel_edit
            )
            cancel_button.pack(side="left", padx=5)

            form_frame.grid_columnconfigure(0, weight=1)
            form_frame.grid_columnconfigure(1, weight=1)
            logging.info("RoomEditForm widgets created successfully")
        except Exception as e:
            logging.error(f"Failed to create RoomEditForm widgets: {str(e)}")
            raise

    def show_condition(self, field, condition_texts):
        self.condition_label.configure(text=condition_texts[field])

    def clear_condition(self):
        self.condition_label.configure(text="")

    def select_photo(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg")]
        )
        if file_path:
            photo_dir = r"D:\phthon\it8\photos"
            os.makedirs(photo_dir, exist_ok=True)
            file_name = os.path.basename(file_path)
            new_path = os.path.join(photo_dir, file_name)
            shutil.copy(file_path, new_path)
            self.photo_path.set(new_path)
            logging.info(f"Photo selected: {new_path}")

    def cancel_edit(self):
        try:
            self.destroy()  # Destroy only the RoomEditForm
            if hasattr(self.app, 'menu_button'):
                self.app.menu_button.configure(
                    state="normal")  # Re-enable menu
            logging.info("Edit form cancelled")
        except Exception as e:
            logging.error(f"Failed to cancel edit: {str(e)}")

    def submit(self):
        try:
            data = {
                key: self.entries[key].get().strip()
                for key in [
                    "room_number", "switch_number", "port_number",
                    "data_center_number", "corridor", "floor"
                ]
            }
            data["photo_path"] = self.photo_path.get().strip()
            required_fields = [
                "room_number", "switch_number", "port_number", "corridor", "floor"
            ]

            for field in required_fields + ["data_center_number"]:
                self.entries[f"{field}_error"].config(text="")

            errors = []
            if not all(data[field] for field in required_fields):
                errors.append(
                    (None, get_text(self.language, "fill_all_fields")))
            else:
                valid, error = check_room_number(
                    data["room_number"], data["floor"], data["corridor"],
                    self.language
                )
                if not valid:
                    errors.append(("room_number", error))
                valid, error = check_switch_number(
                    data["switch_number"], self.language
                )
                if not valid:
                    errors.append(("switch_number", error))
                valid, error = check_port_number(
                    data["port_number"], self.language)
                if not valid:
                    errors.append(("port_number", error))
                if data["data_center_number"]:
                    valid, error = check_dc_number(
                        data["data_center_number"], self.language
                    )
                    if not valid:
                        errors.append(("data_center_number", error))
                valid, error = check_corridor_number(
                    data["corridor"], self.language
                )
                if not valid:
                    errors.append(("corridor", error))
                valid, error = check_floor_number(data["floor"], self.language)
                if not valid:
                    errors.append(("floor", error))
                if data["photo_path"] and not os.path.exists(data["photo_path"]):
                    errors.append((
                        "photo_path",
                        get_text(self.language, "invalid_photo_path")
                    ))

            if errors:
                for field, error in errors:
                    if field:
                        self.entries[f"{field}_error"].config(text=error)
                    else:
                        self.show_error(error)
                return

            cursor = self.conn.cursor()
            if data["room_number"] != self.room.room_number:
                cursor.execute(
                    "SELECT COUNT(*) FROM rooms WHERE room_number = ?",
                    (data["room_number"],)
                )
                count = cursor.fetchone()[0]
                if count >= 10:
                    error_msg = get_text(
                        self.language, "max_entries_exceeded"
                    ).format(data["room_number"])
                    self.entries["room_number_error"].config(text=error_msg)
                    return

            cursor.execute(
                """
                SELECT room_number FROM rooms
                WHERE switch_number = ? AND port_number = ? AND id != ?
                """,
                (data["switch_number"], data["port_number"], self.room.id)
            )
            result = cursor.fetchone()
            if result:
                error_msg = get_text(
                    self.language, "switch_port_duplicate"
                ).format(data["switch_number"], data["port_number"], result[0])
                self.entries["switch_number_error"].config(text=error_msg)
                return

            cursor.execute(
                """
                UPDATE rooms SET
                    room_number = ?, switch_number = ?, port_number = ?,
                    data_center_number = ?, corridor = ?, floor = ?,
                    photo_path = ?
                WHERE id = ?
                """,
                (
                    data["room_number"],
                    data["switch_number"],
                    int(data["port_number"]),
                    data["data_center_number"] or None,
                    int(data["corridor"]),
                    int(data["floor"]),
                    data["photo_path"] or None,
                    self.room.id,
                )
            )
            self.conn.commit()
            self.show_info(get_text(self.language, "room_updated"))
            self.destroy()  # Destroy only the RoomEditForm
            if hasattr(self.app, 'menu_button'):
                self.app.menu_button.configure(
                    state="normal")  # Re-enable menu
            logging.info("Room updated successfully")
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                cursor = self.conn.cursor()
                cursor.execute(
                    """
                    SELECT room_number FROM rooms
                    WHERE switch_number = ? AND port_number = ? AND id != ?
                    """,
                    (data["switch_number"], data["port_number"], self.room.id)
                )
                existing_room = cursor.fetchone()[0]
                error_msg = get_text(
                    self.language, "switch_port_duplicate"
                ).format(data["switch_number"], data["port_number"], existing_room)
                self.entries["switch_number_error"].config(text=error_msg)
            else:
                self.show_error(
                    get_text(self.language, "db_error").format(str(e))
                )
            logging.error(f"Database error during submit: {str(e)}")
        except ValueError as e:
            self.show_error(get_text(self.language, "numeric_input_required"))
            logging.error(f"Value error during submit: {str(e)}")
        except Exception as e:
            self.show_error(get_text(self.language, "db_error").format(str(e)))
            logging.error(f"Unexpected error during submit: {str(e)}")
