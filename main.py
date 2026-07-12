# SSD1306 OLED Display Driver
# Author: Willy
# Date: 2023-08-01
# Version: 1.0
# License: MIT
from machine import I2C, Pin
import framebuf
import time

SCL_PIN = 5
SDA_PIN = 4
I2C_FREQ = 400000
SSD1306_ADDR = 0x3C
WIDTH = 128
HEIGHT = 32

class SSD1306:
    def __init__(self, i2c, addr=SSD1306_ADDR, width=WIDTH, height=HEIGHT):
        self.i2c = i2c
        self.addr = addr
        self.width = width
        self.height = height
        self.pages = height // 8
        self.buf = bytearray(self.pages * width)
        self.fb = framebuf.FrameBuffer(self.buf, width, height, framebuf.MONO_VLSB)
        self.init()
    
    def init(self):
        cmds = [
            0xAE,
            0xD5, 0x80,
            0xA8, 0x1F,
            0xD3, 0x00,
            0x40,
            0x8D, 0x14,
            0x20, 0x00,
            0xA1,
            0xC8,
            0xDA, 0x02,
            0x81, 0xCF,
            0xD9, 0xF1,
            0xDB, 0x40,
            0xA4,
            0xA6,
            0xAF,
        ]
        for cmd in cmds:
            self.write_cmd(cmd)
    
    def write_cmd(self, cmd):
        self.i2c.writeto(self.addr, b'\x00' + bytes([cmd]))
    
    def write_data(self, data):
        self.i2c.writeto(self.addr, b'\x40' + bytes(data))
    
    def show(self):
        self.write_cmd(0x21)
        self.write_cmd(0)
        self.write_cmd(self.width - 1)
        self.write_cmd(0x22)
        self.write_cmd(0)
        self.write_cmd(self.pages - 1)
        self.write_data(self.buf)
    
    def fill(self, color):
        self.fb.fill(color)
    
    def pixel(self, x, y, color):
        self.fb.pixel(x, y, color)
    
    def line(self, x0, y0, x1, y1, color):
        self.fb.line(x0, y0, x1, y1, color)
    
    def rect(self, x, y, w, h, color):
        self.fb.rect(x, y, w, h, color)
    
    def fill_rect(self, x, y, w, h, color):
        self.fb.fill_rect(x, y, w, h, color)
    
    def text(self, string, x, y, color):
        self.fb.text(string, x, y, color)

def screen_test(screen):
    print("=== Screen Health Test ===")
    
    print("Test 1: Full White")
    screen.fill(1)
    screen.show()
    time.sleep(2)
    
    print("Test 2: Full Black")
    screen.fill(0)
    screen.show()
    time.sleep(2)
    
    print("Test 3: Checkerboard Pattern")
    screen.fill(0)
    for y in range(0, HEIGHT, 8):
        for x in range(0, WIDTH, 8):
            if ((x // 8) + (y // 8)) % 2 == 0:
                screen.fill_rect(x, y, 8, 8, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 4: Border Test")
    screen.fill(0)
    screen.rect(0, 0, WIDTH, HEIGHT, 1)
    screen.rect(4, 4, WIDTH - 8, HEIGHT - 8, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 5: Diagonal Lines")
    screen.fill(0)
    for i in range(WIDTH + HEIGHT):
        screen.line(i, 0, 0, i, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 6: Vertical Lines")
    screen.fill(0)
    for x in range(0, WIDTH, 4):
        screen.line(x, 0, x, HEIGHT - 1, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 7: Horizontal Lines")
    screen.fill(0)
    for y in range(0, HEIGHT, 2):
        screen.line(0, y, WIDTH - 1, y, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 8: Text Test")
    screen.fill(0)
    screen.text("SSD1306 OK!", 0, 0, 1)
    screen.text("128x32 I2C", 0, 10, 1)
    screen.text("Pico Test", 0, 20, 1)
    screen.show()
    time.sleep(2)
    
    print("Test 9: Pixel Grid")
    screen.fill(0)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if x % 2 == 0 and y % 2 == 0:
                screen.pixel(x, y, 1)
    screen.show()
    time.sleep(2)
    
    print("Screen test completed!")

def benchmark(screen):
    print("\n=== Performance Benchmark ===")
    
    iterations = 10
    
    print("\n1. Full Frame Clear & Show")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(0)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n2. Full Frame Fill & Show")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(1)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n3. Random Pixels")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(0)
        for y in range(HEIGHT):
            for x in range(WIDTH):
                screen.pixel(x, y, (x + y) % 2)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n4. Line Drawing")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(0)
        for i in range(0, WIDTH, 4):
            screen.line(0, 0, i, HEIGHT - 1, 1)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n5. Rectangle Drawing")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(0)
        for i in range(8, WIDTH, 16):
            for j in range(8, HEIGHT, 8):
                screen.rect(i, j, 8, 8, 1)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n6. Animation (Moving Rectangle)")
    start = time.ticks_ms()
    for pos in range(WIDTH):
        screen.fill(0)
        screen.fill_rect(pos, 8, 32, 16, 1)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = WIDTH * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\n7. Text Rendering")
    start = time.ticks_ms()
    for _ in range(iterations):
        screen.fill(0)
        screen.text("Hello Pico!", 0, 0, 1)
        screen.text("FPS: 123.45", 0, 10, 1)
        screen.text("MicroPython", 0, 20, 1)
        screen.show()
    elapsed = time.ticks_diff(time.ticks_ms(), start)
    fps = iterations * 1000 / elapsed
    print(f"   FPS: {fps:.1f}")
    
    print("\nBenchmark completed!")

def main():
    print("Initializing SSD1306 display...")
    i2c = I2C(0, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=I2C_FREQ)
    print(f"I2C devices found: {i2c.scan()}")
    
    screen = SSD1306(i2c)
    print("Display initialized successfully!")
    
    screen_test(screen)
    benchmark(screen)
    
    screen.fill(0)
    screen.text("Test Done!", 0, 0, 1)
    screen.text("Check REPL", 0, 10, 1)
    screen.show()
    print("\nAll tests completed.")

if __name__ == "__main__":
    main()