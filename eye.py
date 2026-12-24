
import cv2
import pygame
import numpy as np
import sys
from pathlib import Path

# Settings
VIDEO_PATH = str(Path(__file__).resolve().with_name("eye.mp4"))
ASCII_CHARS = " .:-=+*#%@"

# Initialize pygame
pygame.init()

font = pygame.font.SysFont("Courier New", 10, bold=True)
CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

# Open video
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Error: Cannot open video!")
    sys.exit()

fps = cap.get(cv2.CAP_PROP_FPS)
if fps <= 0:
    fps = 30

# Read first frame
ret, frame = cap.read()

if not ret:
    print("No frames found!")
    sys.exit()

h, w = frame.shape[:2]

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
screen_w, screen_h = screen.get_size()
available_cols = screen_w // CELL_W
available_rows = screen_h // CELL_H
COLS = min(
    available_cols,
    int(available_rows * w * CELL_H / (h * CELL_W))
)
ROWS = int(COLS * h / w * CELL_W / CELL_H)
COLS = max(1, COLS)
ROWS = min(max(1, ROWS), available_rows)
offset_x = (screen_w - COLS * CELL_W) // 2
offset_y = (screen_h - ROWS * CELL_H) // 2

pygame.display.set_caption("ASCII Video Player")

clock = pygame.time.Clock()
num_chars = len(ASCII_CHARS) - 1

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    if not ret:
        break

    # Convert frame to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Resize frame
    small = cv2.resize(gray, (COLS, ROWS))

    # Normalize brightness
    small = cv2.normalize(
        small, None, 0, 255, cv2.NORM_MINMAX
    )

    # Convert pixels into ASCII characters
    screen.fill((0, 0, 0))

    for y in range(ROWS):
        for x in range(COLS):

            brightness = small[y, x]

            index = int(brightness / 255 * num_chars)

            char = ASCII_CHARS[index]

            if char != " ":
                text = font.render(
                    char, True, (255, 255, 255)
                )

                screen.blit(
                    text,
                    (offset_x + x * CELL_W, offset_y + y * CELL_H)
                )

    pygame.display.flip()

    clock.tick(fps)

    # Read next frame
    ret, frame = cap.read()

cap.release()
pygame.quit()
