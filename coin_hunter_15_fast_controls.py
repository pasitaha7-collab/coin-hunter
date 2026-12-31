
import pygame
import random
import json
import math
import os

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 23, bold=True)
BIG = pygame.font.SysFont("arial", 43, bold=True)
SMALL = pygame.font.SysFont("arial", 17, bold=True)

WHITE = (255, 255, 255)
RED = (240, 60, 60)
GREEN = (50, 220, 100)
BLUE = (60, 150, 255)
GOLD = (255, 210, 30)
PURPLE = (180, 70, 255)

DATA_FILE = "coin_hunter_15_data.json"

def load_data():
    default = {
        "coins": 0,
        "best": 0,
        "skin": 0,
        "weapon": 1,
        "missions": [False, False, False]
    }
    try:
        with open(DATA_FILE, "r") as f:
            saved = json.load(f)
        default.update(saved)
    except:
        pass
    return default

data = load_data()

def save_data():
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)
    except:
        pass

def draw_text(msg, x, y, color=WHITE, font=FONT, center=False):
    img = font.render(str(msg), True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(img, rect)

def button(rect, label, color=BLUE):
    pygame.draw.rect(screen, color, rect, border_radius=14)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=14)
    draw_text(label, rect.centerx, rect.centery, WHITE, FONT, True)


# کنترل‌ها
LEFT = pygame.Rect(15, H-115, 115, 90)
RIGHT = pygame.Rect(W-130, H-115, 115, 90)

