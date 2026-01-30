#!/usr/bin/env python3
"""
Generate visual keymap SVGs for Miryoku layout on Cheapino keyboard.
Mimics the style from keyboard-layout-editor.com
"""

import xml.etree.ElementTree as ET

# Define the physical layout (split 3x5+3)
# Miryoku layout: each row has left 5 keys, then right 5 keys
# Matches the structure from miryoku_layer_alternatives.h
KEY_POSITIONS = [
    # Top row: left 5, then right 5
    (0, 0.25), (1, 0.125), (2, 0), (3, 0.125), (4, 0.25),
    (7, 0.25), (8, 0.125), (9, 0), (10, 0.125), (11, 0.25),
    
    # Home row: left 5, then right 5
    (0, 1.25), (1, 1.125), (2, 1), (3, 1.125), (4, 1.25),
    (7, 1.25), (8, 1.125), (9, 1), (10, 1.125), (11, 1.25),
    
    # Bottom row: left 5, then right 5
    (0, 2.25), (1, 2.125), (2, 2), (3, 2.125), (4, 2.25),
    (7, 2.25), (8, 2.125), (9, 2), (10, 2.125), (11, 2.25),
    
    # Thumb keys: 2 padding, 3 left, 3 right, 2 padding
    None, None,  # padding (U_NP in Miryoku)
    (2.5, 3.25), (3.5, 3.5), (4.5, 3.75),  # left thumbs
    (6.5, 3.75), (7.5, 3.5), (8.5, 3.25),  # right thumbs
    None, None,  # padding (U_NP in Miryoku)
]

# Simple color scheme - white/light gray like KLE
KEY_COLOR = '#ffffff'
KEY_STROKE = '#000000'
BACKGROUND_COLOR = 'transparent'

# Layer colors for thumb cluster
LAYER_COLORS = {
    'Media': '#ffdfba',
    'Nav': '#c4e3c4',
    'Mouse': '#ffb3ba',
    'Sym': '#e0b3ff',
    'Num': '#bae1ff',
    'Fun': '#b3e5ba',
}

