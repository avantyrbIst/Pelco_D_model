from Line_Coord_X import VisionX
from Line_Coord_Y import VisionY
from Joystick_Motion import Joystick
from Button import Button
from Input_String import InputField
from PelcoFramework import Pelco
from Scanner import Scanner
import requests
import json
import pygame


def get_pos_x(device):
    device.query_pan_position()
    return float(device.query_pan_position_read_response()[1])

def get_pos_y(device):
    device.query_tilt_position()
    value = float(device.query_tilt_position_read_response()[1])
    if 318 <= value <= 360:
        value -= 318
    else:
        value += 42
    return value


pygame.init()

def main():

    screen = pygame.display.set_mode((1080, 720))
    pygame.display.set_caption("Joystick")
    clock = pygame.time.Clock()
    device = Pelco('/dev/ttyUSB0')

    """ ============================== Создание сканера ============================== """

    scanner = Scanner(device)
    scan = False
    post_scan = False

    """ ============================== Создание кнопок ============================== """
    button_start = Button(
        surface=(200, 50),
        color_inactive="white",
        color_active="blue",
        text_color="black",
        button_rect=(100, 100, 200, 50),
        font_text=("Arial", 16)
    )
    button_start.show_text("Сканировать")


    button_stop = Button(
        surface=(200, 50),
        color_inactive="white",
        color_active="blue",
        text_color="black",
        button_rect=(100, 165, 200, 50),
        font_text=("Arial", 16)
    )
    button_stop.show_text("Остановить")

    button_take_photo = Button(
        surface=(200, 50),
        color_inactive="white",
        color_active="blue",
        text_color="black",
        button_rect=(100, 230, 200, 50),
        font_text=("Arial", 16)
    )
    button_take_photo.show_text("Снимок")

    """ ============================== Создание строки ввода ============================== """
    input_field = InputField(
        100, 300, 200, 40,
        inactive_color=(100, 100, 100),
        active_color=(0, 0, 255),
        text_color=(0, 0, 0),
        font=pygame.font.Font(None, 24),
        placeholder="Введите диапазон..."
    )

    """ ============================== Создание джойстик ============================== """
    joystick = Joystick(
        base_pos=(200, 500),
        base_radius=100,
        knob_radius=30,
        base_color=(50, 50, 80),
        knob_color=(90, 90, 120)
    )

    """ ============================== Создание визуализацию углов X ============================== """
    vision = VisionX(
        base_pos=(600, 300),
        radius=200,
        line_color=(255, 0, 0),
        circle_color=(0, 0, 0),
        marker_step=10
    )

    """ ============================== Создание визуализацию углов Y ============================== """
    vision_y = VisionY(
        max_angle=117,
        min_angle=0,
        line_start=(900, 500),
        line_end=(900, 100),
        color_text=(255, 255, 255),
        color_line=(0, 0, 0),
        marker_length=20,
        text_offset=40
    )

    running = True
    while running:

        screen.fill((147, 204, 135))

        mouse_pos = pygame.mouse.get_pos()

        angle_x = get_pos_x(device)
        angle_y = get_pos_y(device)
        button_start.update(mouse_pos)
        button_stop.update(mouse_pos)
        button_take_photo.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if button_start.is_clicked(event):
                try:
                    end_angle, time_sleep, speed = input_field.get_text().split(" ")
                    scan = True
                    end_angle = float(end_angle)
                    time_sleep = float(time_sleep)
                    speed = int(speed)
                    scanner.set_info_scan(angle_x, end_angle, time_sleep, speed)
                    print("Сканировать")
                except ValueError:
                    print("Ошибка: введите корректный угол")

            elif button_stop.is_clicked(event):
                scan = False
                scanner.stop()

            elif button_take_photo.is_clicked(event):
                pass

            result = input_field.handle_event(event)
            if result == "ENTER":
                print("Введён угол:", input_field.get_text())

            joystick.handle_event(event)

            vision_y.handle_event(event)

        button_start.draw(screen)
        button_stop.draw(screen)
        button_take_photo.draw(screen)

        input_field.update()
        input_field.draw(screen)

        direction = joystick.get_vector()
        device.manual_control(direction[0], direction[1])

        joystick.draw(screen)

        vision.set_angle(angle_x)
        vision.draw(screen)

        vision_y.set_angle(angle_y)
        vision_y.draw(screen)

        if scan:
            scanner.start_scan(angle_x)
            #todo подумай как сделать единичный пост запрос


        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()