import pygame


class Button:
    def __init__(self, surface, color_inactive, color_active, text_color, button_rect, font_text):
        """
        Инициализация кнопки

        :param surface: Размеры поверхности кнопки (width, height)
        :param color_inactive: Цвет неактивной кнопки
        :param color_active: Цвет активной кнопки (при наведении)
        :param text_color: Цвет текста
        :param button_rect: Позиция и размер кнопки (x, y, width, height)
        :param font_text: Шрифт текста (name, size)
        """
        self.button_surface = pygame.Surface((surface[0], surface[1]), pygame.SRCALPHA)  # Добавляем прозрачность
        self.color_inactive = pygame.Color(color_inactive)
        self.color_active = pygame.Color(color_active)
        self.text_color = pygame.Color(text_color)
        self.button_rect = pygame.Rect(button_rect)
        self.font = pygame.font.SysFont(*font_text)
        self.text = ""
        self.text_surface = None
        self.is_hovered = False

    def show_text(self, text_button):
        """Установка текста на кнопке"""
        self.text = text_button
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self._update_button_appearance()

    def _update_button_appearance(self):
        """Обновление внешнего вида кнопки"""
        # Заливаем поверхность прозрачным цветом
        self.button_surface.fill((0, 0, 0, 0))

        # Рисуем прямоугольник кнопки
        color = self.color_active if self.is_hovered else self.color_inactive
        pygame.draw.rect(self.button_surface, color,
                         (0, 0, self.button_rect.width, self.button_rect.height),
                         border_radius=10)  # Добавляем скругленные углы

        # Если есть текст, центрируем его
        if self.text_surface:
            text_rect = self.text_surface.get_rect(
                center=(self.button_rect.width / 2, self.button_rect.height / 2))
            self.button_surface.blit(self.text_surface, text_rect)

    def update(self, mouse_pos):
        """Обновление состояния кнопки (наведение)"""
        self.is_hovered = self.button_rect.collidepoint(mouse_pos)
        self._update_button_appearance()
        return self.is_hovered

    def is_clicked(self, event):
        """Проверка клика по кнопке"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.button_rect.collidepoint(event.pos)
        return False

    def draw(self, screen):
        """Отрисовка кнопки на экране"""
        screen.blit(self.button_surface, self.button_rect)

    # Геттеры и сеттеры
    @property
    def x(self):
        return self.button_rect.x

    @property
    def y(self):
        return self.button_rect.y

    @x.setter
    def x(self, value):
        self.button_rect.x = value

    @y.setter
    def y(self, value):
        self.button_rect.y = value

    def set_colors(self, inactive=None, active=None, text=None):
        """Установка цветов кнопки"""
        if inactive: self.color_inactive = pygame.Color(inactive)
        if active: self.color_active = pygame.Color(active)
        if text: self.text_color = pygame.Color(text)
        if self.text:  # Пересоздаем текст, если он был
            self.show_text(self.text)