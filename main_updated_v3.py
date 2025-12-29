import pygame
import sys
import random
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")

pygame.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cò Quay Shotgun - Game Việt Hóa")
clock = pygame.time.Clock()

HP_MAX = 4
MAX_ITEMS = 6
GAME_MODE = "pvp" 

nameA = "Người Chơi"
nameB = "Đối Thủ"
genderA = "male"     
genderB = "female"

ITEM_TYPES = ["HEAL", "SAW", "GLASS", "HANDCUFF", "EJECT"]

def get_random_items(n):
    items = []
    heal_count_in_batch = 0
    
    for _ in range(n):
        available_types = list(ITEM_TYPES)
        if heal_count_in_batch >= 1:
            if "HEAL" in available_types:
                available_types.remove("HEAL")
        
        item = random.choice(available_types)
        if item == "HEAL":
            heal_count_in_batch += 1
        items.append(item)
        
    return items

def add_items_limited(inventory, new_items):
    current_heals = inventory.count("HEAL")
    for item in new_items:
        if len(inventory) >= MAX_ITEMS:
            break
        
        if item == "HEAL":
            if current_heals < 2:
                inventory.append(item)
                current_heals += 1
            else:
                pass 
        else:
            inventory.append(item)

def create_icon_surfaces():
    w, h = 60, 60
    icons = {}
    
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (240, 240, 240), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(s, (180, 180, 180), (0, 0, w, h), 2, border_radius=10)
    pygame.draw.rect(s, (220, 40, 40), (w//2 - 6, 12, 12, h-24), border_radius=3)
    pygame.draw.rect(s, (220, 40, 40), (12, h//2 - 6, w-24, 12), border_radius=3)
    icons["HEAL"] = s

    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (60, 50, 50), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(s, (180, 180, 180), (0, 0, w, h), 2, border_radius=10)
    pygame.draw.rect(s, (160, 160, 160), (10, 25, 40, 15)) 
    for i in range(5):
        x = 10 + i * 8
        pygame.draw.polygon(s, (160, 160, 160), [(x, 40), (x+4, 50), (x+8, 40)])
    icons["SAW"] = s

    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (30, 40, 60), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(s, (150, 150, 150), (0, 0, w, h), 2, border_radius=10)
    pygame.draw.line(s, (139, 69, 19), (36, 36), (48, 48), 6)
    pygame.draw.circle(s, (180, 180, 180), (26, 26), 16, 3) 
    pygame.draw.circle(s, (100, 200, 240), (26, 26), 13) 
    icons["GLASS"] = s

    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (20, 20, 20), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(s, (100, 100, 100), (0, 0, w, h), 2, border_radius=10)
    pygame.draw.circle(s, (200, 30, 30), (30, 30), 20, 4)
    pygame.draw.line(s, (200, 30, 30), (18, 18), (42, 42), 4)
    icons["HANDCUFF"] = s

    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (50, 40, 30), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(s, (150, 120, 50), (0, 0, w, h), 2, border_radius=10)
    pygame.draw.rect(s, (218, 165, 32), (20, 20, 20, 25))
    pygame.draw.ellipse(s, (120, 120, 120), (20, 10, 20, 20)) 
    icons["EJECT"] = s

    return icons

ITEM_ICONS = create_icon_surfaces()

def draw_items(surface, items, is_player_A):
    rect_list = []
    start_y = HEIGHT - 80
    w, h = 60, 60
    gap = 15
    
    if is_player_A:
        start_x = 30
        step_x = w + gap
    else:
        start_x = WIDTH - 30 - w
        step_x = -(w + gap)

    for i, item in enumerate(items):
        x = start_x + i * step_x
        r = pygame.Rect(x, start_y, w, h)
        
        if item in ITEM_ICONS:
            surface.blit(ITEM_ICONS[item], r)
        else:
            pygame.draw.rect(surface, (100,100,100), r)

        mx, my = pygame.mouse.get_pos()
        if r.collidepoint(mx, my):
             pygame.draw.rect(surface, (255, 255, 100), r, 3, border_radius=10)

        rect_list.append((r, item, i))
    return rect_list

def load_assets():
    global bg_menu, bg_game
    global male_left_raw, male_right_raw
    global female_left_raw, female_right_raw
    global robot_raw, robot_gun_raw
    global flash_img, gun_img_raw
    global playerA_gun_right_raw, playerB_gun_left_raw
    global shot_sound, click_sound, spin_sound

    def asset(path):
        return os.path.join(ASSET_DIR, path)

    try:
        bg_menu = pygame.image.load(asset("bg.png")).convert()
        bg_menu = pygame.transform.smoothscale(bg_menu, (WIDTH, HEIGHT))
        bg_game = pygame.image.load(asset("bg1.png")).convert()
        bg_game = pygame.transform.smoothscale(bg_game, (WIDTH, HEIGHT))
    except:
        bg_menu = pygame.Surface((WIDTH, HEIGHT)); bg_menu.fill((20,20,20))
        bg_game = pygame.Surface((WIDTH, HEIGHT)); bg_game.fill((50,30,20))

    def safe_load(path):
        try:
            return pygame.image.load(asset(path)).convert_alpha()
        except:
            print(f"CẢNH BÁO: Không tìm thấy file {path}")
            s = pygame.Surface((100, 200)); s.fill((255,0,255))
            return s

    male_right_raw = safe_load("playerAright-removebg-preview.png")
    male_left_raw = safe_load("playerAleft-removebg-preview.png")
    female_right_raw = safe_load("playerBright-removebg-preview.png")
    female_left_raw = safe_load("playerBleft-removebg-preview.png")

    robot_raw = safe_load("robot.png")
    robot_gun_raw = safe_load("robot-gun.png")

    playerA_gun_right_raw = safe_load("playerA-gun-right-removebg-preview.png")
    playerB_gun_left_raw = safe_load("playerB-gun-left-removebg-preview.png")

    gun_img_raw = safe_load("gun.png")
    flash_img = safe_load("flash.png")

    def safe_sound(path):
        try: return pygame.mixer.Sound(asset(path))
        except: 
            class Dummy: 
                def play(self): pass
                def set_volume(self, v): pass
            return Dummy()

    shot_sound = safe_sound("shot.wav")
    click_sound = safe_sound("click.wav")
    spin_sound = safe_sound("spin.wav")

    shot_sound.set_volume(1.0)
    click_sound.set_volume(0.8)
    spin_sound.set_volume(0.8)

load_assets()

BTN_COLOR = (60, 45, 35)
BTN_HOVER = (100, 80, 60)
BTN_TEXT = (255, 235, 220)

def draw_text(text, x, y, size=40, color=(255,255,255), center=False, bold=False):
    try:
        font = pygame.font.SysFont("Segoe UI", size, bold=bold)
    except:
        font = pygame.font.SysFont("Arial", size, bold=bold)
        
    surf = font.render(text, True, color)
    if center:
        rect = surf.get_rect(center=(x, y))
    else:
        rect = surf.get_rect(topleft=(x, y))
    screen.blit(surf, rect)

def draw_button(rect, text, hover, font_size=40):
    pygame.draw.rect(
        screen,
        BTN_HOVER if hover else BTN_COLOR,
        rect,
        border_radius=14
    )
    try:
        font = pygame.font.SysFont("Segoe UI", font_size, bold=True)
    except:
        font = pygame.font.SysFont("Arial", font_size, bold=True)

    surf = font.render(text, True, BTN_TEXT)
    text_rect = surf.get_rect(center=rect.center)
    screen.blit(surf, text_rect)

def fade_in():
    f = pygame.Surface((WIDTH, HEIGHT))
    f.fill((0, 0, 0))
    for i in range(255, -1, -12):
        screen.fill((0,0,0))
        f.set_alpha(i)
        screen.blit(f, (0,0))
        pygame.display.update()
        clock.tick(120)

def fade_out():
    f = pygame.Surface((WIDTH, HEIGHT))
    f.fill((0, 0, 0))
    for i in range(0, 255, 12):
        screen.fill((0,0,0))
        f.set_alpha(i)
        screen.blit(f, (0,0))
        pygame.display.update()
        clock.tick(120)

class Particle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(.1, .4)
        self.size = random.randint(2, 5)
        self.alpha = random.randint(40, 100)
    def update(self):
        self.y -= self.speed
        if self.y < -5:
            self.y = HEIGHT + 5
            self.x = random.randint(0, WIDTH)
    def draw(self, surf):
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((255,255,255,self.alpha))
        surf.blit(s,(self.x,self.y))

particles = [Particle() for _ in range(60)]

def new_bullet_deck(hpA, hpB):
    total = random.choice([4, 5, 6, 7, 8])
    valid = []
    for live in range(1, total):
        blank = total - live
        if live > blank + 2: continue
        if blank > live + 4: continue
        valid.append((live, blank, 1))
    if not valid:
        live = total // 2; blank = total - live
    else:
        choices = [(l, b) for (l, b, w) in valid]
        live, blank = random.choice(choices)
    deck = ["live"] * live + ["blank"] * blank
    random.shuffle(deck)
    return deck

def draw_game_background(table_y):
    screen.blit(bg_game, (0, 0))

def main_menu():
    global GAME_MODE, nameB, genderB
    fade_in()

    btn_pvp = pygame.Rect(WIDTH//2-150, HEIGHT//2-80, 300, 70)
    btn_pve = pygame.Rect(WIDTH//2-150, HEIGHT//2+10, 300, 70)
    btn_quit = pygame.Rect(WIDTH//2-150, HEIGHT//2+100, 300, 70)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()

        mx, my = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]

        screen.blit(bg_menu, (0, 0))
        for p in particles: p.update(); p.draw(screen)

        draw_button(btn_pvp, "PVP (2 NGƯỜI)", btn_pvp.collidepoint(mx, my))
        draw_button(btn_pve, "PVE (VỚI MÁY)", btn_pve.collidepoint(mx, my))
        draw_button(btn_quit, "THOÁT", btn_quit.collidepoint(mx, my))

        if click:
            if btn_pvp.collidepoint(mx, my):
                GAME_MODE = "pvp"
                fade_out()
                return
            if btn_pve.collidepoint(mx, my):
                GAME_MODE = "pve"
                nameB = "ROBOT-X" 
                genderB = "robot"
                fade_out()
                return
            if btn_quit.collidepoint(mx, my):
                pygame.quit(); sys.exit()

        pygame.display.update()
        clock.tick(60)

def character_setup():
    global nameA, nameB, genderA, genderB

    if GAME_MODE == "pve":
        nameB = "ROBOT-X"
    
    fade_in()
    pygame.key.start_text_input() 

    table_y = int(HEIGHT * 0.40)
    
    inputA = pygame.Rect(WIDTH//2 - 160, 130, 320, 50)
    if GAME_MODE == "pvp":
        inputA = pygame.Rect(WIDTH//2 - 420, 130, 320, 50)
        
    inputB = pygame.Rect(WIDTH//2 + 100, 130, 320, 50)

    maleA_btn   = pygame.Rect(inputA.x,       inputA.bottom + 10, 150, 45)
    femaleA_btn = pygame.Rect(inputA.x + 170, inputA.bottom + 10, 150, 45)
    
    maleB_btn   = pygame.Rect(inputB.x,       inputB.bottom + 10, 150, 45)
    femaleB_btn = pygame.Rect(inputB.x + 170, inputB.bottom + 10, 150, 45)

    ok_btn = pygame.Rect(WIDTH//2 - 150, HEIGHT - 120, 300, 70)

    active = None
    nameA_text = ""
    nameB_text = ""

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()

            if e.type == pygame.TEXTINPUT:
                if active == "A":
                    if len(nameA_text) < 14: nameA_text += e.text
                elif active == "B" and GAME_MODE == "pvp":
                    if len(nameB_text) < 14: nameB_text += e.text

            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    nameA = nameA_text.strip() or "Người Chơi 1"
                    if GAME_MODE == "pvp":
                        nameB = nameB_text.strip() or "Người Chơi 2"
                    pygame.key.stop_text_input()
                    fade_out()
                    return
                if e.key == pygame.K_BACKSPACE:
                    if active == "A": nameA_text = nameA_text[:-1]
                    elif active == "B": nameB_text = nameB_text[:-1]

            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos
                if inputA.collidepoint(mx, my): active = "A"
                elif maleA_btn.collidepoint(mx, my): genderA = "male"
                elif femaleA_btn.collidepoint(mx, my): genderA = "female"
                elif ok_btn.collidepoint(mx, my):
                    nameA = nameA_text.strip() or "Người Chơi 1"
                    if GAME_MODE == "pvp":
                        nameB = nameB_text.strip() or "Người Chơi 2"
                    pygame.key.stop_text_input()
                    fade_out()
                    return
                
                if GAME_MODE == "pvp":
                    if inputB.collidepoint(mx, my): active = "B"
                    elif maleB_btn.collidepoint(mx, my): genderB = "male"
                    elif femaleB_btn.collidepoint(mx, my): genderB = "female"

        mx, my = pygame.mouse.get_pos()
        screen.blit(bg_game, (0, 0))
        for p in particles: p.update(); p.draw(screen)

        draw_text("CÀI ĐẶT NHÂN VẬT", WIDTH//2, 60, 52, (255,235,220), center=True, bold=True)

        ph = int(HEIGHT * 0.42)
        rawA = male_right_raw if genderA == "male" else female_right_raw
        fA = ph / rawA.get_height()
        previewA = pygame.transform.smoothscale(rawA, (int(rawA.get_width() * fA), ph))
        screen.blit(previewA, (inputA.centerx - previewA.get_width()//2, table_y))
        
        def draw_input_box(rect, text, active_flag, placeholder):
            bg = (40, 30, 25) if active_flag else (25, 18, 14)
            pygame.draw.rect(screen, bg, rect, border_radius=8)
            pygame.draw.rect(screen, (90,70,55), rect, 2, border_radius=8)
            if text: draw_text(text, rect.x + 10, rect.y + 10, 28, (255,235,220), center=False)
            else: draw_text(placeholder, rect.x + 10, rect.y + 10, 24, (180,155,130), center=False)

        draw_input_box(inputA, nameA_text, active == "A", "Tên bạn")
        
        def draw_gender_btn(rect, label, on):
            color = BTN_HOVER if on else BTN_COLOR
            pygame.draw.rect(screen, color, rect, border_radius=10)
            draw_text(label, rect.centerx, rect.centery, 24, BTN_TEXT, center=True, bold=True)

        draw_gender_btn(maleA_btn, "NAM", genderA == "male")
        draw_gender_btn(femaleA_btn, "NỮ", genderA == "female")

        if GAME_MODE == "pvp":
            rawB = male_left_raw if genderB == "male" else female_left_raw
            fB = ph / rawB.get_height()
            previewB = pygame.transform.smoothscale(rawB, (int(rawB.get_width() * fB), ph))
            screen.blit(previewB, (inputB.centerx - previewB.get_width()//2, table_y))
            draw_input_box(inputB, nameB_text, active == "B", "Tên đối thủ")
            draw_gender_btn(maleB_btn, "NAM", genderB == "male")
            draw_gender_btn(femaleB_btn, "NỮ", genderB == "female")

        draw_button(ok_btn, "BẮT ĐẦU", ok_btn.collidepoint(mx, my))
        pygame.display.update()
        clock.tick(60)

def game_loop():
    fade_in()

    hpA = HP_MAX
    hpB = HP_MAX
    turn = 0 
    
    round_count = 1 
    bullets = new_bullet_deck(hpA, hpB)
    
    itemsA = []
    itemsB = []
    
    add_items_limited(itemsA, get_random_items(2))
    add_items_limited(itemsB, get_random_items(2))
    
    flash_timer = 0
    shoot_sel = False
    show_ui = True

    shot_msg = ""
    shot_msg_timer = 0   
    current_damage = 1
    glass_info = ""
    glass_timer = 0
    
    handcuffed_next_turn = False
    handcuff_used_turn_A = False
    handcuff_used_turn_B = False
    
    shot_delay = 0       
    pending_shot = None  

    table_y = int(HEIGHT * 0.36)
    
    ai_timer = 0         
    ai_known_bullet = None 

    ph = int(HEIGHT * 0.48)
    rawA = male_right_raw if genderA == "male" else female_right_raw
    
    if GAME_MODE == "pve":
        rawB = robot_raw
    else:
        rawB = male_left_raw if genderB == "male" else female_left_raw

    fA = ph / rawA.get_height()
    fB = ph / rawB.get_height()

    playerA = pygame.transform.smoothscale(rawA, (int(rawA.get_width() * fA), ph))
    playerB = pygame.transform.smoothscale(rawB, (int(rawB.get_width() * fB), ph))

    # --- SỬA LỖI HÌNH ẢNH CẦM SÚNG ---
    if genderA == "male":
        raw_gun_A = playerA_gun_right_raw
    else:
        raw_gun_A = pygame.transform.flip(playerB_gun_left_raw, True, False)

    fA_gun = ph / raw_gun_A.get_height()
    playerA_gun = pygame.transform.smoothscale(
        raw_gun_A, (int(raw_gun_A.get_width() * fA_gun), ph)
    )

    if GAME_MODE == "pve":
        raw_gun_B = robot_gun_raw
    else:
        if genderB == "female":
            raw_gun_B = playerB_gun_left_raw
        else:
            raw_gun_B = pygame.transform.flip(playerA_gun_right_raw, True, False)

    fB_gun = ph / raw_gun_B.get_height()
    playerB_gun = pygame.transform.smoothscale(
        raw_gun_B, (int(raw_gun_B.get_width() * fB_gun), ph)
    )

    playerA_x = 100
    playerA_y = table_y + 40
    playerB_x = WIDTH - 100 - playerB.get_width()
    playerB_y = table_y + 40

    gun_width = 260
    gun_height = int(gun_img_raw.get_height() * gun_width / gun_img_raw.get_width())
    gun_img = pygame.transform.smoothscale(gun_img_raw, (gun_width, gun_height))

    gun = gun_img.get_rect()
    gun.centerx = WIDTH // 2
    gun.centery = table_y + 170

    gun_on_table = True          
    gun_holder = None            
    
    # Nút hành động CẦM SÚNG / ĐẶT LẠI (Thay đổi chức năng tùy trạng thái)
    action_btn = pygame.Rect(WIDTH//2 - 130, gun.bottom + 10, 260, 60)
    
    # Nút thoát game dời xuống dưới một chút
    quit_btn = pygame.Rect(WIDTH//2 - 130, HEIGHT - 80, 260, 60)

    shoot_w, shoot_h = 220, 60
    sA = pygame.Rect(0, 0, shoot_w, shoot_h)
    sB = pygame.Rect(0, 0, shoot_w, shoot_h)
    sA.centerx = playerA_x + playerA.get_width() // 2
    sB.centerx = playerB_x + playerB.get_width() // 2
    sA.bottom = table_y - 15
    sB.bottom = table_y - 15

    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()

        mx, my = pygame.mouse.get_pos()
        mouse_clicked_down = False
        
        is_ai_turn = (GAME_MODE == "pve" and turn == 1)
        
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if not is_ai_turn:
                    mouse_clicked_down = True
                elif quit_btn.collidepoint(e.pos):
                    # Cho phép thoát game kể cả khi AI đang chơi
                     mouse_clicked_down = True

        draw_game_background(table_y)
        for p in particles: p.update(); p.draw(screen)

        if gun_holder == "A": screen.blit(playerA_gun, (playerA_x, playerA_y))
        else: screen.blit(playerA, (playerA_x, playerA_y))
        
        if gun_holder == "B": screen.blit(playerB_gun, (playerB_x, playerB_y))
        else: screen.blit(playerB, (playerB_x, playerB_y))

        hud = pygame.Surface((WIDTH, 130), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 170))
        screen.blit(hud, (0, 0))

        draw_text(f"HP: {hpA}", 120, 90, 38, (255,100,100) if hpA < 2 else (255,255,255))
        draw_text(f"HP: {hpB}", WIDTH - 120, 90, 38, (255,100,100) if hpB < 2 else (255,255,255), center=True)

        turn_name = nameA if turn == 0 else nameB
        draw_text(f"Lượt của {turn_name}", WIDTH//2, 48, 48, center=True, bold=True)
        draw_text(f"VÒNG {round_count}", WIDTH//2, 12, 20, (200, 200, 200), center=True)

        if show_ui:
            draw_text(f"Thật: {bullets.count('live')}", WIDTH//2 - 90, 95, 30, (255,120,120), center=True)
            draw_text(f"Rỗng: {bullets.count('blank')}", WIDTH//2 + 90, 95, 30, (200,220,255), center=True)

        if current_damage > 1:
            draw_text(f"SÁT THƯƠNG: {current_damage}x", WIDTH//2, 140, 30, (255, 50, 50), center=True, bold=True)
        
        if handcuffed_next_turn:
            draw_text("ĐỐI THỦ BỊ KHÓA TAY", WIDTH//2, 170, 24, (255, 100, 100), center=True, bold=True)

        if shot_msg_timer > 0:
            shot_msg_timer -= 1
            draw_text(shot_msg, WIDTH//2, table_y - 10, 34, (255,240,200), center=True, bold=True)
        
        if glass_timer > 0:
            glass_timer -= 1
            draw_text(glass_info, WIDTH//2, table_y - 50, 34, (100,255,255), center=True, bold=True)

        if gun_on_table:
            screen.blit(gun_img, gun)

        # Nút THOÁT
        pygame.draw.rect(screen, (110, 80, 50) if quit_btn.collidepoint(mx, my) else (80, 55, 35), quit_btn, border_radius=20)
        draw_text("THOÁT GAME", quit_btn.centerx, quit_btn.centery, 32, BTN_TEXT, center=True, bold=True)

        # NÚT HÀNH ĐỘNG (CẦM SÚNG / ĐẶT LẠI)
        # Chỉ vẽ nút này nếu không phải delay bắn và là lượt người chơi
        if not is_ai_turn and shot_delay == 0:
            if gun_on_table:
                # Nút hiển thị "CẦM SÚNG"
                draw_button(action_btn, "CẦM SÚNG", action_btn.collidepoint(mx, my), font_size=32)
            elif shoot_sel:
                # Nút hiển thị "ĐẶT SÚNG LẠI"
                draw_button(action_btn, "ĐẶT SÚNG LẠI", action_btn.collidepoint(mx, my), font_size=32)

        if flash_timer > 0:
            flash_timer -= 1
            f = pygame.transform.scale(flash_img, (200, 200))
            screen.blit(f, (WIDTH//2 - 100, table_y - 100))

        if shoot_sel:
            if not is_ai_turn:
                pygame.draw.rect(screen, (130, 40, 40), sA, border_radius=12)
                draw_text(f"Bắn {nameA}", sA.centerx, sA.centery, 24, (255,235,235), center=True, bold=True)
                pygame.draw.rect(screen, (40, 50, 120), sB, border_radius=12)
                draw_text(f"Bắn {nameB}", sB.centerx, sB.centery, 24, (235,235,255), center=True, bold=True)
            else:
                draw_text("ROBOT ĐANG TÍNH TOÁN...", WIDTH//2, table_y - 80, 24, (255, 50, 50), center=True)

        interactable_items = []
        if gun_on_table and shot_delay == 0:
            rects_A = draw_items(screen, itemsA, is_player_A=True)
            if turn == 0: interactable_items.extend([(r, item, i, "A") for r, item, i in rects_A])

            rects_B = draw_items(screen, itemsB, is_player_A=False)
            if turn == 1: interactable_items.extend([(r, item, i, "B") for r, item, i in rects_B])
        else:
            draw_items(screen, itemsA, is_player_A=True)
            draw_items(screen, itemsB, is_player_A=False)

        ai_action_done = False

        if is_ai_turn and shot_delay == 0 and not mouse_clicked_down:
            ai_timer += 1
            if ai_timer > 40: 
                ai_timer = 0
                
                has_items = itemsB
                live_count = bullets.count("live")
                blank_count = bullets.count("blank")
                total_bullet = len(bullets)
                
                handcuff_count = has_items.count("HANDCUFF")

                only_live = (blank_count == 0)
                live_dominant = (live_count >= blank_count + 2)
                
                has_saw = "SAW" in has_items
                has_handcuff = "HANDCUFF" in has_items
                has_glass = "GLASS" in has_items
                has_heal = "HEAL" in has_items
                has_eject = "EJECT" in has_items

                can_use_handcuff = (
                    has_handcuff
                    and (not handcuffed_next_turn)
                    and (not handcuff_used_turn_B)
                    and total_bullet > 0
                )

                if gun_on_table:
                    used_item_index = -1

                    if used_item_index == -1 and handcuff_count >= 2 and can_use_handcuff:
                        if ai_known_bullet != "blank":
                            used_item_index = has_items.index("HANDCUFF")

                    if used_item_index == -1 and (only_live or live_dominant) and total_bullet > 0:
                        if has_saw and current_damage == 1:
                            if ai_known_bullet != "blank":
                                used_item_index = has_items.index("SAW")
                        elif has_glass and not only_live and ai_known_bullet is None:
                            used_item_index = has_items.index("GLASS")
                        elif can_use_handcuff:
                             used_item_index = has_items.index("HANDCUFF")
                    
                    if used_item_index == -1 and hpA == 3 and live_count >= 2 and total_bullet > 0:
                        if blank_count <= live_count + 1:
                            if ai_known_bullet is None:
                                if has_glass and has_saw and has_handcuff:
                                    used_item_index = has_items.index("GLASS")
                            elif ai_known_bullet == "live":
                                if can_use_handcuff:
                                    used_item_index = has_items.index("HANDCUFF")
                                elif has_saw and current_damage == 1:
                                    used_item_index = has_items.index("SAW")

                    if used_item_index == -1 and hpA <= 2 and total_bullet > 0:
                        if has_glass and has_saw and (blank_count == live_count + 1) and ai_known_bullet is None:
                            used_item_index = has_items.index("GLASS")
                        elif has_saw and current_damage == 1:
                            is_good_ratio = (live_count >= blank_count)
                            is_known_live = (ai_known_bullet == "live")
                            if (is_good_ratio or is_known_live) and ai_known_bullet != "blank":
                                used_item_index = has_items.index("SAW")

                    if used_item_index == -1:
                        if has_heal and hpB <= 2:
                            used_item_index = has_items.index("HEAL")
                        elif has_eject and (len(has_items) >= MAX_ITEMS or blank_count > live_count + 2):
                             used_item_index = has_items.index("EJECT")

                    if used_item_index != -1:
                        item_type = has_items.pop(used_item_index)

                        if item_type == "HEAL":
                            hpB = min(HP_MAX, hpB + 1)
                            shot_msg = "MÁY HỒI PHỤC +1 MÁU"

                        elif item_type == "GLASS":
                            if bullets:
                                ai_known_bullet = bullets[0]
                                shot_msg = "MÁY ĐÃ SOI ĐẠN..."
                            else:
                                shot_msg = "MÁY SOI NHẦM"

                        elif item_type == "HANDCUFF":
                            handcuffed_next_turn = True
                            handcuff_used_turn_B = True
                            shot_msg = "MÁY DÙNG CẤM LƯỢT!"

                        elif item_type == "SAW":
                            current_damage = 2
                            shot_msg = "MÁY CƯA NÒNG (x2 DMG)"

                        elif item_type == "EJECT":
                            spin_sound.play()
                            if bullets:
                                popped = bullets.pop(0)
                                msg_type = "THẬT" if popped == "live" else "RỖNG"
                                shot_msg = f"MÁY THẢI ĐẠN: {msg_type}"
                                ai_known_bullet = None
                                if not bullets:
                                    glass_info = "HẾT ĐẠN -> NẠP LẠI"
                                    glass_timer = 60
                            else:
                                shot_msg = "KHÔNG CÒN ĐẠN"

                        shot_msg_timer = 90
                        ai_action_done = True
                    else:
                        gun_on_table = False
                        gun_holder = "B"
                        shoot_sel = True
                        ai_action_done = True

                elif shoot_sel:
                    target = "A" 

                    if not bullets:
                        spin_sound.play()
                        round_count += 1
                        turn = 1 - turn
                        if turn == 0: handcuff_used_turn_A = False
                        else: handcuff_used_turn_B = False

                        bullets = new_bullet_deck(hpA, hpB)
                        item_count = 4 if round_count >= 3 else 2
                        add_items_limited(itemsA, get_random_items(item_count))
                        add_items_limited(itemsB, get_random_items(item_count))

                        show_ui = True
                        gun_on_table = True
                        gun_holder = None
                        shoot_sel = False
                        current_damage = 1
                        handcuffed_next_turn = False
                        ai_known_bullet = None
                        ai_action_done = True

                    else:
                        if handcuffed_next_turn:
                            target = "A" 
                        elif ai_known_bullet == "live":
                            target = "A"
                        elif ai_known_bullet == "blank":
                            target = "B" 
                        else:
                            if blank_count > live_count:
                                target = "B" 
                            else:
                                target = "A" 

                        ai_known_bullet = None
                        shoot_sel = False
                        show_ui = False

                        bullet = bullets.pop(0)
                        is_live = (bullet == "live")
                        shooter = "B"
                        pending_shot = (target, shooter, is_live)
                        shot_delay = int(2 * 60) 
                        shot_msg = ""
                        shot_msg_timer = 0
                        ai_action_done = True

        elif mouse_clicked_down:
            if quit_btn.collidepoint(mx, my):
                fade_out(); return
            
            # --- XỬ LÝ NÚT CHUYỂN ĐỔI (CẦM SÚNG / ĐẶT LẠI) ---
            if not is_ai_turn and action_btn.collidepoint(mx, my) and shot_delay == 0:
                if gun_on_table:
                    # Đang trên bàn -> Cầm lên
                    gun_on_table = False
                    gun_holder = "A" if turn == 0 else "B"
                    shoot_sel = True
                elif shoot_sel:
                    # Đang cầm -> Đặt xuống
                    gun_on_table = True
                    gun_holder = None
                    shoot_sel = False
                continue
            # ------------------------------------------------

            if shot_delay == 0:
                item_used = False
                
                if gun_on_table:
                    for r, item_type, idx, owner in interactable_items:
                        if r.collidepoint(mx, my):
                            if owner == "A": itemsA.pop(idx)
                            else: itemsB.pop(idx)

                            if item_type == "HEAL":
                                if owner == "A": hpA = min(hpA + 1, HP_MAX)
                                else: hpB = min(hpB + 1, HP_MAX)
                                shot_msg = "HỒI PHỤC +1 MÁU"

                            elif item_type == "SAW":
                                current_damage = 2
                                shot_msg = "SÁT THƯƠNG x2 (NÒNG CƯA)"

                            elif item_type == "GLASS":
                                if bullets:
                                    next_b = bullets[0]
                                    if next_b == "live": shot_msg = "SOI: ĐẠN THẬT!"
                                    else: shot_msg = "SOI: ĐẠN RỖNG!"
                                else:
                                    shot_msg = "Ổ ĐẠN TRỐNG!"

                            elif item_type == "HANDCUFF":
                                already_used = handcuff_used_turn_A if owner == "A" else handcuff_used_turn_B
                                if already_used:
                                    if owner == "A": itemsA.insert(idx, "HANDCUFF")
                                    else: itemsB.insert(idx, "HANDCUFF")
                                    shot_msg = "MỖI LƯỢT CHỈ DÙNG 1 CẤM!"
                                elif handcuffed_next_turn:
                                    if owner == "A": itemsA.insert(idx, "HANDCUFF")
                                    else: itemsB.insert(idx, "HANDCUFF")
                                    shot_msg = "ĐANG CẤM RỒI!"
                                else:
                                    handcuffed_next_turn = True
                                    if owner == "A": handcuff_used_turn_A = True
                                    else: handcuff_used_turn_B = True
                                    shot_msg = "CẤM LƯỢT: ĐỐI THỦ MẤT LƯỢT"

                            elif item_type == "EJECT":
                                spin_sound.play()
                                if bullets:
                                    popped = bullets.pop(0)
                                    msg_type = "THẬT" if popped == "live" else "RỖNG"
                                    shot_msg = f"THẢI ĐẠN: VIÊN {msg_type}"
                                    if ai_known_bullet: ai_known_bullet = None 
                                    if not bullets:
                                         glass_info = "HẾT ĐẠN -> NẠP LẠI"
                                         glass_timer = 60
                                else:
                                    shot_msg = "KHÔNG CÒN ĐẠN"

                            shot_msg_timer = 90
                            item_used = True
                            break 

                if item_used: continue 

                # LOGIC CŨ KHI CLICK VÀO HÌNH SÚNG ĐÃ BỊ XÓA Ở ĐÂY 
                # (đã chuyển sang xử lý action_btn phía trên)

                if shoot_sel:
                    target = None
                    if sA.collidepoint(mx, my): target = "A"
                    if sB.collidepoint(mx, my): target = "B"

                    if target:
                        shoot_sel = False
                        show_ui = False

                        if not bullets:
                            spin_sound.play()
                            round_count += 1
                            turn = 1 - turn
                            if turn == 0: handcuff_used_turn_A = False
                            else: handcuff_used_turn_B = False

                            bullets = new_bullet_deck(hpA, hpB)
                            item_count = 4 if round_count >= 3 else 2
                            add_items_limited(itemsA, get_random_items(item_count))
                            add_items_limited(itemsB, get_random_items(item_count))
                            show_ui = True
                            gun_on_table = True
                            gun_holder = None
                            current_damage = 1
                            handcuffed_next_turn = False 
                            ai_known_bullet = None 
                            continue

                        bullet = bullets.pop(0)
                        is_live = (bullet == "live")
                        shooter = "A" if turn == 0 else "B"
                        ai_known_bullet = None 

                        pending_shot = (target, shooter, is_live)
                        shot_delay = int(2 * 60)
                        shot_msg = ""
                        shot_msg_timer = 0

        if shot_delay > 0:
            shot_delay -= 1
            if shot_delay == 0 and pending_shot is not None:
                target, shooter, is_live = pending_shot
                pending_shot = None
                change_turn = True

                if is_live:
                    flash_timer = 8
                    shot_sound.play()
                    dmg = current_damage
                    if target == "A": hpA -= dmg
                    else: hpB -= dmg
                    shot_msg = f"ĐẠN THẬT! -{dmg} HP"
                    
                    if handcuffed_next_turn:
                        change_turn = False
                        handcuffed_next_turn = False
                        shot_msg += " (BỊ KHÓA)"
                else:
                    flash_timer = 0
                    click_sound.play()
                    shot_msg = "ĐẠN RỖNG!"
                    
                    if target == shooter:
                        change_turn = False
                    else:
                        if handcuffed_next_turn:
                            change_turn = False
                            handcuffed_next_turn = False
                            shot_msg += " (BỊ KHÓA)"

                current_damage = 1 
                shot_msg_timer = 60

                if hpA <= 0 or hpB <= 0:
                    draw_text("TRÒ CHƠI KẾT THÚC", WIDTH//2, HEIGHT//2, 80, (255,0,0), center=True, bold=True)
                    pygame.display.update()
                    pygame.time.delay(3000)
                    fade_out()
                    return

                if not bullets:
                    spin_sound.play()
                    round_count += 1
                    
                    if change_turn:
                        turn = 1 - turn
                        if turn == 0: handcuff_used_turn_A = False
                        else: handcuff_used_turn_B = False
                    else: shot_msg += " (GIỮ LƯỢT)"

                    bullets = new_bullet_deck(hpA, hpB)
                    item_count = 4 if round_count >= 3 else 2
                    add_items_limited(itemsA, get_random_items(item_count))
                    add_items_limited(itemsB, get_random_items(item_count))
                    handcuffed_next_turn = False
                    ai_known_bullet = None
                    show_ui = True
                else:
                    if change_turn:
                        turn = 1 - turn
                        if turn == 0: handcuff_used_turn_A = False
                        else: handcuff_used_turn_B = False
                
                gun_on_table = True
                gun_holder = None
                show_ui = True

        pygame.display.update()
        clock.tick(60)

while True:
    main_menu()
    character_setup()
    game_loop()