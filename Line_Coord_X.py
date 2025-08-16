import pygame
import math


class VisionX:
    def __init__(self, base_pos, radius,
                 line_color=(255, 0, 0), circle_color=(0, 255, 0),
                 font_size=20, marker_step=10):
        """
        Класс для визуализации углов обзора с маркерами

        :param base_pos: (x, y) - центр визуализации
        :param radius: радиус окружности
        :param line_color: цвет линии направления
        :param circle_color: цвет окружности и маркеров
        :param font_size: размер шрифта для маркеров
        :param marker_step: шаг маркеров в градусах
        """
        self.base_pos = list(base_pos)
        self.radius = radius
        self.line_color = line_color
        self.circle_color = circle_color
        self.angle = 0
        self.font = pygame.font.SysFont('Arial', font_size)
        self.marker_step = marker_step
        self.line_width = 4
        self.circle_width = 2

    def set_angle(self, angle):
        """Установка угла направления (0-360 градусов)"""
        self.angle = angle % 360

    def draw(self, surface):
        """Отрисовка всего компонента"""
        self._draw_circle(surface)
        self._draw_direction_line(surface)
        self._draw_angle_markers(surface)

    def _draw_circle(self, surface):
        """Отрисовка базовой окружности"""
        pygame.draw.circle(
            surface, self.circle_color,
            self.base_pos, self.radius, self.circle_width
        )

    def _draw_direction_line(self, surface):
        """Отрисовка линии направления"""
        angle_rad = math.radians(270 + self.angle)  # 0° сверху
        end_pos = (
            self.base_pos[0] + self.radius * math.cos(angle_rad),
            self.base_pos[1] + self.radius * math.sin(angle_rad)
        )
        pygame.draw.line(
            surface, self.line_color,
            self.base_pos, end_pos, self.line_width
        )

    def _draw_angle_markers(self, surface):
        """Отрисовка маркеров углов"""
        text_offset = 15  # Отступ текста от окружности

        for angle in range(0, 360, self.marker_step):
            angle_rad = math.radians(angle - 90)  # 0° сверху


            # Текст угла
            text_pos = (
                self.base_pos[0] + (self.radius + text_offset) * math.cos(angle_rad),
                self.base_pos[1] + (self.radius + text_offset) * math.sin(angle_rad)
            )

            text_surface = self.font.render(str(angle), True, self.circle_color)
            text_rect = text_surface.get_rect(center=text_pos)
            surface.blit(text_surface, text_rect)