

**BIOS X-Ray** is a lightweight, standalone visual firmware inspector for Windows that extracts and renders interactive setup menus directly from raw `.rom`, `.bin`, `.cap`, `.fd`, `.bio`, and `.wph` BIOS images — without flashing hardware or booting heavy virtual machines.

✨ Key Features
- **3 Built-in Parsing Engines:**
  - **UEFI 2.1 – 2.10 HII/IFR Engine:** Parses `EFI_HII_PACKAGE_FORMS` & `EFI_HII_STRING_PACKAGE` (AMI Aptio IV/V, Phoenix SecureCore, modern InsydeH2O) with automatic `LZMA` and `Zstandard` decompression.
  - **EFI 1.10 / Insyde HII 1.0 Engine:** Extracts legacy UEFI setup trees and unlocked hidden tabs (`Power`, `Advanced`) from early InsydeH2O / Compal laptop firmware.
  - **Legacy 16-bit CMOS Engine:** Scans classic `Award Modular BIOS`, `AMIBIOS8`, and `PhoenixBIOS 4.0` images.
- **Auto BIOS Color Detection:** Automatically switches the screen theme to match the detected firmware era (`Modern Dark UEFI`, `Insyde Classic Blue`, or `Legacy CMOS Blue`).
- **4-Zone Layout & Corrupted Dump Protection:** Displays file metadata, firmware architecture passport, live menu screen, and diagnostics log. If a damaged or non-BIOS file is loaded, the screen switches to `NO SIGNAL` with an exact error code (`ERR 0x01 – 0x05`).
- **Bilingual UI (`EN / RU`) & Full Keyboard Navigation:** Navigate tabs with `← / →`, move with `↑ / ↓`, enter submenus or toggle values with `Enter`, and return with `Esc`.

🚀 Quick Start
1. Download **`BIOS_X-Ray.exe`** from the **[Releases](../../releases)** on GitHub.
2. Click **Open BIOS** and select any `.rom`, `.bin`, `.cap`, `.fd`, `.bio`, or `.wph` image.
3. Inspect visible and unlocked tabs, submenu trees, and `VarOffset` addresses safely offline.
