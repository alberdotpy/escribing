#!/usr/bin/env python
"""
Script to compile .po files to .mo files using polib
"""
import os
import polib

def compile_po_file(po_file, mo_file):
    """Compile a .po file to .mo file"""
    try:
        # Load the .po file
        po = polib.pofile(po_file)

        # Save as .mo file
        po.save_as_mofile(mo_file)

        print(f"✓ Compiled {po_file} to {mo_file}")

    except Exception as e:
        print(f"✗ Error compiling {po_file}: {e}")

# Compile English
en_po = 'locale/en/LC_MESSAGES/django.po'
en_mo = 'locale/en/LC_MESSAGES/django.mo'

# Compile French
fr_po = 'locale/fr/LC_MESSAGES/django.po'
fr_mo = 'locale/fr/LC_MESSAGES/django.mo'

print("Compiling translations...")
print("-" * 50)

if os.path.exists(en_po):
    compile_po_file(en_po, en_mo)
else:
    print(f"✗ {en_po} not found")

if os.path.exists(fr_po):
    compile_po_file(fr_po, fr_mo)
else:
    print(f"✗ {fr_po} not found")

print("-" * 50)
print("Translation compilation complete!")

