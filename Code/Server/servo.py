from pca9685 import PCA9685
import sys
import select
import termios
import tty
import time

class Servo:
    def __init__(self):
        self.pwm_frequency = 50
        self.initial_pulse = 1500
        self.pwm_channel_map = {
            '0': 8,
            '1': 9,
            '2': 10,
            '3': 11,
            '4': 12,
            '5': 13,
            '6': 14,
            '7': 15
        }
        self.pwm_servo = PCA9685(0x40, debug=True)
        self.pwm_servo.set_pwm_freq(self.pwm_frequency)
        for channel in self.pwm_channel_map.values():
            self.pwm_servo.set_servo_pulse(channel, self.initial_pulse)

    def set_servo_pwm(self, channel: str, angle: int, error: int = 10) -> None:
        angle = int(angle)
        if channel not in self.pwm_channel_map:
            raise ValueError(f"Invalid channel: {channel}. Valid channels are {list(self.pwm_channel_map.keys())}.")
        pulse = 2500 - int((angle + error) / 0.09) if channel == '0' else 500 + int((angle + error) / 0.09)
        self.pwm_servo.set_servo_pulse(self.pwm_channel_map[channel], pulse)

# Main program logic follows:
if __name__ == '__main__':
    print("Now servos will rotate to 90 degree.") 
    print("If they have already been at 90 degree, nothing will be observed.")
    print("Please keep the program running when installing the servos.")
    print("After that, you can press ctrl-C to end the program.")
    pwm_servo = Servo()
    servo0 = 90
    servo1 = 90
    pwm_servo.set_servo_pwm('0', servo0)
    pwm_servo.set_servo_pwm('1', servo1)

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        print("Use arrow keys to adjust servos: Up/Down -> servo1, Left/Right -> servo0. Ctrl-C to exit.")
        while True:
            rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
            if rlist:
                # read available bytes (arrow keys send a 3-byte sequence)
                ch1 = sys.stdin.read(1)
                if ch1 == '\x1b':
                    ch2 = sys.stdin.read(1)
                    ch3 = sys.stdin.read(1)
                    seq = ch1 + ch2 + ch3
                    # Up
                    if seq == '\x1b[A':
                        servo1 = min(180, servo1 + 1)
                        pwm_servo.set_servo_pwm('1', servo1)
                        print(f"servo1 -> {servo1}")
                    # Down
                    elif seq == '\x1b[B':
                        servo1 = max(0, servo1 - 1)
                        pwm_servo.set_servo_pwm('1', servo1)
                        print(f"servo1 -> {servo1}")
                    # Right
                    elif seq == '\x1b[C':
                        servo0 = min(180, servo0 + 1)
                        pwm_servo.set_servo_pwm('0', servo0)
                        print(f"servo0 -> {servo0}")
                    # Left
                    elif seq == '\x1b[D':
                        servo0 = max(0, servo0 - 1)
                        pwm_servo.set_servo_pwm('0', servo0)
                        print(f"servo0 -> {servo0}")
                else:
                    # consume any other single key if needed
                    pass
            time.sleep(0.01)
    except KeyboardInterrupt:
        print("\nEnd of program")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)