# Miryoku layers - QWERTY (your configuration)
# Format: (main_label, sub_label) - sub_label shown below in smaller text
LAYERS = {
    'BASE': [
        ('Q', ''), ('W', ''), ('F', ''), ('P', ''), ('B', ''),
        ('J', ''), ('L', ''), ('U', ''), ('Y', ''), ('\'', ''),
        
        ('A', 'Super'), ('R', 'Alt'), ('S', 'Ctrl'), ('T', 'Shift'), ('G', 'Hyper'),
        ('H', 'Hyper'), ('N', 'Shift'), ('E', 'Ctrl'), ('I', 'Alt'), ('O', 'Super'),
        
        ('Z', 'Button'), ('X', ''), ('C', ''), ('D', ''), ('V', ''),
        ('K', ''), ('H', ''), (',', ''), ('.', ''), ('/', 'Button'),
        
        ('', ''), ('', ''), ('Esc', 'Media'), ('Spc', 'Nav'), ('⇥', 'Mouse'),
        ('↵', 'Sym'), ('⌫', 'Num'), ('⌦', 'Fun'), ('', ''), ('', ''),
    ],
    
    'NAV': [
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Redo', ''), ('Paste', ''), ('Copy', ''), ('Cut', ''), ('Undo', ''),
        
        ('Super', ''), ('Alt', ''), ('Ctrl', ''), ('Shift', ''), ('', ''),
        ('⇪', ''), ('←', ''), ('↓', ''), ('↑', ''), ('→', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Ins', ''), ('Home', ''), ('PgDn', ''), ('PgUp', ''), ('End', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Enter', ''), ('Bksp', ''), ('Del', ''), ('', ''), ('', ''),
    ],
    
    'MOUSE': [
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Redo', ''), ('Paste', ''), ('Copy', ''), ('Cut', ''), ('Undo', ''),
        
        ('Super', ''), ('Alt', ''), ('Ctrl', ''), ('Shift', ''), ('', ''),
        ('', ''), ('←', ''), ('↓', ''), ('↑', ''), ('→', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('', ''), ('⇐', ''), ('⇓', ''), ('⇑', ''), ('⇒', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Right', ''), ('Left', ''), ('Middle', ''), ('', ''), ('', ''),
    ],
    
    'MEDIA': [
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('RGB', ''), ('Mode', ''), ('Hue+', ''), ('Sat+', ''), ('Val+', ''),
        
        ('Super', ''), ('Alt', ''), ('Ctrl', ''), ('Shift', ''), ('', ''),
        ('', ''), ('Prev', ''), ('Vol-', ''), ('Vol+', ''), ('Next', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        ('Stop', ''), ('Play', ''), ('Mute', ''), ('', ''), ('', ''),
    ],
    
    'NUM': [
        ('[', ''), ('7', ''), ('8', ''), ('9', ''), (']', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        (';', ''), ('4', ''), ('5', ''), ('6', ''), ('=', ''),
        ('', ''), ('Shift', ''), ('Ctrl', ''), ('Alt', ''), ('Super', ''),
        
        ('`', ''), ('1', ''), ('2', ''), ('3', ''), ('\\', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        ('', ''), ('', ''), ('.', ''), ('0', ''), ('-', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
    ],
    
    'SYM': [
        ('{', ''), ('&', ''), ('*', ''), ('(', ''), ('}', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        (':', ''), ('$', ''), ('%', ''), ('^', ''), ('+', ''),
        ('', ''), ('Shift', ''), ('Ctrl', ''), ('Alt', ''), ('Super', ''),
        
        ('~', ''), ('!', ''), ('@', ''), ('#', ''), ('|', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        ('', ''), ('', ''), ('(', ''), (')', ''), ('_', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
    ],
    
    'FUN': [
        ('F12', ''), ('F7', ''), ('F8', ''), ('F9', ''), ('PScr', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        ('F11', ''), ('F4', ''), ('F5', ''), ('F6', ''), ('ScrLk', ''),
        ('', ''), ('Shift', ''), ('Ctrl', ''), ('Alt', ''), ('Super', ''),
        
        ('F10', ''), ('F1', ''), ('F2', ''), ('F3', ''), ('Pause', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
        
        ('', ''), ('', ''), ('App', ''), ('Space', ''), ('Tab', ''),
        ('', ''), ('', ''), ('', ''), ('', ''), ('', ''),
    ],
    
    'BUTTON': [
        ('Undo', ''), ('Cut', ''), ('Copy', ''), ('Paste', ''), ('Redo', ''),
        ('Redo', ''), ('Paste', ''), ('Copy', ''), ('Cut', ''), ('Undo', ''),
        
        ('Super', ''), ('Alt', ''), ('Ctrl', ''), ('Shift', ''), ('', ''),
        ('', ''), ('Shift', ''), ('Ctrl', ''), ('Alt', ''), ('Super', ''),
        
        ('Undo', ''), ('Cut', ''), ('Copy', ''), ('Paste', ''), ('Redo', ''),
        ('Redo', ''), ('Paste', ''), ('Copy', ''), ('Cut', ''), ('Undo', ''),
        
        ('', ''), ('', ''), ('Btn3', ''), ('Btn1', ''), ('Btn2', ''),
        ('Btn2', ''), ('Btn1', ''), ('Btn3', ''), ('', ''), ('', ''),
    ],
}

def create_key(x, y, width, height, main_label, sub_label, key_color=None):
    """Create an SVG group for a key with KLE-style appearance."""
    g = ET.Element('g')
    
    # Use custom color if provided, otherwise default
    fill_color = key_color if key_color else KEY_COLOR
    
    # Key background (rounded rectangle)
    rect = ET.SubElement(g, 'rect', {
        'x': str(x),
        'y': str(y),
        'width': str(width),
        'height': str(height),
        'rx': '6',
        'ry': '6',
        'fill': fill_color,
        'stroke': KEY_STROKE,
        'stroke-width': '2',
    })
    
    # Main label (center, larger)
    if main_label:
        font_size = 16 if len(main_label) <= 3 else (14 if len(main_label) <= 5 else 11)
        y_offset = -4 if sub_label else 0  # Move up if there's a sub label
        
        text = ET.SubElement(g, 'text', {
            'x': str(x + width / 2),
            'y': str(y + height / 2 + font_size / 3 + y_offset),
            'font-family': 'Arial, sans-serif',
            'font-size': str(font_size),
            'font-weight': 'normal',
            'text-anchor': 'middle',
            'fill': '#000000',
        })
        text.text = main_label
    
    # Sub label (below main, smaller)
    if sub_label:
        font_size = 10
        text = ET.SubElement(g, 'text', {
            'x': str(x + width / 2),
            'y': str(y + height - 12),
            'font-family': 'Arial, sans-serif',
            'font-size': str(font_size),
            'font-weight': 'normal',
            'text-anchor': 'middle',
            'fill': '#000000',
        })
        text.text = sub_label
    
    return g

def create_keymap_svg(layer_name, keys, filename):
    """Create an SVG file for a layer."""
    # SVG dimensions
    key_width = 60
    key_height = 60
    key_spacing = 5
    margin = 30
    
    # Calculate SVG size
    max_x = max(pos[0] for pos in KEY_POSITIONS if pos is not None)
    max_y = max(pos[1] for pos in KEY_POSITIONS if pos is not None)
    svg_width = int((max_x + 1) * (key_width + key_spacing) + margin * 2)
    svg_height = int((max_y + 1) * (key_height + key_spacing) + margin * 2 + 60)  # Extra space for title
    
    # Create SVG root
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': str(svg_width),
        'height': str(svg_height),
        'viewBox': f'0 0 {svg_width} {svg_height}',
    })
    
    # No background rect - let the SVG be fully transparent by default
    
    # Draw keys
    # Map thumb key indices to their layers (based on BASE layer positions)
    thumb_layer_map = {
        32: ('MEDIA', LAYER_COLORS['Media']),   # Esc/Media
        33: ('NAV', LAYER_COLORS['Nav']),       # Spc/Nav
        34: ('MOUSE', LAYER_COLORS['Mouse']),   # Tab/Mouse
        35: ('SYM', LAYER_COLORS['Sym']),       # Enter/Sym
        36: ('NUM', LAYER_COLORS['Num']),       # Bksp/Num
        37: ('FUN', LAYER_COLORS['Fun']),       # Del/Fun
    }
    
    for i, pos in enumerate(KEY_POSITIONS):
        if i < len(keys) and pos is not None:  # Skip padding positions
            pos_x, pos_y = pos
            x = margin + pos_x * (key_width + key_spacing)
            y = margin + 40 + pos_y * (key_height + key_spacing)
            
            main_label, sub_label = keys[i]
            
            # Determine key color
            key_color = None
            if layer_name == 'BASE':
                # In BASE layer, color thumb cluster layer keys
                if sub_label in LAYER_COLORS:
                    key_color = LAYER_COLORS[sub_label]
            else:
                # In other layers, highlight the active layer key by position
                if i in thumb_layer_map:
                    thumb_layer, thumb_color = thumb_layer_map[i]
                    if thumb_layer == layer_name:
                        key_color = thumb_color
            
            key_element = create_key(x, y, key_width, key_height, main_label, sub_label, key_color)
            svg.append(key_element)
    
    # Write to file
    tree = ET.ElementTree(svg)
    ET.indent(tree, space='  ')
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f'Generated: {filename}')

def main():
    """Generate all keymap SVGs."""
    print('Generating Miryoku keymap visualizations...\n')
    
    for layer_name, keys in LAYERS.items():
        filename = f'miryoku_{layer_name.lower()}_layer.svg'
        create_keymap_svg(layer_name, keys, filename)
    
    print(f'\nGenerated {len(LAYERS)} keymap visualizations!')
    print('Files: miryoku_*_layer.svg')

if __name__ == '__main__':
    main()
