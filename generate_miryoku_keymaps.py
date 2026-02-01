#!/usr/bin/env python3
"""
Generate visual keymap SVGs for Miryoku layout on Cheapino keyboard.
Supports two styles:
  - 'classic': keyboard-layout-editor.com style (default)
  - 'modern': dark theme matching Hammerspoon overlay style
"""

import xml.etree.ElementTree as ET
import argparse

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

# Style configurations
STYLES = {
    'classic': {
        'key_bg': '#ffffff',
        'key_stroke': '#000000',
        'bg_color': 'transparent',
        'text_color': '#000000',
        'sub_text_color': '#000000',
        'shift_text_color': '#666666',
        'title_color': '#000000',
        'font_family': 'Arial, sans-serif',
        'layer_colors': {
            'Media': '#ffdfba',
            'Nav': '#c4e3c4',
            'Mouse': '#ffb3ba',
            'Sym': '#e0b3ff',
            'Num': '#bae1ff',
            'Fun': '#b3e5ba',
        }
    },
    'modern': {
        'key_bg': '#313244',
        'key_stroke': '#45475a',
        'bg_color': '#1e1e2e',
        'text_color': '#89b4fa',  # Blue like hyperkey shortcuts
        'sub_text_color': '#89b4fa',
        'shift_text_color': '#a6adc8',
        'title_color': '#f9e2af',  # Yellow for title
        'font_family': 'SF Mono, Monaco, monospace',
        'layer_colors': {
            'Media': '#fab387',
            'Nav': '#a6e3a1',
            'Mouse': '#f38ba8',
            'Sym': '#cba6f7',
            'Num': '#89dceb',
            'Fun': '#94e2d5',
        }
    }
}

# Default to classic style
CURRENT_STYLE = 'classic'

