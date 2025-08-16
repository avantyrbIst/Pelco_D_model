import pygame


class VisionY:
    def __init__(self, max_angle, min_angle, line_start, line_end,
                 color_text=(255, 255, 255), color_line=(0, 255, 0),
                 marker_length=15, text_offset=30, font_size=24):
        """
        Вертикальный индикатор угла с ползунком

        :param max_angle: Максимальный угол (положительный)
        :param min_angle: Минимальный угол (отрицательный)
        :param line_start: (x, y) - начальная точка основной линии
        :param line_end: (x, y) - конечная точка основной линии
        :param color_text: Цвет текста
        :param color_line: Цвет линий
        :param marker_length: Длина маркеров
        :param text_offset: Отступ текста от линии
        :param font_size: Размер шрифта
        """
        self.max_angle = max_angle
        self.min_angle = min_angle
        self.line_start = line_start
        self.line_end = line_end
        self.color_text = color_text
        self.color_line = color_line
        self.marker_length = marker_length
        self.text_offset = text_offset
        self.angle = 0  # Текущий угол
        self.font = pygame.font.SysFont('Arial', font_size)
        self.slider_width = 30
        self.line_width = 4
        self.marker_y = 0

        # Предварительные вычисления
        self.line_length = line_end[1] - line_start[1]
        self.angle_range = max_angle - min_angle

    def set_angle(self, angle):
        """Установка текущего угла (ограниченного min/max)"""
        self.angle = max(self.min_angle, min(self.max_angle, angle))
        self.marker_y = self._angle_to_y(self.angle)

    def draw(self, surface):
        """Отрисовка всего компонента"""
        self._draw_main_line(surface)
        self._draw_angle_markers(surface)
        self._draw_slider(surface)

    def _angle_to_y(self, angle):
        """Конвертирует угол в Y-координату на линии"""
        return self.line_start[1] + ((angle - self.min_angle) / self.angle_range) * self.line_length

    def _draw_main_line(self, surface):
        """Отрисовка основной вертикальной линии"""
        pygame.draw.line(
            surface, self.color_line,
            (self.line_start[0], self.line_start[1]),
            (self.line_start[0], self.line_end[1]),
            self.line_width
        )

    def _draw_angle_markers(self, surface):
        """Отрисовка маркеров углов"""
        for angle in range(int(self.min_angle), int(self.max_angle) + 1, 5):
            y_pos = self._angle_to_y(angle)

            # Линия маркера
            pygame.draw.line(
                surface, self.color_line,
                (self.line_start[0] - self.marker_length, y_pos),
                (self.line_start[0] + self.marker_length, y_pos),
                2
            )

            # Подпись для каждого 10-го градуса
            if angle % 10 == 0 or angle in (self.min_angle, self.max_angle):
                text = self.font.render(str(angle), True, self.color_text)
                text_rect = text.get_rect(center=(self.line_start[0] - self.text_offset, y_pos))
                surface.blit(text, text_rect)

    def _draw_slider(self, surface):
        """Отрисовка ползунка текущего угла"""
        y_pos = self._angle_to_y(self.angle)

        # Горизонтальная линия ползунка
        pygame.draw.line(
            surface, self.color_text,
            (self.line_start[0] - self.slider_width, y_pos),
            (self.line_start[0] + self.slider_width, y_pos),
            self.line_width
        )

        # Текст текущего угла
        angle_text = self.font.render(f"{self.angle:.1f}°", True, self.color_text)
        surface.blit(angle_text, (self.line_start[0] + self.slider_width + 10, y_pos - 10))

    def handle_event(self, event):
        """Обработка событий для ручного управления"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self._is_near_line(event.pos):
                self._update_angle_from_y(event.pos[1])
                return True
        elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
            if self._is_near_line(event.pos):
                self._update_angle_from_y(event.pos[1])
                return True
        return False

    def _is_near_line(self, pos):
        """Проверяет, находится ли позиция рядом с линией"""
        return (abs(pos[0] - self.line_start[0]) < self.slider_width * 2 and
                self.line_start[1] <= pos[1] <= self.line_end[1])

    def _update_angle_from_y(self, y_pos):
        """Обновляет угол на основе Y-координаты"""
        ratio = (y_pos - self.line_start[1]) / self.line_length
        self.set_angle(self.min_angle + ratio * self.angle_range)









































"""

device = Pelco('/dev/ttyUSB0')



def get_angle():
    device.query_tilt_position()
    angle = device.query_tilt_position_read_response()
    return float(angle[1])
# Инициализация Pygame
pygame.init()

# Цвета
BLACK = (0, 0, 0)
GREEN = (0, 122, 0)
WHITE = (255, 255, 255)

# Параметры экрана
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

line_start_x, line_start_y = 500, 300
line_end_x, line_end_y = 500, 100
LINE_LENGTH = line_end_y - line_start_y

# Параметры полосы
MIN_ANGLE = 0
MAX_ANGLE = 53
  # Текущий угол от 0 до 53

# Шрифт для отображения градусов
font = pygame.font.SysFont('Arial', 16)


clock = pygame.time.Clock()
FPS = 60


def draw_angle_markers():
    Рисуем маркеры углов и цифры вдоль вертикальной полосы
    marker_length = 15
    text_offset = 25

    for angle in range(MIN_ANGLE, MAX_ANGLE + 1, 5):  # Каждые 5 градусов
        # Позиция маркера (линейная интерполяция)
        marker_y = line_start_y + (angle / MAX_ANGLE) * LINE_LENGTH

        # Горизонтальная линия маркера
        pygame.draw.line(screen, GREEN,
                         (line_start_x - marker_length, marker_y),
                         (line_start_x + marker_length, marker_y), 2)

        # Текст с градусами
        if angle % 10 == 0 or angle == MAX_ANGLE:  # Подписываем каждые 10 градусов
            text = font.render(str(angle), True, WHITE)
            text_rect = text.get_rect(center=(line_start_x - text_offset, marker_y))
            screen.blit(text, text_rect)


running = True
while running:
    dt = clock.tick(FPS) / 1000.0  # время одного кадра в секундах

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYUP:
            device.stop()

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        device.tilt_up(device.speed[2])

    elif keys[pygame.K_RIGHT]:
        device.tilt_down(device.speed[2])

    current_angle = get_angle()
    # Ограничение угла
    current_angle = max(MIN_ANGLE, min(MAX_ANGLE, current_angle))

    # Вычисление позиции ползунка
    slider_y = line_start_y + (current_angle / MAX_ANGLE) * LINE_LENGTH
    

    # Отрисовка
    screen.fill(BLACK)

    # Основная вертикальная линия
    pygame.draw.line(screen, GREEN, (line_start_x, line_start_y), (line_start_x, line_end_y), 4)

    # Маркеры углов
    draw_angle_markers()

    # Ползунок (горизонтальная линия)
    pygame.draw.line(screen, WHITE,
                     (line_start_x - 30, slider_y),
                     (line_start_x + 30, slider_y), 4)

    # Отображение текущего угла
    angle_text = font.render(f"{current_angle:.1f}°", True, WHITE)
    screen.blit(angle_text, (line_start_x + 40, slider_y - 10))

    pygame.display.flip()

pygame.quit()

"""