import pygame


class InputField:
    def __init__(self, x, y, width, height,
                 inactive_color, active_color,
                 text_color, font, placeholder=""):
        """
        Класс текстового поля ввода

        :param x, y: Позиция поля
        :param width, height: Размеры
        :param inactive_color: Цвет неактивного поля
        :param active_color: Цвет активного поля
        :param text_color: Цвет текста
        :param font: Шрифт (pygame.font.Font)
        :param placeholder: Подсказка (необязательно)
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.inactive_color = inactive_color
        self.active_color = active_color
        self.text_color = text_color
        self.font = font
        self.placeholder = placeholder
        self.text = ""
        self.active = False
        self.cursor_visible = False
        self.cursor_timer = 0
        self.cursor_position = 0
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)

    def handle_event(self, event):
        """Обработка событий"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Активация/деактивация по клику
            self.active = self.rect.collidepoint(event.pos)
            if self.active:
                # Рассчитываем позицию курсора
                self.cursor_position = len(self.text)
                self.cursor_visible = True
                self.cursor_timer = pygame.time.get_ticks()
            return self.active

        if not self.active:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "ENTER"
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:max(0, self.cursor_position - 1)] + self.text[self.cursor_position:]
                self.cursor_position = max(0, self.cursor_position - 1)
            elif event.key == pygame.K_DELETE:
                self.text = self.text[:self.cursor_position] + self.text[self.cursor_position + 1:]
            elif event.key == pygame.K_LEFT:
                self.cursor_position = max(0, self.cursor_position - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_position = min(len(self.text), self.cursor_position + 1)
            else:
                # Добавляем символ
                self.text = self.text[:self.cursor_position] + event.unicode + self.text[self.cursor_position:]
                self.cursor_position += len(event.unicode)

            self.cursor_visible = True
            self.cursor_timer = pygame.time.get_ticks()

        return False

    def update(self):
        """Обновление состояния курсора (мигание)"""
        if self.active:
            current_time = pygame.time.get_ticks()
            if current_time - self.cursor_timer > 500:  # Мигание каждые 500 мс
                self.cursor_visible = not self.cursor_visible
                self.cursor_timer = current_time

    def draw(self, screen):
        """Отрисовка поля ввода"""
        # Фон
        color = self.active_color if self.active else self.inactive_color
        pygame.draw.rect(screen, color, self.rect, 2)

        # Текст или плейсхолдер
        display_text = self.text if self.text else self.placeholder
        text_color = self.text_color if self.text else (150, 150, 150)  # Серый для плейсхолдера

        text_surface = self.font.render(display_text, True, text_color)

        # Выравнивание текста (с отступом)
        text_rect = text_surface.get_rect(
            midleft=(self.rect.x + 5, self.rect.centery)
        )

        # Обрезаем текст, если он не помещается
        max_width = self.rect.width - 10
        if text_surface.get_width() > max_width:
            # Создаем подповерхность с обрезанным текстом
            cropped_text = pygame.Surface((max_width, text_surface.get_height()), pygame.SRCALPHA)
            cropped_text.blit(text_surface, (0, 0),
                              (text_surface.get_width() - max_width, 0, max_width, text_surface.get_height()))
            screen.blit(cropped_text,
                        (self.rect.x + 5, self.rect.y + (self.rect.height - text_surface.get_height()) // 2))
        else:
            screen.blit(text_surface, text_rect)

        # Курсор (если активно и видно)
        if self.active and self.cursor_visible:
            cursor_x = text_rect.left + self.font.size(self.text[:self.cursor_position])[0]
            pygame.draw.line(
                screen, self.text_color,
                (cursor_x, self.rect.y + 5),
                (cursor_x, self.rect.y + self.rect.height - 5),
                2
            )

    def get_text(self):
        """Получить введённый текст"""
        return self.text

    def clear(self):
        """Очистить поле"""
        self.text = ""
        self.cursor_position = 0