# Miryoku layers - QWERTY (your configuration)
# Format: (main_label, sub_label, shift_label) - shift_label shown above in smaller text
LAYERS = {
    'BASE': [
        ('Q', '', ''), ('W', '', ''), ('F', '', ''), ('P', '', ''), ('B', '', ''),
        ('J', '', ''), ('L', '', ''), ('U', '', ''), ('Y', '', ''), ('\'', '', '"'),
        
        ('A', 'Super', ''), ('R', 'Alt', ''), ('S', 'Ctrl', ''), ('T', 'Shift', ''), ('G', 'Hyper', ''),
        ('H', 'Hyper', ''), ('N', 'Shift', ''), ('E', 'Ctrl', ''), ('I', 'Alt', ''), ('O', 'Super', ''),
        
        ('Z', 'Button', ''), ('X', '', ''), ('C', '', ''), ('D', '', ''), ('V', '', ''),
        ('K', '', ''), ('M', '', ''), (',', '', '<'), ('.', '', '>'), ('/', 'Button', '?'),
        
        ('', '', ''), ('', '', ''), ('Esc', 'Media', ''), ('Spc', 'Nav', ''), ('⇥', 'Mouse', ''),
        ('↵', 'Sym', ''), ('⌫', 'Num', ''), ('⌦', 'Fun', ''), ('', '', ''), ('', '', ''),
    ],
    
    'NAV': [
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Redo', '', ''), ('Paste', '', ''), ('Copy', '', ''), ('Cut', '', ''), ('Undo', '', ''),
        
        ('Super', '', ''), ('Alt', '', ''), ('Ctrl', '', ''), ('Shift', '', ''), ('', '', ''),
        ('⇪', '', ''), ('←', '', ''), ('↓', '', ''), ('↑', '', ''), ('→', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Ins', '', ''), ('Home', '', ''), ('PgDn', '', ''), ('PgUp', '', ''), ('End', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Enter', '', ''), ('Bksp', '', ''), ('Del', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'MOUSE': [
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Redo', '', ''), ('Paste', '', ''), ('Copy', '', ''), ('Cut', '', ''), ('Undo', '', ''),
        
        ('Super', '', ''), ('Alt', '', ''), ('Ctrl', '', ''), ('Shift', '', ''), ('', '', ''),
        ('', '', ''), ('←', '', ''), ('↓', '', ''), ('↑', '', ''), ('→', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('', '', ''), ('⇐', '', ''), ('⇓', '', ''), ('⇑', '', ''), ('⇒', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Right', '', ''), ('Left', '', ''), ('Middle', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'MEDIA': [
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('RGB', '', ''), ('Mode', '', ''), ('Hue+', '', ''), ('Sat+', '', ''), ('Val+', '', ''),
        
        ('Super', '', ''), ('Alt', '', ''), ('Ctrl', '', ''), ('Shift', '', ''), ('', '', ''),
        ('', '', ''), ('Prev', '', ''), ('Vol-', '', ''), ('Vol+', '', ''), ('Next', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        ('Stop', '', ''), ('Play', '', ''), ('Mute', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'NUM': [
        ('[', '', '{'), ('7', '', '&'), ('8', '', '*'), ('9', '', '('), (']', '', '}'),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        (';', '', ':'), ('4', '', '$'), ('5', '', '%'), ('6', '', '^'), ('=', '', '+'),
        ('', '', ''), ('Shift', '', ''), ('Ctrl', '', ''), ('Alt', '', ''), ('Super', '', ''),
        
        ('`', '', '~'), ('1', '', '!'), ('2', '', '@'), ('3', '', '#'), ('\\', '', '|'),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        ('', '', ''), ('', '', ''), ('.', '', '('), ('0', '', ')'), ('-', '', '_'),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'SYM': [
        ('{', '', ''), ('&', '', ''), ('*', '', ''), ('(', '', ''), ('}', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        (':', '', ''), ('$', '', ''), ('%', '', ''), ('^', '', ''), ('+', '', ''),
        ('', '', ''), ('Shift', '', ''), ('Ctrl', '', ''), ('Alt', '', ''), ('Super', '', ''),
        
        ('~', '', ''), ('!', '', ''), ('@', '', ''), ('#', '', ''), ('|', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        ('', '', ''), ('', '', ''), ('(', '', ''), (')', '', ''), ('_', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'FUN': [
        ('F12', '', ''), ('F7', '', ''), ('F8', '', ''), ('F9', '', ''), ('PScr', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        ('F11', '', ''), ('F4', '', ''), ('F5', '', ''), ('F6', '', ''), ('ScrLk', '', ''),
        ('', '', ''), ('Shift', '', ''), ('Ctrl', '', ''), ('Alt', '', ''), ('Super', '', ''),
        
        ('F10', '', ''), ('F1', '', ''), ('F2', '', ''), ('F3', '', ''), ('Pause', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
        
        ('', '', ''), ('', '', ''), ('App', '', ''), ('Space', '', ''), ('Tab', '', ''),
        ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''), ('', '', ''),
    ],
    
    'BUTTON': [
        ('Undo', '', ''), ('Cut', '', ''), ('Copy', '', ''), ('Paste', '', ''), ('Redo', '', ''),
        ('Redo', '', ''), ('Paste', '', ''), ('Copy', '', ''), ('Cut', '', ''), ('Undo', '', ''),
        
        ('Super', '', ''), ('Alt', '', ''), ('Ctrl', '', ''), ('Shift', '', ''), ('', '', ''),
        ('', '', ''), ('Shift', '', ''), ('Ctrl', '', ''), ('Alt', '', ''), ('Super', '', ''),
        
        ('Undo', '', ''), ('Cut', '', ''), ('Copy', '', ''), ('Paste', '', ''), ('Redo', '', ''),
        ('Redo', '', ''), ('Paste', '', ''), ('Copy', '', ''), ('Cut', '', ''), ('Undo', '', ''),
        
        ('', '', ''), ('', '', ''), ('Btn3', '', ''), ('Btn1', '', ''), ('Btn2', '', ''),
        ('Btn2', '', ''), ('Btn1', '', ''), ('Btn3', '', ''), ('', '', ''), ('', '', ''),
    ],
}

def create_key(x, y, width, height, main_label, sub_label, shift_label='', key_color=None, style='classic'):
    """Create an SVG group for a key with shift version above main label."""
    g = ET.Element('g')
    
    s = STYLES[style]
    
    # Use custom color if provided, otherwise default
    fill_color = key_color if key_color else s['key_bg']
    
    # Key background (rounded rectangle)
    rect = ET.SubElement(g, 'rect', {
        'x': str(x),
        'y': str(y),
        'width': str(width),
        'height': str(height),
        'rx': '6',
        'ry': '6',
        'fill': fill_color,
        'stroke': s['key_stroke'],
        'stroke-width': '2',
    })
    
    # Shift label (top, smaller, lighter) - for layers with shift symbols
    if shift_label:
        font_size = 12
        text = ET.SubElement(g, 'text', {
            'x': str(x + width / 2),
            'y': str(y + 16),
            'font-family': s['font_family'],
            'font-size': str(font_size),
            'font-weight': '500',
            'text-anchor': 'middle',
            'fill': s['shift_text_color'],
        })
        text.text = shift_label
    
    # Main label (center, larger, semibold like hyperkey)
    if main_label:
        # Use consistent 20px like hyperkey for most keys
        font_size = 20 if len(main_label) <= 3 else (16 if len(main_label) <= 5 else 13)
        y_offset = 0
        if sub_label and shift_label:
            y_offset = 2  # Shift down slightly when both sub and shift present
        elif sub_label:
            y_offset = -2  # Move up if there's a sub label
        elif shift_label:
            y_offset = 6  # Move down more if there's only shift label
        
        text = ET.SubElement(g, 'text', {
            'x': str(x + width / 2),
            'y': str(y + height / 2 + font_size / 3 + y_offset),
            'font-family': s['font_family'],
            'font-size': str(font_size),
            'font-weight': '600',
            'text-anchor': 'middle',
            'fill': s['text_color'],
        })
        text.text = main_label
    
    # Sub label (below main, smaller, accent color for modern style)
    if sub_label:
        font_size = 11
        text = ET.SubElement(g, 'text', {
            'x': str(x + width / 2),
            'y': str(y + height - 10),
            'font-family': s['font_family'],
            'font-size': str(font_size),
            'font-weight': '500',
            'text-anchor': 'middle',
            'fill': s['sub_text_color'],
        })
        text.text = sub_label
    
    return g

def create_keymap_svg(layer_name, keys, filename, style='classic', half='full'):
    """Create an SVG file for a layer.
    
    Args:
        layer_name: Name of the layer
        keys: Key definitions (main, sub, shift)
        filename: Output filename
        style: 'classic' or 'modern'
        half: 'full', 'left', or 'right'
    """
    s = STYLES[style]
    
    # SVG dimensions
    key_width = 60
    key_height = 60
    key_spacing = 5
    margin = 30
    title_height = 60 if style == 'modern' else 0  # Embed title in modern style
    
    # Filter keys based on half
    if half == 'right':
        # Right half: indices 5-9, 15-19, 25-29, 35-37 (right 5 keys per row + right 3 thumbs)
        filtered_positions = []
        filtered_keys = []
        right_positions = []
        
        for i, pos in enumerate(KEY_POSITIONS):
            if pos is not None:
                # Right side keys
                if (5 <= i <= 9) or (15 <= i <= 19) or (25 <= i <= 29) or (35 <= i <= 37):
                    right_positions.append(pos)
                    if i < len(keys):
                        filtered_keys.append(keys[i])
        
        # Find minimum x to normalize positions (maintain relative spacing)
        min_x = min(pos[0] for pos in right_positions) if right_positions else 0
        
        # Adjust x positions to start from 0 while preserving relative spacing
        for pos in right_positions:
            filtered_positions.append((pos[0] - min_x, pos[1]))
    elif half == 'left':
        # Left half: indices 0-4, 10-14, 20-24, 32-34
        filtered_positions = []
        filtered_keys = []
        for i, pos in enumerate(KEY_POSITIONS):
            if pos is not None:
                if (0 <= i <= 4) or (10 <= i <= 14) or (20 <= i <= 24) or (32 <= i <= 34):
                    filtered_positions.append(pos)
                    if i < len(keys):
                        filtered_keys.append(keys[i])
    else:
        # Full keyboard
        filtered_positions = [p for p in KEY_POSITIONS if p is not None]
        filtered_keys = keys
    
    # Calculate SVG size
    max_x = max(pos[0] for pos in filtered_positions)
    max_y = max(pos[1] for pos in filtered_positions)
    svg_width = int((max_x + 1) * (key_width + key_spacing) + margin * 2)
    svg_height = int((max_y + 1) * (key_height + key_spacing) + margin * 2 + title_height)
    
    # Create SVG root
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': str(svg_width),
        'height': str(svg_height),
        'viewBox': f'0 0 {svg_width} {svg_height}',
    })
    
    # Background (for modern style)
    if style == 'modern':
        bg_rect = ET.SubElement(svg, 'rect', {
            'width': str(svg_width),
            'height': str(svg_height),
            'fill': s['bg_color'],
            'rx': '12',
        })
        
        # Title
        layer_display_names = {
            'BASE': 'Base',
            'NAV': 'Navigation',
            'MOUSE': 'Mouse',
            'MEDIA': 'Media',
            'NUM': 'Number',
            'SYM': 'Symbol',
            'FUN': 'Function',
            'BUTTON': 'Button',
        }
        display_name = layer_display_names.get(layer_name, layer_name)
        
        title = ET.SubElement(svg, 'text', {
            'x': str(svg_width / 2),
            'y': str(margin + 30),
            'font-family': 'SF Pro Display, -apple-system, sans-serif',
            'font-size': '24',
            'font-weight': '600',
            'fill': s['title_color'],
            'text-anchor': 'middle',
        })
        title.text = f'{display_name} Layer'
    
    # Draw keys
    # Map thumb key indices to their layers (based on BASE layer positions)
    thumb_layer_map = {
        32: ('MEDIA', s['layer_colors']['Media']),
        33: ('NAV', s['layer_colors']['Nav']),
        34: ('MOUSE', s['layer_colors']['Mouse']),
        35: ('SYM', s['layer_colors']['Sym']),
        36: ('NUM', s['layer_colors']['Num']),
        37: ('FUN', s['layer_colors']['Fun']),
    }
    
    key_idx = 0
    for i, pos in enumerate(KEY_POSITIONS):
        if pos is None:
            continue
            
        # Check if this key should be included based on half setting
        include_key = False
        if half == 'right':
            include_key = (5 <= i <= 9) or (15 <= i <= 19) or (25 <= i <= 29) or (35 <= i <= 37)
        elif half == 'left':
            include_key = (0 <= i <= 4) or (10 <= i <= 14) or (20 <= i <= 24) or (32 <= i <= 34)
        else:
            include_key = True
            
        if not include_key:
            continue
            
        if key_idx >= len(filtered_keys):
            break
            
        pos_x, pos_y = filtered_positions[key_idx]
        x = margin + pos_x * (key_width + key_spacing)
        y = margin + title_height + pos_y * (key_height + key_spacing)
        
        main_label, sub_label, shift_label = filtered_keys[key_idx]
        
        # Determine key color
        key_color = None
        if layer_name == 'BASE':
            # In BASE layer, color thumb cluster layer keys
            if sub_label in s['layer_colors']:
                key_color = s['layer_colors'][sub_label]
        else:
            # In other layers, highlight the active layer key by position
            if i in thumb_layer_map:
                thumb_layer, thumb_color = thumb_layer_map[i]
                if thumb_layer == layer_name:
                    key_color = thumb_color
        
        key_element = create_key(x, y, key_width, key_height, main_label, sub_label, shift_label, key_color, style)
        svg.append(key_element)
        
        key_idx += 1
    
    # Write to file
    tree = ET.ElementTree(svg)
    ET.indent(tree, space='  ')
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f'Generated: {filename}')

def main():
    """Generate all keymap SVGs."""
    parser = argparse.ArgumentParser(description='Generate Miryoku keymap visualizations')
    parser.add_argument('--style', choices=['classic', 'modern'], default='modern',
                        help='Visual style (default: modern)')
    parser.add_argument('--half', choices=['full', 'left', 'right'], default='right',
                        help='Which half to generate (default: right)')
    parser.add_argument('--layers', nargs='+', 
                        help='Specific layers to generate (default: all)')
    
    args = parser.parse_args()
    
    print(f'Generating Miryoku keymap visualizations...')
    print(f'  Style: {args.style}')
    print(f'  Half: {args.half}')
    print()
    
    layers_to_generate = args.layers if args.layers else LAYERS.keys()
    
    for layer_name in layers_to_generate:
        if layer_name not in LAYERS:
            print(f'Warning: Unknown layer "{layer_name}", skipping')
            continue
            
        keys = LAYERS[layer_name]
        suffix = f'_{args.half}' if args.half != 'full' else ''
        filename = f'miryoku_{layer_name.lower()}_layer{suffix}_{args.style}.svg'
        create_keymap_svg(layer_name, keys, filename, args.style, args.half)
    
    print(f'\nGenerated {len([l for l in layers_to_generate if l in LAYERS])} keymap visualizations!')
    print(f'Files: miryoku_*_layer{"_" + args.half if args.half != "full" else ""}_{args.style}.svg')

if __name__ == '__main__':
    main()
