import serial
import logging

logging.basicConfig(level=logging.INFO)

class Pelco:
    def __init__(self, port: str = '', baudrate: int = 9600, timeout_: float = 1):
        self.device = None
        self.speed = [x for x in range(2, 60)]
        self.address = 1
        self.cmd1 = 0x00
        self.cmd2 = 0x00
        self.data1 = 0x00
        self.data2 = 0x00

        if port:
            try:
                self.device = serial.Serial(port, baudrate, timeout=timeout_)
                logging.info(f'Connected to {port} at {baudrate} bps')
            except serial.SerialException as e:
                logging.error(f'Failed to connect to {port}: {e}')
        else:
            logging.warning('No serial port specified.')

    def set_command(self, cmd1: int, cmd2: int, data1: int, data2: int):
        self.cmd1 = cmd1
        self.cmd2 = cmd2
        self.data1 = data1
        self.data2 = data2

    def build_command(self) -> bytearray:
        checksum = (self.address + self.cmd1 + self.cmd2 + self.data1 + self.data2) % 256
        return bytearray([0xFF, self.address, self.cmd1, self.cmd2, self.data1, self.data2, checksum])

    def build_command_for_set_pan_tilt(self, angle: int) -> bytearray:
        angle = int(angle * 100)
        angle_normalized = max(0, min(angle, 35999))
        pan_msb = (angle_normalized >> 8) & 0xFF
        pan_lsb = angle_normalized & 0xFF
        logging.info(f"Command set_pan_position: {self.cmd1, self.cmd2, pan_msb, pan_lsb}")
        checksum = (self.address + 0x00 + 0x4B + pan_msb + pan_lsb) % 256
        logging.info(f"Set Pan: angle={angle}° → raw={angle_normalized} (0x{angle_normalized:04X}), bytes=[0x{pan_msb:02X}, 0x{pan_lsb:02X}]")
        return bytearray([0xFF, self.address, 0x00, 0x4B, pan_msb, pan_lsb, checksum])

    def send_command_for_set_pan_tilt_position(self, angle):
        if self.device and self.device.is_open:
            self.device.write(self.build_command_for_set_pan_tilt(angle))
        else:
            logging.error('Device not connected or port not open.')


    def send_command(self):
        if self.device and self.device.is_open:
            self.device.write(self.build_command())
        else:
            logging.error('Device not connected or port not open.')

    """
    Повороты влево, вправо, вверх, вниз, влево-вверх, вправо-вверх, влево-вниз, вправо-вниз и стоп
    """

    def pan_left(self, speed):
        self.set_command(0x00, 0x04, speed, 0x00)
        self.send_command()

    def pan_right(self, speed):
        self.set_command(0x00, 0x02, speed, 0x00)
        self.send_command()

    def tilt_up(self, speed):
        self.set_command(0x00, 0x08, 0x00, speed)
        self.send_command()

    def tilt_down(self, speed):
        self.set_command(0x00, 0x10, 0x00, speed)
        self.send_command()

    def right_up(self, speedx, speedy):
        self.set_command(0x00, 0x0A, speedx, speedy)
        self.send_command()

    def right_down(self, speedx, speedy):
        self.set_command(0x00, 0x12, speedx, speedy)
        self.send_command()

    def left_up(self, speedx, speedy):
        self.set_command(0x00, 0x0C, speedx, speedy)
        self.send_command()

    def left_down(self, speedx, speedy):
        self.set_command(0x00, 0x14, speedx, speedy)
        self.send_command()

    def stop(self):
        self.set_command(0x00, 0x00, 0x00, 0x00)
        self.send_command()
    """
    Установка нулевого положения
    """
    def set_zero_position(self):
        self.set_command(0x00, 0x49, 0x00, 0x00)
        logging.info(f"Set zero position: {self.cmd1, self.cmd2, self.data1, self.data2}")
        self.send_command()

    """
    Установка определённого угла
    """
    def set_pan_position(self, angle):
        self.set_command(0x00, 0x4B, 0,0)
        self.send_command_for_set_pan_tilt_position(angle)

    def set_tilt_position(self, angle):
        self.set_command(0x00, 0x4B, 0,0)
        self.send_command_for_set_pan_tilt_position(angle)
    """
    Запросы текущего положения устройства и ответы
    """
    def query_pan_position(self):
        self.set_command(0x00, 0x51, 0x00, 0x00)
        self.send_command()

    def query_tilt_position(self):
        self.set_command(0x00, 0x53, 0x00, 0x00)
        self.send_command()

    def query_pan_position_read_response(self, expected_cmd: int = 0x59) -> tuple[int, float] | None:
        if not self.device or not self.device.is_open:
            logging.error('Device not connected or port not open.')
            return None

        try:
            response = self.device.read(7)

            if len(response) != 7:
                logging.warning(f"Incomplete response: {response}")
                return None

            if response[0] != 0xFF or response[3] != expected_cmd:
                logging.error(f"Unexpected start byte or command. Got: {response[0]}, {response[3]}")
                return None

            addr, resp1, resp2 = response[1], response[2], response[3]
            pan_msb, pan_lsb = response[4], response[5]
            checksum = response[6]

            calc_checksum = (addr + resp1 + resp2 + pan_msb + pan_lsb) % 256
            if calc_checksum != checksum:
                logging.error(f"Checksum mismatch: expected {checksum}, got {calc_checksum}")
                return None

            pan_raw = (pan_msb << 8) | pan_lsb
            pan_degrees = pan_raw / 100.0
            return pan_raw, pan_degrees

        except Exception as e:
            logging.error(f"Error while reading response: {e}")
            return None

    def query_tilt_position_read_response(self, expected_cmd: int = 0x5B) -> tuple[int, float] | None:
        if not self.device or not self.device.is_open:
            logging.error('Device not connected or port not open.')
            return None

        try:
            response = self.device.read(7)

            if len(response) != 7:
                logging.warning(f"Incomplete response: {response}")
                return None

            if response[0] != 0xFF or response[3] != expected_cmd:
                logging.error(f"Unexpected start byte or command. Got: {response[0]}, {response[3]}")
                return None

            addr, resp1, resp2 = response[1], response[2], response[3]
            pan_msb, pan_lsb = response[4], response[5]
            checksum = response[6]

            calc_checksum = (addr + resp1 + resp2 + pan_msb + pan_lsb) % 256
            if calc_checksum != checksum:
                logging.error(f"Checksum mismatch: expected {checksum}, got {calc_checksum}")
                return None

            pan_raw = (pan_msb << 8) | pan_lsb
            pan_degrees = pan_raw / 100.0
            return pan_raw, pan_degrees

        except Exception as e:
            logging.error(f"Error while reading response: {e}")
            return None


    def manual_control(self, coord_joy_x, coord_joy_y):

        if coord_joy_x < 0:
            coord_joy_x = abs(coord_joy_x)
            if coord_joy_y < 0:
                coord_joy_y = abs(coord_joy_y)

                index_x = min(int(coord_joy_x // 0.05), 60)
                speed_x = self.speed[index_x]
                index_y = min(int(coord_joy_y // 0.05), 60)
                speed_y = self.speed[index_y]
                self.left_up(speed_x, speed_y)

            elif coord_joy_y > 0:

                index_x = min(int(coord_joy_x // 0.05), 60)
                speed_x = self.speed[index_x]
                index_y = min(int(coord_joy_y // 0.05), 60)
                speed_y = self.speed[index_y]
                self.left_down(speed_x, speed_y)


        elif coord_joy_x > 0:
            if coord_joy_y < 0:
                coord_joy_y = abs(coord_joy_y)
                index_x = min(int(coord_joy_x // 0.05),60)
                speed_x = self.speed[index_x]
                index_y = min(int(coord_joy_y // 0.05), 60)
                speed_y = self.speed[index_y]
                self.right_up(speed_x, speed_y)

            elif coord_joy_y > 0:

                index_x = min(int(coord_joy_x // 0.05), 60)
                speed_x = self.speed[index_x]
                index_y = min(int(coord_joy_y // 0.05), 60)
                speed_y = self.speed[index_y]
                self.right_down(speed_x, speed_y)


        elif coord_joy_y == 0 and coord_joy_y == 0:
            self.stop()

