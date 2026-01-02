"""Handles modification of Raspberry Pi boot configuration."""

import os
import shutil
from datetime import datetime
from typing import Optional


def create_backup(config_path: str) -> str:
    """Create a backup of config.txt before modification."""
    backup_dir = os.path.dirname(config_path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_dir, f"config.txt.backup_{timestamp}")
    shutil.copy2(config_path, backup_path)
    return backup_path


def enable_usb_boot(config_path: str, create_backup_file: bool = True) -> tuple[bool, Optional[str]]:
    """
    Enable USB boot mode in the Raspberry Pi config.txt.
    
    This adds program_usb_boot_mode=1 which will set the OTP bit
    on Raspberry Pi 3 (and Pi 2 v1.2) to permanently enable USB boot.
    
    For Pi 4/5, USB boot is handled by the EEPROM bootloader and
    this setting is not needed, but it won't cause issues.
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        # Read current config
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already enabled
        if "program_usb_boot_mode=1" in content:
            return True, "USB boot mode is already enabled in config.txt"
        
        # Create backup if requested
        backup_path = None
        if create_backup_file:
            backup_path = create_backup(config_path)
        
        # Add USB boot mode setting
        lines = content.rstrip('\n').split('\n')
        
        # Find a good place to add it - after any existing boot settings or at the end
        usb_boot_line = "program_usb_boot_mode=1"
        usb_boot_comment = "# Enable USB boot mode (sets OTP bit on Pi 3/2 v1.2)"
        
        # Check if there's already a commented out version
        new_lines = []
        found_commented = False
        
        for line in lines:
            # Replace commented out version with enabled version
            if line.strip().startswith('#') and 'program_usb_boot_mode' in line:
                new_lines.append(usb_boot_comment)
                new_lines.append(usb_boot_line)
                found_commented = True
            else:
                new_lines.append(line)
        
        # If not found, add at the end
        if not found_commented:
            new_lines.append('')
            new_lines.append(usb_boot_comment)
            new_lines.append(usb_boot_line)
        
        # Write updated config
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(new_lines) + '\n')
        
        message = "USB boot mode enabled successfully"
        if backup_path:
            message += f"\nBackup saved to: {os.path.basename(backup_path)}"
        
        return True, message
        
    except PermissionError:
        return False, "Permission denied. Try running as Administrator."
    except Exception as e:
        return False, f"Error enabling USB boot: {str(e)}"


def get_config_info(config_path: str) -> dict:
    """Get relevant boot configuration information."""
    info = {
        'usb_boot_enabled': False,
        'hdmi_settings': [],
        'overclock_settings': [],
        'other_settings': []
    }
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                if 'program_usb_boot_mode=1' in line:
                    info['usb_boot_enabled'] = True
                elif 'hdmi' in line.lower():
                    info['hdmi_settings'].append(line)
                elif any(x in line.lower() for x in ['arm_freq', 'over_voltage', 'gpu_freq']):
                    info['overclock_settings'].append(line)
    except Exception:
        pass
    
    return info
