import tkinter.font

# Create a root window (can be hidden)
root = tkinter.Tk()
root.withdraw()  # Hide the window

# Get list of available font families
font_families = tkinter.font.families()

# Print all font families
print("Available Tkinter Fonts:")
for font in sorted(font_families):
    print(font)

# Destroy the root window
root.destroy()