FIRE = pygame.Rect(W//2-125, H-115, 110, 90)
SHIELD = pygame.Rect(W//2+15, H-115, 110, 90)
POWER = pygame.Rect(W//2-65, H-220, 130, 65)

# لمس انگشت‌ها و ماوس
active_touches = {}
mouse_position = None
mouse_held = False


# پس‌زمینه‌ها از قبل ساخته می‌شوند تا هر فریم سنگین نشود
backgrounds = []

bg_colors = [
    ((10, 15, 45), (25, 30, 75)),
    ((10, 40, 45), (20, 80, 80)),
    ((45, 15, 45), (85, 30, 85))
]

for top, bottom in bg_colors:
    surface = pygame.Surface((W, H))
    for y in range(0, H, 5):
        ratio = y / max(1, H)
        color = tuple(
            int(top[i] * (1-ratio) + bottom[i] * ratio)
            for i in range(3)
        )
        pygame.draw.rect(surface, color, (0, y, W, 5))

    rng = random.Random(10)
    for _ in range(65):
        pygame.draw.circle(
            surface, WHITE,
            (rng.randint(0, W-1), rng.randint(0, H-1)), 1
        )

    backgrounds.append(surface)


def new_game():
    return {
        "player": pygame.Rect(W//2-20, H-260, 40, 45),
        "hp": 3,
        "score": 0,
        "level": 1,
        "coins": 0,
        "enemies": [],
        "bullets": [],
        "coins_list": [],
        "boss": None,
        "boss_hp": 0,
        "special": 0,
        "shield": 0.0,
        "kills": 0,
        "spawn": 0.0,
        "fire_timer": 0.0,
        "bg": 0
    }


game = new_game()
page = "menu"


def background():
    screen.blit(backgrounds[game["bg"] % len(backgrounds)], (0, 0))


def spawn_enemy():
    kind = random.choice(["normal", "fast", "heavy"])
    size = {"normal": 34, "fast": 27, "heavy": 46}[kind]

    game["enemies"].append({
        "rect": pygame.Rect(
            random.randint(20, max(20, W-60)), -60, size, size
        ),
        "kind": kind,
        "hp": {"normal": 2, "fast": 1, "heavy": 4}[kind]
    })


def spawn_boss():
    game["boss"] = pygame.Rect(W//2-65, 75, 130, 90)
    game["boss_hp"] = 20 + game["level"]*4


def fire_bullet():
    p = game["player"]
    game["bullets"].append(
        pygame.Rect(p.centerx-5, p.top-20, 10, 25)
    )


def draw_game():
    background()

    p = game["player"]

    skins = [
        (50, 190, 255),
        (80, 255, 100),
        (255, 100, 190)
    ]

    pygame.draw.rect(
        screen, skins[data["skin"] % 3],
        p, border_radius=10
    )

    pygame.draw.circle(
        screen, WHITE,
        (p.centerx, p.centery-7), 7
    )

    if game["shield"] > 0:
        pygame.draw.circle(screen, BLUE, p.center, 38, 3)

    for enemy in game["enemies"]:
        color = {
            "normal": RED,
            "fast": GOLD,
            "heavy": PURPLE
        }[enemy["kind"]]

        pygame.draw.rect(
            screen, color, enemy["rect"], border_radius=8
        )

    for bullet in game["bullets"]:
        pygame.draw.rect(screen, GOLD, bullet)

    for coin in game["coins_list"]:
        pygame.draw.circle(screen, GOLD, coin.center, 10)
        pygame.draw.circle(screen, WHITE, coin.center, 10, 2)

    boss = game["boss"]

    if boss:
        pygame.draw.rect(screen, PURPLE, boss, border_radius=15)

        maximum = 20 + game["level"]*4
        width = int(
            boss.width * max(0, game["boss_hp"]) / maximum
        )

        pygame.draw.rect(
            screen, RED,
            (boss.x, boss.y-14, boss.width, 8)
        )

        pygame.draw.rect(
            screen, GREEN,
            (boss.x, boss.y-14, width, 8)
        )

        draw_text(
            "BOSS", boss.centerx, boss.y-35,
            WHITE, SMALL, True
        )

    draw_text("Score: " + str(game["score"]), 15, 12)
    draw_text(
        "Coins: " + str(data["coins"]+game["coins"]),
        15, 42, GOLD
    )
    draw_text("Level: " + str(game["level"]), 15, 72)
    draw_text("HP: " + str(game["hp"]), 15, 102, RED)

    pygame.draw.rect(
        screen, (60, 60, 60),
        (W-175, 20, 155, 18)
    )

    pygame.draw.rect(
        screen, BLUE,
        (W-175, 20, int(155*game["special"]/100), 18)
    )

    draw_text("POWER", W-175, 43, WHITE, SMALL)

    button(LEFT, "LEFT")
    button(RIGHT, "RIGHT")
    button(FIRE, "FIRE", RED)
    button(SHIELD, "SHIELD", PURPLE)
    button(POWER, "POWER", GREEN)


def finish_game():
    global page

    data["coins"] += game["coins"]
    data["best"] = max(data["best"], game["score"])

    if game["kills"] >= 10:
        data["missions"][0] = True

    if game["score"] >= 500:
        data["missions"][1] = True

    if game["level"] >= 5:
        data["missions"][2] = True

    save_data()
    page = "over"


def use_power():
    if game["special"] < 100:
        return

    game["special"] = 0

    for enemy in game["enemies"][:]:
        game["enemies"].remove(enemy)
        game["score"] += 10
        game["coins"] += 2
        game["kills"] += 1

    if game["boss"]:
        game["boss_hp"] -= 15

        if game["boss_hp"] <= 0:
            game["boss"] = None
            game["score"] += 100
            game["coins"] += 30
            game["level"] += 1


def get_touch_points():
    points = list(active_touches.values())

    if mouse_held and mouse_position:
        points.append(mouse_position)

    return points


def handle_game_press(pos):
    if SHIELD.collidepoint(pos):
        game["shield"] = 3.0

    elif POWER.collidepoint(pos):
        use_power()


def update_game(dt):
    p = game["player"]

    points = get_touch_points()

    # حرکت سریع و مستقل از FPS
    moving_left = any(LEFT.collidepoint(pos) for pos in points)
    moving_right = any(RIGHT.collidepoint(pos) for pos in points)

    move_speed = 540

    if moving_left:
        p.x -= int(move_speed * dt)

    if moving_right:
        p.x += int(move_speed * dt)

    p.x = max(0, min(W-p.width, p.x))

    # سپر
    if game["shield"] > 0:
        game["shield"] = max(0, game["shield"]-dt)

    # شلیک پیوسته
    firing = any(FIRE.collidepoint(pos) for pos in points)

    if firing and game["fire_timer"] <= 0:
        fire_bullet()
        game["fire_timer"] = 0.20

    if game["fire_timer"] > 0:
        game["fire_timer"] -= dt

    # ساخت دشمن‌ها
    game["spawn"] += dt

    spawn_delay = max(0.30, 0.92-game["level"]*0.035)

    if game["spawn"] >= spawn_delay:
        spawn_enemy()
        game["spawn"] = 0

    # حرکت دشمن‌ها
    for enemy in game["enemies"][:]:
        speed = {
            "normal": 180,
            "fast": 300,
            "heavy": 120
        }[enemy["kind"]]

        enemy["rect"].y += int(
            (speed + game["level"]*8) * dt
        )

        if enemy["rect"].colliderect(p):
            if game["shield"] <= 0:
                game["hp"] -= 1
                game["shield"] = 1.1

            game["enemies"].remove(enemy)

        elif enemy["rect"].top > H:
            game["enemies"].remove(enemy)

    # گلوله‌ها
    for bullet in game["bullets"][:]:
        bullet.y -= int(720 * dt)

        if bullet.bottom < 0:
            game["bullets"].remove(bullet)
            continue

        hit = False

        for enemy in game["enemies"][:]:
            if bullet.colliderect(enemy["rect"]):
                enemy["hp"] -= data["weapon"]

                if bullet in game["bullets"]:
                    game["bullets"].remove(bullet)

                hit = True

                if enemy["hp"] <= 0:
                    game["enemies"].remove(enemy)

                    game["score"] += 10
                    game["coins"] += 2
                    game["kills"] += 1
                    game["special"] = min(
                        100, game["special"]+12
                    )

                    game["coins_list"].append(
                        pygame.Rect(
                            enemy["rect"].centerx-10,
                            enemy["rect"].centery-10,
                            20, 20
                        )
                    )

                break

        boss = game["boss"]

        if not hit and boss and bullet in game["bullets"]:
            if bullet.colliderect(boss):
                game["bullets"].remove(bullet)
                game["boss_hp"] -= data["weapon"]*2

                if game["boss_hp"] <= 0:
                    game["boss"] = None
                    game["score"] += 100
                    game["coins"] += 30
                    game["special"] = 100
                    game["level"] += 1

    # باس
    boss = game["boss"]

    if boss:
        boss.x = int(
            W//2-boss.width//2
            + math.sin(pygame.time.get_ticks()/700)* (W*0.25)
        )

        boss.x = max(0, min(W-boss.width, boss.x))

        if boss.colliderect(p) and game["shield"] <= 0:
            game["hp"] -= 1
            game["shield"] = 1.5

    # سکه‌ها
    for coin in game["coins_list"][:]:
        coin.y += int(180 * dt)

        if coin.colliderect(p):
            game["coins"] += 1
            game["coins_list"].remove(coin)

        elif coin.y > H:
            game["coins_list"].remove(coin)

    # افزایش مرحله
    if game["score"] >= game["level"]*100:
        game["level"] += 1
        game["bg"] = (game["bg"]+1) % 3

        if game["level"] % 5 == 0 and game["boss"] is None:
            spawn_boss()

    if game["hp"] <= 0:
        finish_game()


def menu():
    background()

    draw_text(
        "COIN HUNTER 15",
        W//2, 100, GOLD, BIG, True
    )

    draw_text(
        "Best: " + str(data["best"]),
        W//2, 180, WHITE, FONT, True
    )

    draw_text(
        "Coins: " + str(data["coins"]),
        W//2, 220, GOLD, FONT, True
    )

    button(
        pygame.Rect(W//2-130, 300, 260, 65),
        "PLAY", GREEN
    )

    button(
        pygame.Rect(W//2-130, 385, 260, 65),
        "SHOP"
    )

    button(
        pygame.Rect(W//2-130, 470, 260, 65),
        "MISSIONS", PURPLE
    )

    button(
        pygame.Rect(W//2-130, 555, 260, 65),
        "EXIT", RED
    )


def shop():
    background()

    draw_text("SHOP", W//2, 65, GOLD, BIG, True)

    draw_text(
        "Coins: " + str(data["coins"]),
        W//2, 125, GOLD, FONT, True
    )

    items = [
        "Weapon 2 - 30",
        "Weapon 3 - 60",
        "Green Skin - 25",
        "Pink Skin - 25",
        "Extra Life - 40"
    ]

    for i, item in enumerate(items):
        button(
            pygame.Rect(W//2-180, 185+i*65, 360, 52),
            item
        )

    button(
        pygame.Rect(20, H-80, 150, 55),
        "BACK", RED
    )


def shop_click(pos):
    x, y = pos

    if y > H-90 and x < 180:
        return "menu"

    index = (y-185)//65
    prices = [30, 60, 25, 25, 40]

    if 0 <= index < 5 and 185+index*65 <= y <= 237+index*65:
        if data["coins"] >= prices[index]:
            data["coins"] -= prices[index]

            if index == 0:
                data["weapon"] = 2

            elif index == 1:
                data["weapon"] = 3

            elif index == 2:
                data["skin"] = 1

            elif index == 3:
                data["skin"] = 2

            elif index == 4:
                game["hp"] += 1

            save_data()

    return "shop"


def missions():
    background()

    draw_text(
        "MISSIONS", W//2, 75, GOLD, BIG, True
    )

    labels = [
        "Defeat 10 enemies",
        "Reach 500 score",
        "Reach level 5"
    ]

    for i, label in enumerate(labels):
        draw_text(
            label, W//2, 200+i*75,
            WHITE, FONT, True
        )

        status = (
            "DONE" if data["missions"][i]
            else "NOT DONE"
        )

        color = GREEN if data["missions"][i] else WHITE

        draw_text(
            status, W//2, 235+i*75,
            color, SMALL, True
        )

    button(
        pygame.Rect(20, H-80, 150, 55),
        "BACK", RED
    )


def game_over():
    background()

    draw_text(
        "GAME OVER", W//2, 130,
        RED, BIG, True
    )

    draw_text(
        "Score: " + str(game["score"]),
        W//2, 230, WHITE, FONT, True
    )

    draw_text(
        "Coins earned: " + str(game["coins"]),
        W//2, 270, GOLD, FONT, True
    )

    button(
        pygame.Rect(W//2-130, 360, 260, 65),
        "PLAY AGAIN", GREEN
    )

    button(
        pygame.Rect(W//2-130, 445, 260, 65),
        "MENU"
    )


def menu_click(pos):
    global page, game, running

    if pygame.Rect(
        W//2-130, 300, 260, 65
    ).collidepoint(pos):

        game = new_game()
        active_touches.clear()
        page = "game"

    elif pygame.Rect(
        W//2-130, 385, 260, 65
    ).collidepoint(pos):

        page = "shop"

    elif pygame.Rect(
        W//2-130, 470, 260, 65
    ).collidepoint(pos):

        page = "missions"

    elif pygame.Rect(
        W//2-130, 555, 260, 65
    ).collidepoint(pos):

        running = False


def handle_click(pos):
    global page, game

    if page == "game":
        handle_game_press(pos)

    elif page == "menu":
        menu_click(pos)

    elif page == "shop":
        page = shop_click(pos)

    elif page == "missions":
        if pos[1] > H-100:
            page = "menu"

    elif page == "over":
        if 360 <= pos[1] <= 425:
            game = new_game()
            active_touches.clear()
            page = "game"

        elif 445 <= pos[1] <= 510:
            page = "menu"


running = True

while running:

    # محاسبه زمان واقعی فریم
    dt = clock.tick(60) / 1000.0

    # جلوگیری از جهش بزرگ حرکت بعد از مکث
    dt = min(dt, 0.05)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if page == "game":
                    data["coins"] += game["coins"]
                    game["coins"] = 0
                    save_data()

                    active_touches.clear()
                    mouse_held = False
                    mouse_position = None

                    page = "menu"

                else:
                    running = False

        # شروع لمس
        elif event.type == pygame.FINGERDOWN:

            pos = (
                int(event.x*W),
                int(event.y*H)
            )

            if page == "game":
                active_touches[event.finger_id] = pos
                handle_game_press(pos)

            else:
                handle_click(pos)

        # حرکت انگشت
        elif event.type == pygame.FINGERMOTION:

            if event.finger_id in active_touches:
                active_touches[event.finger_id] = (
                    int(event.x*W),
                    int(event.y*H)
                )

        # پایان لمس
        elif event.type == pygame.FINGERUP:

            active_touches.pop(event.finger_id, None)

        # ماوس یا لمس شبیه‌سازی‌شده
        elif event.type == pygame.MOUSEBUTTONDOWN:

            pos = event.pos

            if page == "game":
                mouse_held = True
                mouse_position = pos
                handle_game_press(pos)

            else:
                handle_click(pos)

        elif event.type == pygame.MOUSEMOTION:

            if mouse_held:
                mouse_position = event.pos

        elif event.type == pygame.MOUSEBUTTONUP:

            mouse_held = False
            mouse_position = None

    # اجرای بازی
    if page == "game":
        update_game(dt)
        draw_game()

    elif page == "menu":
        menu()

    elif page == "shop":
        shop()

    elif page == "missions":
        missions()

    elif page == "over":
        game_over()

    pygame.display.flip()


save_data()
pygame.quit()
