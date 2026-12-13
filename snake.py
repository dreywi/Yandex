import pygame
import random

# Размеры окна и сетки
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
CELL_SIZE = 20
FPS = 20

# Цвета
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Начальная позиция змейки — центр экрана, выровненный по сетке
START_X = SCREEN_WIDTH // 2 // CELL_SIZE * CELL_SIZE
START_Y = SCREEN_HEIGHT // 2 // CELL_SIZE * CELL_SIZE


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, position, body_color):
        """Инициализирует позицию и цвет объекта."""
        self.position = position
        self.body_color = body_color

    def draw(self, surface):
        """Абстрактный метод отрисовки, переопределяется в наследниках."""
        pass


class Apple(GameObject):
    """Класс яблока: рисует квадрат и умеет менять позицию."""

    def __init__(self):
        """Создаёт яблоко красного цвета в случайной позиции."""
        super().__init__(position=(0, 0), body_color=RED)
        self.randomize_position()

    def randomize_position(self):
        """Задаёт случайную позицию яблока, выровненную по сетке."""
        x = random.randrange(0, SCREEN_WIDTH, CELL_SIZE)
        y = random.randrange(0, SCREEN_HEIGHT, CELL_SIZE)
        self.position = (x, y)

    def draw(self, surface):
        """Отрисовывает яблоко на поверхности."""
        rect = pygame.Rect(self.position, (CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)


class Snake(GameObject):
    """Класс змейки: движение, отрисовка, сброс."""

    def __init__(self):
        """Инициализирует змейку из одной головы в центре экрана."""
        super().__init__(position=(START_X, START_Y), body_color=GREEN)
        self.length = 1
        self.positions = [(START_X, START_Y)]
        self.direction = (CELL_SIZE, 0)   # движение вправо
        self.next_direction = None
        self.erased_tail = None

    def update_direction(self):
        """Применяет следующее направление, если оно не противоположно текущему."""
        if self.next_direction is None:
            return
        dx, dy = self.next_direction
        cur_dx, cur_dy = self.direction
        # Разворот на 180° запрещён: сумма векторов = (0, 0)
        if dx + cur_dx == 0 and dy + cur_dy == 0:
            self.next_direction = None
            return
        self.direction = self.next_direction
        self.next_direction = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self):
        """Двигает змейку на одну ячейку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_x = (head_x + dx) % SCREEN_WIDTH
        new_y = (head_y + dy) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        # Вставляем новую голову в начало списка
        self.positions.insert(0, new_head)

        # Если длина не выросла — удаляем хвост
        self.erased_tail = None
        if len(self.positions) > self.length:
            self.erased_tail = self.positions.pop()

    def draw(self, surface):
        """Отрисовывает змейку и затирает след удалённого хвоста."""
        # Затираем след удалённого хвоста
        if self.erased_tail is not None:
            rect = pygame.Rect(self.erased_tail, (CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(surface, BLACK, rect)

        # Рисуем все сегменты змейки
        for pos in self.positions:
            rect = pygame.Rect(pos, (CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(surface, self.body_color, rect)

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [(START_X, START_Y)]
        self.direction = (CELL_SIZE, 0)
        self.next_direction = None
        self.erased_tail = None


def handle_keys(snake):
    """Обрабатывает нажатия клавиш и задаёт следующее направление."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                snake.next_direction = (0, -CELL_SIZE)
            elif event.key == pygame.K_DOWN:
                snake.next_direction = (0, CELL_SIZE)
            elif event.key == pygame.K_LEFT:
                snake.next_direction = (-CELL_SIZE, 0)
            elif event.key == pygame.K_RIGHT:
                snake.next_direction = (CELL_SIZE, 0)


def main():
    """Запускает игру «Змейка»."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Змейка")
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple()

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Съела яблоко?
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Столкновение с собой (голова совпала с сегментом тела)
        head = snake.get_head_position()
        if head in snake.positions[1:]:
            snake.reset()

        screen.fill(BLACK)
        apple.draw(screen)
        snake.draw(screen)
        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
