import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import colour

def normalize_hue(hue_degrees):
    """Normalize hue to be within 0-360 degrees"""
    return (hue_degrees / 360) % 1

def create_oklch_surface(start_hue, end_hue, start_lightness, end_lightness, 
                        width=500, height=200, max_chroma=0.4):
    """
    Create a 2D surface visualization of OKLch color space.
    
    Parameters:
    -----------
    start_hue : float
        Starting hue angle in degrees (0-360)
    end_hue : float
        Ending hue angle in degrees (0-360)
    start_lightness : float
        Starting lightness value (0-100)
    end_lightness : float
        Ending lightness value (0-100)
    width : int
        Width of the output image in pixels
    height : int
        Height of the output image in pixels
    max_chroma : float
        Maximum chroma value to test
    """
    
    # Create meshgrid for the surface
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # Create arrays for each OKLch component
    lightness = (start_lightness + (end_lightness - start_lightness) * X) / 100.0
    chroma = max_chroma * (1 - Y)  # Invert Y so max chroma is at bottom
    
    # Calculate hue for each point
    hue_degrees = start_hue + (end_hue - start_hue) * X
    hue_degrees = normalize_hue(hue_degrees)
    
    # Initialize RGB array
    rgb = np.ones((height, width, 3))
    
    # Convert each point from OKLch to sRGB
    for i in range(height):
        for j in range(width):
            try:
                # Convert from Oklch to RGB
                rgb_point = colour.convert([lightness[i,j], chroma[i,j], hue_degrees[i,j]], 
                                        "Oklch", "sRGB")
                # Check if the color is valid sRGB
                if np.all((rgb_point >= 0) & (rgb_point <= 1)):
                    rgb[i,j] = rgb_point
                else:
                    rgb[i,j] = [1, 1, 1]  # White for invalid colors
            except Exception:
                rgb[i,j] = [1, 1, 1]  # White for conversion errors
    
    # Plot the result
    plt.figure(figsize=(12, 6))
    plt.imshow(rgb)
    
    # Create custom y-axis labels for chroma
    plt.yticks(
        np.linspace(0, height-1, 5),
        [f"{c:.2f}" for c in np.linspace(max_chroma, 0, 5)]
    )
    
    # Create custom x-axis labels showing both hue and lightness
    plt.xticks(
        np.linspace(0, width-1, 5),
        [f"H:{normalize_hue(h):.0f}°\nL:{l:.0f}" for h, l in zip(
            np.linspace(start_hue, end_hue, 5),
            np.linspace(start_lightness, end_lightness, 5)
        )]
    )
    
    plt.ylabel('Chroma')
    plt.title('OKLch Color Surface')
    
    # Add a note about white regions
    plt.text(
        0.5, -0.1,
        'White regions indicate colors outside the sRGB gamut',
        transform=plt.gca().transAxes,
        ha='center',
        fontsize=10
    )
    
    plt.tight_layout()
    # Save the plot to a file
    plt.savefig(f"oklch_surface_{start_hue}_{end_hue}_{start_lightness}_{end_lightness}.png")
    plt.show()

def normalize_hue(hue_degrees):
    """Normalize hue to be within [0,1]"""
    return (hue_degrees / 360) % 1

def find_max_valid_chroma(lightness, hue, target_chroma=0.16, max_chroma=0.4, tolerance=0.001):
    """Find maximum valid chroma for a given lightness and hue"""
    # First check if target_chroma is valid
    try:
        rgb = colour.convert([lightness, target_chroma, hue], "Oklch", "sRGB")
        if np.all((rgb >= -tolerance) & (rgb <= 1+tolerance)):
            return target_chroma
    except Exception:
        pass
    
    # Binary search for maximum valid chroma
    low = 0
    high = max_chroma
    best_valid = 0
    
    for _ in range(10):
        mid = (low + high) / 2
        try:
            rgb = colour.convert([lightness, mid, hue], "Oklch", "sRGB")
            # Stricter check for RGB bounds
            if np.all((rgb >= 0) & (rgb <= 1)):
                best_valid = mid
                low = mid
            else:
                high = mid
        except Exception:
            high = mid
    
    return best_valid

