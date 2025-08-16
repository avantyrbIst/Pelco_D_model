import pygame
import math

class Joystick:
    def __init__(self, base_pos, base_radius, knob_radius,
                 base_color=(100, 100, 100), knob_color=(70, 70, 70)):
        """
        Виртуальный джойстик для управления

        :param base_pos: (x, y) - позиция центра основания
        :param base_radius: радиус основания
        :param knob_radius: радиус ручки
        :param base_color: цвет основания
        :param knob_color: цвет ручки
        """
        self.base_pos = list(base_pos)
        self.base_radius = base_radius
        self.knob_radius = knob_radius
        self.knob_pos = list(base_pos)  # Начинаем в центре
        self.dragging = False
        self.base_color = base_color
        self.knob_color = knob_color
        self.active = False
        self.last_vector = (0, 0)

    def draw(self, surface):
        """Отрисовка джойстика на указанной поверхности"""
        # Рисуем основание
        pygame.draw.circle(
            surface, self.base_color,
            self.base_pos, self.base_radius, 3
        )

        # Рисуем ручку
        pygame.draw.circle(
            surface, self.knob_color,
            [int(x) for x in self.knob_pos], self.knob_radius
        )

        # Подсветка если активен
        if self.active:
            pygame.draw.circle(
                surface, (255, 255, 0),  # Желтый контур
                self.base_pos, self.base_radius + 3, 2
            )

    def handle_event(self, event):
        """Обработка событий мыши"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Проверяем клик по ручке
            if math.dist(event.pos, self.knob_pos) <= self.knob_radius:
                self.dragging = True
                self.active = True
                return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self._reset_position()
            return True

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_knob_position(event.pos)
            return True

        return False

    def _update_knob_position(self, mouse_pos):
        """Обновление позиции ручки с ограничением радиуса"""
        dx = mouse_pos[0] - self.base_pos[0]
        dy = mouse_pos[1] - self.base_pos[1]
        distance = math.hypot(dx, dy)

        if distance <= self.base_radius:
            self.knob_pos = list(mouse_pos)
        else:
            # Ограничиваем позицию границей основания
            angle = math.atan2(dy, dx)
            self.knob_pos = [
                self.base_pos[0] + self.base_radius * math.cos(angle),
                self.base_pos[1] + self.base_radius * math.sin(angle)
            ]

        self.last_vector = self.get_vector()

    def _reset_position(self):
        """Сброс ручки в центр"""
        self.knob_pos = list(self.base_pos)
        self.dragging = False
        self.active = False
        self.last_vector = (0, 0)

    def get_vector(self):
        """
        Возвращает нормализованный вектор направления (x, y)
        в диапазоне [-1, 1] для обеих осей
        """
        dx = self.knob_pos[0] - self.base_pos[0]
        dy = self.knob_pos[1] - self.base_pos[1]

        # Нормализация
        norm_x = dx / self.base_radius if self.base_radius > 0 else 0
        norm_y = dy / self.base_radius if self.base_radius > 0 else 0

        return (max(-1, min(1, norm_x)),
                max(-1, min(1, norm_y)))
