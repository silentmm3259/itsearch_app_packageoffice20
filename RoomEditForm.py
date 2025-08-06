import sqlite3
from tkinter import ttk, filedialog, messagebox
from tkinter.font import Font
from PIL import Image, ImageTk
from forms import BaseForm, ToolTip, Room
from lang import get_text
from validators import (
    check_room_number,
    check_switch_number,
    check_port_number,
    check_dc_number,
    check_corridor_number,
    check_floor_number
)
from config import Config

logger = Config.setup_logging("room_edit.log")

class RoomEditForm(BaseForm):
    """
    Form for editing existing room information.
    """
    def __init__(self, parent, db_name: str, custom_font: Font, title_font: Font,
                 room: Room, language: str, conn: sqlite3.Connection):
        """
        Initialize the RoomEditForm.

        Args:
            parent: Parent widget.
            db_name (str): Database file path.
            custom_font (Font): Font for entries and labels.
            title_font (Font): Font for titles.
            room (Room): Room object to edit.
            language (str): Language code ('en' or 'fa').
            conn (sqlite3.Connection): Database connection.
        """
        super().__init__(parent, db_name, custom_font, title_font)
        self.language = language
        self.conn = conn
        self.room = room
        self.photo_path = room.photo_path
        self.photo_label = None
        self.photo_image = None
        logger.info(f"RoomEditForm initialized for room ID {room.id}")
        try:
            self.create_form()
        except Exception as e:
            self.show_error(get_text(self.language, "form_render_error").format(str(e)))
            logger.error(f"Failed to initialize RoomEditForm: {str(e)}")

    def create_form(self) -> None:
        """
        Create the room edit form with pre-filled fields.
        """
        form_frame = ttk.LabelFrame(
            self.parent,
            text=get_text(self.language, "edit_room_info"),
            padding=15
        )
        form_frame.pack(fill="both", expand=True, padx=15, pady=10)
        ttk.Label(
            form_frame,
            text=get_text(self.language, "edit_room_info"),
            font=self.title_font
        ).grid(row=0, column=0, columnspan=2, pady=10)
        vcmd = (
            self.parent.winfo_toplevel().register(self.validate_number_input),
            "%P"
        )
        fields = [
            ("room_number", "tooltip_room_number", True, vcmd, str(self.room.room_number)),
            ("switch_number", "tooltip_switch_number", True, None, self.room.switch_number),
            ("port_number", "tooltip_port_number", True, vcmd, str(self.room.port_number)),
            ("data_center_number", "tooltip_dc_number", False, None, self.room.data_center_number or ""),
            ("corridor", "tooltip_corridor", True, vcmd, str(self.room.corridor)),
            ("floor", "tooltip_floor", True, vcmd, str(self.room.floor)),
        ]
        for idx, (field, tooltip_key, required, validate_cmd, default) in enumerate(fields):
            label_text = get_text(self.language, field)
            ttk.Label(
                form_frame,
                text=label_text,
                font=self.custom_font
            ).grid(row=idx + 1, column=1, sticky="e", padx=15, pady=10)
            entry = ttk.Entry(
                form_frame,
                font=self.custom_font,
                width=20,
                validate="key" if validate_cmd else None,
                validatecommand=validate_cmd
            )
            entry.grid(row=idx + 1, column=0, sticky="ew", padx=15, pady=10)
            entry.insert(0, default)
            self.entries[label_text] = entry
            ToolTip(entry, get_text(self.language, tooltip_key))
        ttk.Button(
            form_frame,
            text=get_text(self.language, "upload_photo"),
            command=self.upload_photo,
            style="primary.TButton"
        ).grid(row=len(fields) + 1, column=0, sticky="ew", padx=15, pady=10)
        self.photo_label = ttk.Label(
            form_frame,
            text=self.photo_path or "",
            font=self.custom_font
        )
        self.photo_label.grid(row=len(fields) + 2, column=0, columnspan=2, pady=10)
        if self.photo_path:
            try:
                img = Image.open(self.photo_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                self.photo_label.config(image=photo)
                self.photo_label.image = photo
                self.photo_image = photo
            except Exception as e:
                logger.error(f"Failed to load photo: {str(e)}")
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=len(fields) + 3, column=0, columnspan=2, pady=10, sticky="ew")
        ttk.Button(
            button_frame,
            text=get_text(self.language, "save_data"),
            command=self.save_room_data,
            style="primary.TButton"
        ).pack(side="right", padx=5)
        ttk.Button(
            button_frame,
            text=get_text(self.language, "clear_form"),
            command=self.clear_fields,
            style="primary.TButton"
        ).pack(side="right", padx=5)
        form_frame.grid_columnconfigure(0, weight=1)
        self.parent.winfo_toplevel().bind('<Return>', lambda e: self.save_room_data())
        self.parent.update()
        logger.info("RoomEditForm created successfully")

    def validate_number_input(self, value: str) -> bool:
        """
        Validate that input is a number or empty.

        Args:
            value (str): Input value to validate.

        Returns:
            bool: True if valid, False otherwise.
        """
        return value.isdigit() or value == ""

    def upload_photo(self) -> None:
        """Open a file dialog to upload a new photo."""
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if file_path:
            try:
                img = Image.open(file_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                self.photo_label.config(image=photo, text=file_path)
                self.photo_label.image = photo
                self.photo_path = file_path
                self.photo_image = photo
                logger.info(f"Photo uploaded: {file_path}")
            except Exception as e:
                self.show_error(get_text(self.language, "error").format(str(e)))
                logger.error(f"Photo upload failed: {str(e)}")

    def save_room_data(self) -> None:
        """Validate and update room data in the database."""
        try:
            data = {
                "room_number": self.entries.get(
                    get_text(self.language, "room_number"), ""
                ).get().strip(),
                "switch_number": self.entries.get(
                    get_text(self.language, "switch_number"), ""
                ).get().strip(),
                "port_number": self.entries.get(
                    get_text(self.language, "port_number"), ""
                ).get().strip(),
                "data_center_number": self.entries.get(
                    get_text(self.language, "data_center_number"), ""
                ).get().strip(),
                "corridor": self.entries.get(
                    get_text(self.language, "corridor"), ""
                ).get().strip(),
                "floor": self.entries.get(
                    get_text(self.language, "floor"), ""
                ).get().strip(),
            }
            logger.info(f"Attempting to update room data: {data}")
            required_fields = [
                "room_number", "switch_number", "port_number", "corridor", "floor"
            ]
            if not all(data[field] for field in required_fields):
                self.show_error(get_text(self.language, "required_fields"))
                logger.error("Save failed: missing required fields")
                return
            validations = [
                (check_room_number, data["room_number"], "room_number"),
                (check_switch_number, data["switch_number"], "switch_number"),
                (check_port_number, data["port_number"], "port_number"),
                (check_dc_number, data["data_center_number"], "data_center_number"),
                (check_corridor_number, data["corridor"], "corridor"),
                (check_floor_number, data["floor"], "floor"),
            ]
            for validate_func, value, field in validations:
                valid, error = validate_func(value)
                if not valid:
                    self.show_error(
                        get_text(self.language, "invalid_input").format(
                            get_text(self.language, field), error
                        )
                    )
                    logger.error(f"Validation failed for {field}: {error}")
                    return
            room_number = int(data["room_number"])
            corridor = int(data["corridor"])
            floor = int(data["floor"])
            thousands_digit = (room_number // 1000) % 10
            hundreds_digit = (room_number // 100) % 10
            if thousands_digit != floor:
                self.show_error(
                    get_text(self.language, "room_floor_mismatch").format(
                        thousands_digit, floor
                    )
                )
                logger.error(
                    f"Room floor mismatch: thousands digit {thousands_digit} != floor {floor}"
                )
                return
            if hundreds_digit != corridor:
                self.show_error(
                    get_text(self.language, "room_corridor_mismatch").format(
                        hundreds_digit, corridor
                    )
                )
                logger.error(
                    f"Room corridor mismatch: hundreds digit {hundreds_digit} != corridor {corridor}"
                )
                return
            cursor = self.conn.cursor()
            if data["room_number"] != str(self.room.room_number):
                cursor.execute(
                    "SELECT COUNT(*) FROM rooms WHERE room_number = ? AND id != ?",
                    (data["room_number"], self.room.id)
                )
                if cursor.fetchone()[0] > 0:
                    self.show_error(
                        get_text(self.language, "room_exists").format(data["room_number"])
                    )
                    logger.error(f"Room {data['room_number']} already exists")
                    return
            if (data["switch_number"] != self.room.switch_number or
                    data["port_number"] != str(self.room.port_number)):
                cursor.execute(
                    "SELECT COUNT(*) FROM rooms WHERE switch_number = ? AND port_number = ? AND id != ?",
                    (data["switch_number"], data["port_number"], self.room.id)
                )
                if cursor.fetchone()[0] > 0:
                    self.show_error(
                        get_text(self.language, "switch_port_exists").format(
                            data["switch_number"], data["port_number"]
                        )
                    )
                    logger.error(
                        f"Switch {data['switch_number']} and port {data['port_number']} already exists"
                    )
                    return
            cursor.execute("""
                UPDATE rooms
                SET room_number = ?, switch_number = ?, port_number = ?,
                    data_center_number = ?, corridor = ?, floor = ?, photo_path = ?
                WHERE id = ?
            """, (
                data["room_number"],
                data["switch_number"],
                data["port_number"],
                data["data_center_number"] or None,
                data["corridor"],
                data["floor"],
                self.photo_path,
                self.room.id
            ))
            self.conn.commit()
            self.show_info(get_text(self.language, "data_saved"))
            logger.info(f"Room ID {self.room.id} updated successfully")
            self.parent.destroy()
        except sqlite3.Error as e:
            self.show_error(get_text(self.language, "db_error").format(str(e)))
            logger.error(f"Database error during save: {str(e)}")
        except Exception as e:
            self.show_error(get_text(self.language, "error").format(str(e)))
            logger.error(f"Save failed: {str(e)}")

    def clear_fields(self) -> None:
        """Reset fields to original room data."""
        self.entries.get(
            get_text(self.language, "room_number")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "room_number")
        ).insert(0, str(self.room.room_number))
        self.entries.get(
            get_text(self.language, "switch_number")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "switch_number")
        ).insert(0, self.room.switch_number)
        self.entries.get(
            get_text(self.language, "port_number")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "port_number")
        ).insert(0, str(self.room.port_number))
        self.entries.get(
            get_text(self.language, "data_center_number")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "data_center_number")
        ).insert(0, self.room.data_center_number or "")
        self.entries.get(
            get_text(self.language, "corridor")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "corridor")
        ).insert(0, str(self.room.corridor))
        self.entries.get(
            get_text(self.language, "floor")
        ).delete(0, tk.END)
        self.entries.get(
            get_text(self.language, "floor")
        ).insert(0, str(self.room.floor))
        self.photo_path = self.room.photo_path
        if self.photo_path:
            try:
                img = Image.open(self.photo_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                self.photo_label.config(image=photo, text=self.photo_path)
                self.photo_label.image = photo
                self.photo_image = photo
            except Exception as e:
                self.photo_label.config(image="", text="")
                logger.error(f"Failed to reload photo: {str(e)}")
        else:
            self.photo_label.config(image="", text="")
        logger.info("Room edit form fields reset")
        