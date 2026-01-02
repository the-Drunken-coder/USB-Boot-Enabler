"""Command-line interface for USB Boot Enabler."""

import sys
from .drive_detector import detect_raspberry_pi_drives, RaspberryPiDrive
from .boot_config import enable_usb_boot


def print_header():
    """Print the application header."""
    print("\n" + "=" * 60)
    print("  Raspberry Pi USB Boot Enabler")
    print("=" * 60)
    print()


def print_drive_info(idx: int, drive: RaspberryPiDrive):
    """Print information about a detected drive."""
    status = "✓ USB Boot Enabled" if drive.usb_boot_enabled else "✗ USB Boot Not Enabled"
    model = drive.pi_model or "Unknown model"
    
    print(f"  [{idx}] Drive {drive.drive_letter}: - {drive.label}")
    print(f"      Model: {model}")
    print(f"      Status: {status}")
    print()


def select_drive(drives: list[RaspberryPiDrive]) -> RaspberryPiDrive | None:
    """Allow user to select a drive from the list."""
    while True:
        try:
            choice = input("Select a drive number (or 'q' to quit): ").strip().lower()
            
            if choice == 'q':
                return None
            
            idx = int(choice)
            if 1 <= idx <= len(drives):
                return drives[idx - 1]
            else:
                print(f"Please enter a number between 1 and {len(drives)}")
        except ValueError:
            print("Invalid input. Please enter a number or 'q' to quit.")


def confirm_action(drive: RaspberryPiDrive) -> bool:
    """Confirm the user wants to enable USB boot on the selected drive."""
    print(f"\nYou selected: Drive {drive.drive_letter}: ({drive.label})")
    
    if drive.usb_boot_enabled:
        print("\nUSB boot is already enabled on this drive.")
        return False
    
    print("\nThis will modify config.txt to add: program_usb_boot_mode=1")
    print("\nWARNING: On Raspberry Pi 3 and Pi 2 v1.2, this sets a permanent")
    print("OTP (One-Time Programmable) bit that cannot be undone!")
    print("The Pi will then always try USB boot after SD card boot fails.")
    print()
    
    response = input("Do you want to continue? (yes/no): ").strip().lower()
    return response in ('yes', 'y')


def run():
    """Main entry point for the CLI."""
    print_header()
    
    print("Scanning for Raspberry Pi OS drives...")
    drives = detect_raspberry_pi_drives()
    
    if not drives:
        print("\nNo Raspberry Pi OS drives detected.")
        print("\nMake sure:")
        print("  - The SD card/USB drive is inserted")
        print("  - It has Raspberry Pi OS flashed on it")
        print("  - The boot partition is accessible")
        print()
        return
    
    print(f"\nFound {len(drives)} Raspberry Pi OS drive(s):\n")
    
    for idx, drive in enumerate(drives, 1):
        print_drive_info(idx, drive)
    
    # Let user select a drive
    selected = select_drive(drives)
    
    if not selected:
        print("\nExiting.")
        return
    
    # Confirm action
    if not confirm_action(selected):
        print("\nOperation cancelled.")
        return
    
    # Enable USB boot
    print("\nEnabling USB boot...")
    success, message = enable_usb_boot(selected.config_path)
    
    if success:
        print(f"\n✓ {message}")
        print("\nNext steps:")
        print("  1. Safely eject the drive")
        print("  2. Insert it into your Raspberry Pi")
        print("  3. Boot the Pi - the OTP bit will be set")
        print("  4. After that, the Pi can boot from USB devices")
    else:
        print(f"\n✗ {message}")
        sys.exit(1)
    
    print()


if __name__ == "__main__":
    run()
