"""Detects drives with Raspberry Pi OS installed."""

import os
import string
from dataclasses import dataclass
from typing import Optional


@dataclass
class RaspberryPiDrive:
    """Represents a detected Raspberry Pi OS drive."""
    drive_letter: str
    label: str
    pi_model: Optional[str]
    config_path: str
    usb_boot_enabled: bool


def get_available_drives() -> list[str]:
    """Get all available drive letters on Windows."""
    drives = []
    for letter in string.ascii_uppercase:
        drive_path = f"{letter}:\\"
        if os.path.exists(drive_path):
            drives.append(drive_path)
    return drives


def is_raspberry_pi_boot_drive(drive_path: str) -> bool:
    """Check if a drive is a Raspberry Pi OS boot partition."""
    # Check for characteristic Raspberry Pi boot files
    required_files = ["config.txt", "cmdline.txt"]
    optional_files = ["kernel.img", "kernel7.img", "kernel8.img", "start.elf", "bootcode.bin"]
    
    # Must have config.txt and cmdline.txt
    for f in required_files:
        if not os.path.isfile(os.path.join(drive_path, f)):
            return False
    
    # Should have at least one of the optional boot files
    has_optional = any(
        os.path.isfile(os.path.join(drive_path, f)) 
        for f in optional_files
    )
    
    return has_optional


def detect_pi_model(drive_path: str) -> Optional[str]:
    """Attempt to detect which Pi model the OS is for."""
    kernel_files = {
        "kernel8.img": "Pi 4/5 (64-bit)",
        "kernel7l.img": "Pi 4 (32-bit)",
        "kernel7.img": "Pi 2/3 (32-bit)",
        "kernel.img": "Pi 1/Zero",
    }
    
    for kernel_file, model in kernel_files.items():
        if os.path.isfile(os.path.join(drive_path, kernel_file)):
            return model
    
    return None


def get_drive_label(drive_path: str) -> str:
    """Get the volume label of a drive."""
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        volume_name = ctypes.create_unicode_buffer(1024)
        kernel32.GetVolumeInformationW(
            drive_path,
            volume_name,
            ctypes.sizeof(volume_name),
            None, None, None, None, 0
        )
        return volume_name.value or "Unlabeled"
    except Exception:
        return "Unknown"


def check_usb_boot_enabled(config_path: str) -> bool:
    """Check if USB boot is already enabled in config.txt."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
            # Check for the USB boot mode setting
            return "program_usb_boot_mode=1" in content
    except Exception:
        return False


def detect_raspberry_pi_drives() -> list[RaspberryPiDrive]:
    """Detect all drives with Raspberry Pi OS installed."""
    pi_drives = []
    
    for drive_path in get_available_drives():
        if is_raspberry_pi_boot_drive(drive_path):
            config_path = os.path.join(drive_path, "config.txt")
            pi_drives.append(RaspberryPiDrive(
                drive_letter=drive_path[0],
                label=get_drive_label(drive_path),
                pi_model=detect_pi_model(drive_path),
                config_path=config_path,
                usb_boot_enabled=check_usb_boot_enabled(config_path)
            ))
    
    return pi_drives