def create_colormap(n_colors=256, start_hue=330, end_hue=-45, start_lightness=30, end_lightness=95, target_chroma=0.16, max_chroma=0.4):

    """Create a colormap with adaptive chroma"""
    # Initialize arrays
    lightness = np.linspace(start_lightness, end_lightness, n_colors) / 100.0
    hue_degrees = np.linspace(start_hue, end_hue, n_colors)
    hue = normalize_hue(hue_degrees)
    
    # Initialize RGB array
    rgb = np.ones((n_colors, 3))
    
    # Create colormap with adaptive chroma
    for i in range(n_colors):
        max_chroma = find_max_valid_chroma(lightness[i], hue[i], target_chroma=target_chroma, max_chroma=max_chroma)
        rgb_color = colour.convert([lightness[i], max_chroma, hue[i]], "Oklch", "sRGB")
        # Ensure RGB values are clipped to valid range
        rgb[i] = np.clip(rgb_color, 0, 1)
    
    return rgb

def create_test_pattern(width=512, height=512):
    """Create the test pattern from the paper"""
    x = np.linspace(0, 1, width)
    y = np.linspace(0, height-1, height) / height
    X, Y = np.meshgrid(x, y)
    
    # Create sine wave with varying amplitude
    frequency = 64  # Number of cycles
    amplitude = 0.05 * Y**2  # Amplitude increases quadratically from bottom to top
    pattern = X + amplitude * np.sin(2 * np.pi * frequency * X)
    
    return pattern

# Create and save the colormap
# n_colors = 256
# cmap = create_colormap(n_colors)

def save_patterns():
    # Create test pattern
    pattern = create_test_pattern()

    # Plot and save colormap
    plt.figure(figsize=(12, 3))  # Made thicker
    plt.imshow(cmap.reshape(1, -1, 3))
    plt.axis('off')
    plt.title('Adaptive Chroma Colormap')
    plt.tight_layout()
    plt.savefig('colormap.png', bbox_inches='tight', dpi=300)
    plt.close()

    # Plot and save grayscale test pattern
    plt.figure(figsize=(8, 8))  # Square aspect ratio for test pattern
    plt.imshow(pattern, cmap='gray')
    plt.axis('off')
    plt.title('Test Pattern (Grayscale)')
    plt.tight_layout()
    plt.savefig('test_pattern_gray.png', bbox_inches='tight', dpi=300)
    plt.close()

    # Plot and save test pattern with new colormap
    plt.figure(figsize=(8, 8))  # Square aspect ratio for test pattern
    plt.imshow(pattern, cmap=ListedColormap(cmap))
    plt.axis('off')
    plt.title('Test Pattern with New Colormap')
    plt.tight_layout()
    plt.savefig('test_pattern_color.png', bbox_inches='tight', dpi=300)
    plt.close()

    # Plot and save test pattern with terrain colormap
    plt.figure(figsize=(8, 8))  # Square aspect ratio for test pattern
    plt.imshow(pattern, cmap='terrain')
    plt.axis('off')
    plt.title('Test Pattern with New Colormap')
    plt.tight_layout()
    plt.savefig('test_pattern_terrain.png', bbox_inches='tight', dpi=300)
    plt.close()

    # Create and save detailed colormap view
    plt.figure(figsize=(12, 3))  # Made thicker
    plt.imshow(cmap.reshape(1, -1, 3))
    plt.axis('off')
    plt.title('Adaptive Chroma Colormap (Detail)')
    plt.tight_layout()
    plt.savefig('colormap_detail.png', bbox_inches='tight', dpi=300)
    plt.close()

