from lang import get_text


def check_room_number(room_number, floor=None, corridor=None, language="en"):
    """Validate room number (3 digits, 100-679, matches floor/corridor if provided)."""
    if not room_number:
        return False, get_text(language, "room_number_empty")
    if not room_number.isdigit() or len(room_number) != 3:
        return False, get_text(language, "must_be_three_digits")
    num = int(room_number)
    if not (100 <= num <= 679):
        return False, get_text(language, "room_number_range")
    if floor and corridor:
        if not (floor.isdigit() and corridor.isdigit()):
            return False, get_text(language, "must_be_numeric")
        if room_number[0] != floor:
            return False, get_text(language, "room_floor_mismatch")
        if room_number[1] != corridor:
            return False, get_text(language, "room_corridor_mismatch")
    return True, ""


def check_switch_number(switch_number, language="en"):
    """Validate switch number (numeric only)."""
    if not switch_number:
        return False, get_text(language, "switch_number_empty")
    if not switch_number.isdigit():
        return False, get_text(language, "must_be_numeric")
    return True, ""


def check_port_number(port_number, language="en"):
    """Validate port number (1-48)."""
    if not port_number:
        return False, get_text(language, "port_number_empty")
    if not port_number.isdigit():
        return False, get_text(language, "must_be_numeric")
    num = int(port_number)
    if not (1 <= num <= 48):
        return False, get_text(language, "port_number_range")
    return True, ""


def check_dc_number(dc_number, language="en"):
    """Validate data center number (1-9, optional)."""
    if not dc_number:
        return True, ""
    if not dc_number.isdigit():
        return False, get_text(language, "must_be_numeric")
    num = int(dc_number)
    if not (1 <= num <= 9):
        return False, get_text(language, "dc_number_range")
    return True, ""


def check_corridor_number(corridor, language="en"):
    """Validate corridor number (1-7)."""
    if not corridor:
        return False, get_text(language, "corridor_empty")
    if not corridor.isdigit():
        return False, get_text(language, "must_be_numeric")
    num = int(corridor)
    if not (1 <= num <= 7):
        return False, get_text(language, "corridor_range")
    return True, ""


def check_floor_number(floor, language="en"):
    """Validate floor number (1-6)."""
    if not floor:
        return False, get_text(language, "floor_empty")
    if not floor.isdigit():
        return False, get_text(language, "must_be_numeric")
    num = int(floor)
    if not (1 <= num <= 6):
        return False, get_text(language, "floor_range")
    return True, ""
