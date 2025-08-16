import logging
import requests
import json

import time
import asyncio


class Scanner:
    """
    Виртуальный джойстик для управления

    :param device: - устройство, которым управляем
    :param current_angle: текущий угол
    :param start_angle: стартовый угол (нужен, для того чтобы вернуться на стартовый угол)
    :param end_angle: конечный угол сканирования (поворачиваем устройство на угол, задаём конечный угол, до которого будет поворачиваться устройство)
    :param time_sleep: время задержки (нужно для поворота на определённый угол (когда устройство поворачивает на определённый угол оно не может возвращать текущее положение устройства))
    :param url_read_cam_data: URL для формирования данных об съёмке (first line/last line, gain, tripod capture lines и тд. по параметрам съёмки)
    :param url_start_scan: URL для начала сканирования (через POST запрос)
    :param url_create_hypercube: на будущее дописать создание гипперкуба
    :param url_hypercube: та же шляпа для гипперкуба
    :param header: для записи по URL именно спектральной сьёмки

    """

    def __init__(self, device):
        self.device = device
        self.current_angle = 0
        self.start_angle = 0
        self.end_angle = 0
        self.time_sleep = 0
        self.speed = 0

    def set_info_scan(self, current_angle, end_angle, time_sleep, speed):
        self.start_angle = current_angle + float(end_angle/2)
        self.end_angle = current_angle - float(end_angle/2)
        if end_angle < 0:
            self.end_angle = 360 - self.end_angle
        logging.info(f"Start angle, End angle: {self.start_angle, self.end_angle}")
        self.time_sleep = time_sleep
        self.speed = self.device.speed[speed]
        logging.info(f"Speed: {self.speed}")

    def start_scan(self, current_angle):
        if current_angle <= self.end_angle:
            logging.info(f"Print current angle, end angle: {current_angle, self.end_angle}")
            self.device.stop()
            time.sleep(self.time_sleep)
            self.device.set_pan_position(self.start_angle)
            time.sleep(7)
        else:
            self.device.pan_left(self.speed)

    async def start_scan_post_get(self):
        pass
    def stop(self):
        self.device.stop()

