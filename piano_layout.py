from colorspace import create_colormap
import numpy as np

TET = 19 # semitones per octave
FIFTH = round(np.log2(3/2) * TET) # semitones in a fifth

NUM_CENTRAL = 5 # how many of the most central keys to highlight
NUM_PERIPHERAL = 4
NUM_CP = NUM_CENTRAL + NUM_PERIPHERAL

COLOR_ROUNDING = 2 # round colors into buckets of this size (1 for no rounding)

PARTIAL_STEM_COEFF = 0 # how much shorter the white keys with half black space are
WIDTH_CONST = 20 # pixels per semitone
TOP_Y = 50 # pixels
MIDDLE_Y = TOP_Y + 90 # pixels
BOTTOM_Y = MIDDLE_Y + 50 # pixels
TRIM = 2 # how many pixels to shave off the boundaries of each key
START_X = 100 # pixels from the left edge of the screen
START_Y = 150 # pixels from the top edge of the screen to the bottom of the keys

circle_of_fifths = [(FIFTH*i) % TET for i in range(TET)]

keys_owning_white_space = circle_of_fifths[0 : (NUM_CP+1)//2] + circle_of_fifths[-(NUM_CP//2):]
keys_with_no_black_space = [] #[5, 6, 13, 14]
keys_with_half_black_space = circle_of_fifths[(NUM_CENTRAL+1)//2 : (NUM_CP+1)//2] + circle_of_fifths[-(NUM_CP//2) : -(NUM_CENTRAL//2)]

def find_white_key_below(semitone, octave):
    key = semitone + TET * octave - 1
    while key % TET not in keys_owning_white_space:
        key -= 1
    return key

def find_white_key_above(semitone, octave):
    key = semitone + TET * octave + 1
    while key % TET not in keys_owning_white_space:
        key += 1
    return key

LIGHTNESS_1 = 57
LIGHTNESS_2 = 92

# Original colormaps
# cmap = create_colormap(n_colors=20, start_hue=127.5, end_hue=360+127.5, start_lightness=64, end_lightness=64, target_chroma=0.4, max_chroma=0.4)
cmap = create_colormap(n_colors=TET+1-NUM_CENTRAL, start_hue=127.5, end_hue=360+75, start_lightness=LIGHTNESS_1, end_lightness=LIGHTNESS_1, target_chroma=0.4, max_chroma=0.4)
cmap2 = create_colormap(n_colors=NUM_CENTRAL, start_hue=75, end_hue=127.5, start_lightness=LIGHTNESS_2, end_lightness=LIGHTNESS_2, target_chroma=0.4, max_chroma=0.4)

# New colormaps
color_1 = 100 + 360*((NUM_CENTRAL/2)/TET)
color_2 = 100 - 360*((NUM_CENTRAL/2)/TET)
cmap = create_colormap(n_colors=TET+1-NUM_CENTRAL, start_hue=color_1, end_hue=360+color_2, start_lightness=LIGHTNESS_1, end_lightness=LIGHTNESS_1, target_chroma=0.4, max_chroma=0.4)
cmap2 = create_colormap(n_colors=NUM_CENTRAL+1, start_hue=color_2, end_hue=color_1, start_lightness=LIGHTNESS_2, end_lightness=LIGHTNESS_2, target_chroma=0.4, max_chroma=0.4)

BACKGROUND = [0]*3

def get_key_color(semitone):
    semitone %= TET
    if semitone not in circle_of_fifths[0:(NUM_CENTRAL+1)//2] + circle_of_fifths[-(NUM_CENTRAL//2):] or NUM_CENTRAL == 0 or (NUM_CENTRAL == 1 and semitone != 0):
        COF_index = circle_of_fifths.index(semitone)
        adjusted_index = (COF_index - (NUM_CENTRAL+1)//2) % TET
        adjusted_index = int(np.round((adjusted_index+1e-5) / COLOR_ROUNDING) * COLOR_ROUNDING)
        return cmap[adjusted_index]
    else:
        # return [0.3, 0.3, 0.3]
        COF_index = circle_of_fifths.index(semitone)
        adjusted_index = (COF_index + NUM_CENTRAL//2) % TET
        adjusted_index = int(np.round((adjusted_index+1e-5) / COLOR_ROUNDING) * COLOR_ROUNDING)
        return cmap2[adjusted_index]

    # COF_index = circle_of_fifths.index(semitone)
    # adjusted_index = (COF_index - 3) % TET
    # return cmap[adjusted_index]

def _rgb_to_css(rgb):
    # rgb is an array-like of three floats in [0,1]
    r = max(0, min(255, int(round(rgb[0] * 255))))
    g = max(0, min(255, int(round(rgb[1] * 255))))
    b = max(0, min(255, int(round(rgb[2] * 255))))
    return f"rgb({r},{g},{b})"

def _format_float(value):
    # compact float formatting for SVG attributes
    return ("{:.3f}".format(float(value))).rstrip('0').rstrip('.')

def _transform_y(y, height, rect_height, y_axis):
    # y_axis: 'down' (positive y downward) or 'up' (positive y upward)
    if y_axis == 'down':
        return y
    # For 'up', map the rectangle's top-left y so it appears flipped
    return height - y - rect_height

def _rect_svg(x, y, w, h, fill):
    return f"<rect x=\"{_format_float(x)}\" y=\"{_format_float(y)}\" width=\"{_format_float(w)}\" height=\"{_format_float(h)}\" fill=\"{fill}\" />"

def render_key_svg(semitone, octave, y_axis, canvas_height):
    color = get_key_color(semitone)
    fill = _rgb_to_css(color)
    x_center = START_X + WIDTH_CONST * (semitone + TET * octave)

    elements = []

    # black key rendering
    if semitone not in keys_owning_white_space:
        x = x_center - WIDTH_CONST/2 + TRIM
        y = TOP_Y
        w = WIDTH_CONST - 2*TRIM
        h = MIDDLE_Y - TOP_Y - TRIM
        y_t = _transform_y(y, canvas_height, h, y_axis)
        elements.append(_rect_svg(x, y_t, w, h, fill))

    # white key rendering
    else:
        key = semitone + TET * octave
        white_key_below = find_white_key_below(semitone, octave)
        white_key_above = find_white_key_above(semitone, octave)
        avg_below = 0.5*key + 0.5*white_key_below
        avg_above = 0.5*key + 0.5*white_key_above
        left_x = START_X + WIDTH_CONST * avg_below + TRIM
        right_x = START_X + WIDTH_CONST * avg_above - TRIM
        # lower rectangle between left_x and right_x, from MIDDLE_Y + TRIM to BOTTOM_Y
        x = left_x
        w = right_x - left_x
        y = MIDDLE_Y + TRIM
        h = BOTTOM_Y - MIDDLE_Y - TRIM
        y_t = _transform_y(y, canvas_height, h, y_axis)
        elements.append(_rect_svg(x, y_t, w, h, fill))
        # upper portion unless in keys_with_no_black_space
        if key % TET not in keys_with_no_black_space:
            x = x_center - WIDTH_CONST/2 + TRIM
            w = WIDTH_CONST - 2*TRIM
            y = TOP_Y + PARTIAL_STEM_COEFF*(MIDDLE_Y-TOP_Y) if key % TET in keys_with_half_black_space else TOP_Y
            h = BOTTOM_Y - y
            y_t = _transform_y(y, canvas_height, h, y_axis)
            elements.append(_rect_svg(x, y_t, w, h, fill))

    return elements

def render_piano_svg(num_octaves=2, y_axis='down'):
    """Return an SVG string for the TET-TET piano.

    Args:
        num_octaves: number of octaves to render
        y_axis: 'down' for positive-down y (screen-like), 'up' for positive-up y (math-like)
    """

    canvas_width = START_X * 2 + WIDTH_CONST * (TET * num_octaves)
    # Provide top and bottom margins similar to the original constants
    canvas_height = BOTTOM_Y + TOP_Y

    svg_header = f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{int(canvas_width)}\" height=\"{int(canvas_height)}\" viewBox=\"0 0 {int(canvas_width)} {int(canvas_height)}\">"
    background = "<rect x=\"0\" y=\"0\" width=\"100%\" height=\"100%\" fill=\"white\" />"
    elements = [svg_header, background]

    # background
    elements.append(f"<rect x=\"0\" y=\"0\" width=\"100%\" height=\"100%\" fill=\"rgb({','.join(map(str, BACKGROUND))})\" />")

    for octave in range(num_octaves):
        for semitone in range(TET):
            elements.extend(render_key_svg(semitone, octave, y_axis, canvas_height))
    elements.extend(render_key_svg(0, num_octaves, y_axis, canvas_height))

    elements.append("</svg>")
    return "\n".join(elements)

def save_piano_svg(filename="piano_layout.svg", num_octaves=3, y_axis='down'):
    """Save the piano layout to an SVG file.

    Args:
        filename: output SVG path
        num_octaves: number of octaves to render
        y_axis: 'down' or 'up'
    """
    svg_content = render_piano_svg(num_octaves=num_octaves, y_axis=y_axis)
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(svg_content)



if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Render a TET-TET piano layout to an SVG file.")
    parser.add_argument("-o", "--output", default="piano_layout.svg", help="Output SVG file path")
    parser.add_argument("--octaves", type=int, default=3, help="Number of octaves to render")
    parser.add_argument("--y-axis", choices=["down", "up"], default="down", help="Y-axis direction: 'down' (screen-like) or 'up' (math-like)")
    args = parser.parse_args()

    save_piano_svg(filename=args.output, num_octaves=args.octaves, y_axis=args.y_axis)
