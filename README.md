God of War: Sons of Sparta — PS4 Save & Wallet Editor

A lightweight save editor for God of War: Sons of Sparta (PS4) written in Python. Allows editing item and currency quantities in decrypted .dat save files extracted via Apollo Save Tool.
(Editor de saves e carteira para God of War: Sons of Sparta (PS4) em Python. Permite editar a quantidade de itens e recursos em arquivos .dat descriptografados via Apollo Save Tool.)

Overview / Visão Geral

This tool modifies authorized item and wallet IDs in decrypted PS4 save files without touching equipment, skills, or quest items. It can be run directly via Python or compiled into a standalone Windows .exe.
• Platform: PlayStation 4 (PS4) — Untested on other platforms
• Save Format: Decrypted .dat files (requires Apollo Save Tool or similar)
• OS: Windows 10 / 11
• Language: Python 3.10+

Features & Behavior / Funcionalidades

• 20 Authorized Item IDs: Edits only the 20 item/resource IDs explicitly registered in the editor.
• Safe Updates: Updates quantities for existing items and inserts missing items only when set above 0.
• FoundItems Flag: Automatically sets the FoundItems flag when an item increases from 0 to a positive value (does not remove the flag if reduced back to 0).
• Duplicate Consolidation: Merges duplicate entries of authorized IDs into a single clean record.
• Non-Destructive: Preserves unauthorized items, equipment, skills, and quest items untouched, and exports to a new file instead of overwriting your original save.

Requirements / Requisitos

• Decrypted God of War: Sons of Sparta PS4 save file (.dat)
• Apollo Save Tool (PS4) to export/decrypt and re-import/encrypt saves on the console
• Windows 10 or Windows 11
• Python 3.10+ (only required if running from source or compiling the .exe)

Installation & Compilation / Compilação (Windows)

1. Place gow_sons_sparta_editor.py and gerar_exe_windows.bat in the same folder.
2. Run gerar_exe_windows.bat and wait for the build to finish.
3. Locate the compiled executable at: dist\GodOfWar_SonsOfSparta_WalletEditor.exe


How to Use / Como Usar

1. Export Save: Use Apollo Save Tool on your PS4 to copy and decrypt your God of War: Sons of Sparta save file to a USB drive.
2. Open Editor: Launch GodOfWar_SonsOfSparta_WalletEditor.exe (or run python gow_sons_sparta_editor.py).
3. Load Save: Click "Abrir save .dat" and select your decrypted save file.
4. Edit Quantities: Set the desired amounts for the available items/resources.
5. Export: Click "Exportar save editado" and save it under a new filename.
6. Re-import: Copy the edited save back to your PS4 and resign/import it using Apollo Save Tool.

Disclaimer / Aviso Importante

• Backup First: Always keep a backup of your original unedited save file before testing changes.
• Work in Progress: Seven recently added materials were mapped from the reference catalog and still require individual in-game validation. Compiling the .exe does not guarantee that all edited values are accepted by the game.
