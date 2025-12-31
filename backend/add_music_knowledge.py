#!/usr/bin/env python3

import json
import os
from pathlib import Path

def add_chord_progression():
    print("\n=== Add Chord Progression ===\n")
    name = input("Progression name (e.g., 'I-V-vi-IV'): ").strip()
    description = input("Description: ").strip()
    key = input("Key (e.g., 'C'): ").strip()
    chords_input = input("Chords (comma-separated, e.g., 'C,G,Am,F'): ").strip()
    chords = [c.strip() for c in chords_input.split(',')]
    roman_numerals_input = input("Roman numerals (comma-separated, e.g., 'I,V,vi,IV'): ").strip()
    roman_numerals = [r.strip() for r in roman_numerals_input.split(',')]
    print("\nEnter tablature (6 lines, press Enter after each line):")
    tab_lines = []
    for string in ['e', 'B', 'G', 'D', 'A', 'E']:
        line = input(f"{string}|").strip()
        tab_lines.append(f"{string}|{line}")
    tablature = "\n".join(tab_lines)
    abc_notation = input("ABC notation (or press Enter to skip): ").strip()
    examples_input = input("Examples (comma-separated song names, or press Enter): ").strip()
    examples = [e.strip() for e in examples_input.split(',')] if examples_input else []
    progression = {
        "name": name,
        "description": description,
        "key": key,
        "chords": chords,
        "roman_numerals": roman_numerals,
        "tablature": tablature,
        "abc_notation": abc_notation if abc_notation else "",
        "examples": examples
    }
    file_path = Path("music_knowledge/chord_progressions/common_progressions.json")
    if file_path.exists():
        with open(file_path, 'r') as f:
            data = json.load(f)
    else:
        data = {"progressions": []}
    data["progressions"].append(progression)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\n✅ Added progression '{name}' to knowledge base!")

def add_scale():
    print("\n=== Add Scale ===\n")
    name = input("Scale name (e.g., 'C Major Scale'): ").strip()
    description = input("Description: ").strip()
    notes_input = input("Notes (comma-separated, e.g., 'C,D,E,F,G,A,B,C'): ").strip()
    notes = [n.strip() for n in notes_input.split(',')]
    print("\nEnter tablature (6 lines, press Enter after each line):")
    tab_lines = []
    for string in ['e', 'B', 'G', 'D', 'A', 'E']:
        line = input(f"{string}|").strip()
        tab_lines.append(f"{string}|{line}")
    tablature = "\n".join(tab_lines)
    abc_notation = input("ABC notation: ").strip()
    scale = {
        "name": name,
        "description": description,
        "notes": notes,
        "tablature": tablature,
        "abc_notation": abc_notation
    }
    file_path = Path("music_knowledge/scales/major_scales.json")
    if file_path.exists():
        with open(file_path, 'r') as f:
            data = json.load(f)
    else:
        data = {"scales": []}
    data["scales"].append(scale)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\n✅ Added scale '{name}' to knowledge base!")

def main():
    print("🎵 Music Knowledge Base Manager\n")
    print("What would you like to add?")
    print("1. Chord Progression")
    print("2. Scale")
    print("3. Exit")
    choice = input("\nEnter choice (1-3): ").strip()
    if choice == "1":
        add_chord_progression()
    elif choice == "2":
        add_scale()
    elif choice == "3":
        print("Goodbye!")
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
