"""
lcd_buzzer.py
LCD (I2C 16×2) + Buzzer helper module for Raspberry Pi 5

Provides:
    init_lcd()          → initialize LCD and return lcd object
    lcd_write(text)     → write text to line 1 or line 2
    beep(duration)      → buzzer feedback

Designed for:
    - PCF8574-based 16×2 I2C LCD
    - Active buzzer on GPIO pin
    - Works with RPi.GPIO and I2C bus

This file is imported by attendance_taker.py and other scripts.
"""

import time
import RPi.GPIO as GPIO
from RPLCD.i2c import CharLCD

# -------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------

# Change if your LCD has a different I2C address (commonly 0x27 or 0x3F)
I2C_ADDRESS = 0x27

# LCD dimension
LCD_COLS = 16
LCD_ROWS = 2

# Buzzer GPIO pin (same as attendance_taker.py)
BUZZER_PIN = 18


# -------------------------------------------------------
# LCD INITIALIZATION
# -------------------------------------------------------
def init_lcd():
    """
    Initializes the I2C LCD and returns the lcd object.
    Must be called once in main script.
    """
    lcd = CharLCD(
        i2c_expander="PCF8574",
        address=I2C_ADDRESS,
        port=1,
        cols=LCD_COLS,
        rows=LCD_ROWS,
        charmap="A02",
        auto_linebreaks=False
    )

    lcd.clear()
    lcd.write_string("System Ready")
    time.sleep(1)
    lcd.clear()

    # Init Buzzer
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUZZER_PIN, GPIO.OUT)

    return lcd


# -------------------------------------------------------
# LCD PRINT FUNCTION
# -------------------------------------------------------
def lcd_write(text, line=1):
    """
    Writes text to LCD on line 1 or 2.
    line=1 → top row
    line=2 → bottom row
    """
    if line not in [1, 2]:
        line = 1

    # Calculate row position
    row_position = 0 if line == 1 else 1

    # Clear that specific line
    lcd_object.cursor_pos = (row_position, 0)
    lcd_object.write_string(" " * LCD_COLS)

    # Write new text
    lcd_object.cursor_pos = (row_position, 0)
    lcd_object.write_string(text[:LCD_COLS])  # prevent overflow


# -------------------------------------------------------
# BUZZER BEEP
# -------------------------------------------------------
def beep(duration=0.1):
    """
    Triggers buzzer beep for the given duration.
    """
    GPIO.output(BUZZER_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(BUZZER_PIN, GPIO.LOW)


# -------------------------------------------------------
# STORE LCD INSTANCE GLOBALLY
# (This makes lcd_write work after init_lcd)
# -------------------------------------------------------
lcd_object = None

def _store_lcd_instance(lcd):
    """
    Saves lcd instance globally.
    Called inside init_lcd().
    """
    global lcd_object
    lcd_object = lcd


# Patch init_lcd to auto-store
_original_init = init_lcd

def init_lcd():
    lcd = _original_init()
    _store_lcd_instance(lcd)
    return lcd
