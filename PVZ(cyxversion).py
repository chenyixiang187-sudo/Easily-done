import pygame
import sys
import random
import time
import os
import subprocess
import math

# ── 初始化 ──────────────────────────────────────────────────────────────────
pygame.init()

W, H = 1100, 650
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("植物大战僵尸 (陈易象版)")
clock = pygame.time.Clock()


# ── 中文字体搜索（直接找字体文件） ────────────────────────────────────────
def find_cjk_font():
    """返回第一个可用的中文字体文件路径，找不到返回 None"""
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJKsc-Regular.otf",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    try:
        out = subprocess.check_output(
            ["fc-list", ":lang=zh", "--format=%{file}\n"],
            stderr=subprocess.DEVNULL, timeout=3
        ).decode(errors="ignore")
        for line in out.splitlines():
            p = line.strip()
            if p and os.path.exists(p):
                return p
    except Exception:
        pass
    return None


CJK_FONT_PATH = find_cjk_font()


def load_font(size):
    if CJK_FONT_PATH:
        try:
            return pygame.font.Font(CJK_FONT_PATH, size)
        except Exception:
            pass
    return pygame.font.Font(None, size)


font_lg = load_font(26)
font_md = load_font(20)
font_sm = load_font(17)
font_xl = load_font(50)
font_tip = load_font(15)

if CJK_FONT_PATH:
    print(f"[字体] 使用: {CJK_FONT_PATH}")
else:
    print("[字体] 未找到中文字体，将显示英文标签")

# ── 调色板 ─────────────────────────────────────────────────────────────────
C = {
    "bg": (34, 139, 34),
    "grid_a": (45, 155, 45),
    "grid_b": (38, 138, 38),
    "grid_line": (28, 115, 28),
    "ui_bg": (18, 18, 18),
    "sun": (255, 215, 0),
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (220, 50, 50),
    "green": (60, 200, 60),
    "blue": (80, 160, 220),
    "orange": (255, 140, 0),
    "gray": (160, 160, 160),
    "darkgray": (70, 70, 70),
    "yellow": (255, 230, 50),
    "purple": (180, 80, 220),
    "pink": (255, 150, 150),
    "teal": (50, 200, 180),
    "brown": (160, 100, 50),
    "lgreen": (150, 230, 150),
    "darkred": (139, 0, 0),
}

# ── 布局 ──────────────────────────────────────────────────────────────────
UI_H = 90
COLS = 9
ROWS = 5
CELL_W = 100
CELL_H = (H - UI_H) // ROWS
GRID_X = 100
CARD_W = 86
CARD_H = UI_H - 12

# ── 植物定义 ───────────────────────────────────────────────────────────────
PLANT_DEFS = {
    "豌豆射手": dict(cost=100, hp=300, shoot_cd=1.0, color=C["green"], short="豌豆\n射手", bullet_type="豌豆",
                     bullet_count=1),
    "向日葵": dict(cost=50, hp=300, sun_cd=7.0, color=C["yellow"], short="向日\n葵"),
    "坚果墙": dict(cost=50, hp=3000, color=C["brown"], short="坚果\n墙"),
    "寒冰射手": dict(cost=175, hp=300, shoot_cd=1.0, color=C["teal"], short="寒冰\n射手", bullet_type="寒豌豆",
                     bullet_count=1),
    "樱桃炸弹": dict(cost=150, hp=1000, explode=True, color=C["red"], short="樱桃\n炸弹", explode_range=1),
    "双发射手": dict(cost=200, hp=300, shoot_cd=1.0, color=C["blue"], short="双发\n射手", bullet_type="豌豆",
                     bullet_count=2),
    "机枪射手": dict(cost=350, hp=300, shoot_cd=0.75, color=C["purple"], short="机枪\n射手", bullet_type="豌豆",
                     bullet_count=4),
}
PLANT_ORDER = ["豌豆射手", "向日葵", "坚果墙", "寒冰射手", "双发射手", "机枪射手", "樱桃炸弹"]
CARD_CD_MAX = {"豌豆射手": 8, "向日葵": 5, "坚果墙": 10, "寒冰射手": 8, "双发射手": 8, "机枪射手": 8, "樱桃炸弹": 15}

# ── 僵尸定义 ───────────────────────────────────────────────────────────────
ZOMBIE_DEFS = {
    "普通僵尸": dict(hp=200, speed=20, atk=50, armor=0, color=C["gray"], reward=0),
    "路障僵尸": dict(hp=200, speed=20, atk=50, armor=400, color=C["gray"], reward=0),
    "铁桶僵尸": dict(hp=200, speed=20, atk=50, armor=1200, color=C["gray"], reward=25),
    "快速僵尸": dict(hp=400, speed=40, atk=50, armor=0, color=C["pink"], reward=25),
    "巨型僵尸": dict(hp=3000, speed=15, atk=1000, armor=0, color=C["purple"], reward=50),
    "红眼巨人": dict(hp=6000, speed=15, atk=1000, armor=0, color=C["darkred"], reward=100),
}

# ── 子弹定义 ───────────────────────────────────────────────────────────────
BULLET_DEFS = {
    "豌豆": dict(spd=250, dmg=20, color=C["lgreen"], slow=False),
    "寒豌豆": dict(spd=250, dmg=30, color=C["teal"], slow=True),
}

# ── 新增配置：阳光自动拾取阈值（秒） ────────────────────────────────────────
AUTO_COLLECT_THRESHOLD = 1.5

# ── 铲子功能 ──────────────────────────────────────────────────────────────
SHOVEL_MODE = False


# ──────────────────────────────────────────────────────────────────────────
# 多行文字居中绘制
# ──────────────────────────────────────────────────────────────────────────
def draw_text_center(surf, text, font, color, cx, cy, line_h=19):
    lines = text.split("\n")
    total_h = len(lines) * line_h
    y0 = cy - total_h // 2 + line_h // 2
    for i, line in enumerate(lines):
        t = font.render(line, True, color)
        surf.blit(t, t.get_rect(centerx=cx, centery=y0 + i * line_h))


# ── 血条工具 ──────────────────────────────────────────────────────────────
def draw_bar(surf, x, y, w, h, cur, mx, fg, bg):
    pygame.draw.rect(surf, bg, (x, y, w, h))
    fill = int(w * max(0.0, cur / mx)) if mx > 0 else 0
    if fill > 0:
        pygame.draw.rect(surf, fg, (x, y, fill, h))


# ──────────────────────────────────────────────────────────────────────────
# 游戏对象
# ──────────────────────────────────────────────────────────────────────────

class Plant:
    def __init__(self, kind, row, col):
        self.kind = kind
        self.row = row
        self.col = col
        d = PLANT_DEFS[kind]
        self.hp = d["hp"]
        self.max_hp = d["hp"]
        self.color = d["color"]
        self.alive = True
        self.timer = random.uniform(0, d.get("shoot_cd", d.get("sun_cd", 1.0)))
        self.explode_timer = 1.5 if d.get("explode") else None
        self.invincible = True if d.get("explode") else False  # 樱桃炸弹种下后无敌
        self.invincible_timer = 1.5 if d.get("explode") else 0  # 无敌持续时间

    @property
    def cx(self): return GRID_X + self.col * CELL_W + CELL_W // 2

    @property
    def cy(self): return UI_H + self.row * CELL_H + CELL_H // 2

    def rect(self):
        s = min(CELL_W, CELL_H) - 14
        return pygame.Rect(self.cx - s // 2, self.cy - s // 2, s, s)


class Zombie:
    def __init__(self, kind, row):
        d = ZOMBIE_DEFS[kind]
        self.kind = kind
        self.row = row
        self.hp = d["hp"]
        self.max_hp = d["hp"]
        self.armor = d["armor"]
        self.max_armor = d["armor"]
        self.speed = d["speed"]
        self.atk = d["atk"]
        self.color = d["color"]
        self.reward = d["reward"]
        self.x = float(W + 20)
        self.alive = True
        self.slow_t = 0.0
        self.atk_t = 0.0

    @property
    def cx(self): return int(self.x)

    @property
    def cy(self): return UI_H + self.row * CELL_H + CELL_H // 2

    def rect(self):
        return pygame.Rect(self.cx - 26, self.cy - 32, 52, 64)

    def eff_speed(self):
        return self.speed * (0.5 if self.slow_t > 0 else 1.0)


class Bullet:
    def __init__(self, kind, x, y, row):
        d = BULLET_DEFS[kind]
        self.kind = kind
        self.x = float(x)
        self.y = float(y)
        self.row = row
        self.spd = d["spd"]
        self.dmg = d["dmg"]
        self.color = d["color"]
        self.slow = d["slow"]
        self.alive = True

    def rect(self):
        return pygame.Rect(int(self.x) - 7, int(self.y) - 7, 14, 14)


class SunDrop:
    def __init__(self, x, y, dest_y=None):
        self.x = float(x)
        self.y = float(y)
        self.dest = float(dest_y) if dest_y else float(random.randint(UI_H + 20, H - 40))
        self.vy = 45.0
        self.alive = True
        self.life = 7.0

    def rect(self):
        return pygame.Rect(int(self.x) - 22, int(self.y) - 22, 44, 44)


class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.r = 5.0
        self.max_r = 150.0
        self.alpha = 255.0
        self.alive = True


# ──────────────────────────────────────────────────────────────────────────
# 主游戏
# ──────────────────────────────────────────────────────────────────────────

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.plants: list[Plant] = []
        self.zombies: list[Zombie] = []
        self.bullets: list[Bullet] = []
        self.sun_drops: list[SunDrop] = []
        self.explosions: list[Explosion] = []
        self.sun = 250
        self.score = 0
        self.wave = 0
        self.max_waves = 12
        self.wave_t = 15.0
        self.sky_sun_t = 5.0
        self.selected = None
        self.hover_cell = None
        self.state = "playing"
        self.card_cd = {k: 0.0 for k in PLANT_ORDER}
        self.shovel_mode = False

    # ── 更新 ───────────────────────────────────────────────────────────────
    def update(self, dt):
        if self.state != "playing": return
        self._wave_tick(dt)
        self._sky_sun_tick(dt)
        self._plants_tick(dt)
        self._zombies_tick(dt)
        self._bullets_tick(dt)
        self._sun_drops_tick(dt)
        self._explosions_tick(dt)
        for k in self.card_cd:
            self.card_cd[k] = max(0.0, self.card_cd[k] - dt)
        self._check_end()

    def _wave_tick(self, dt):
        # 如果已经超过最大波，且场上僵尸死光了，直接判定胜利（双重保障）
        if self.wave >= self.max_waves:
            if not self.zombies:
                self.state = "win"
            return  # 只要到了 max_waves，后面所有代码（包括倒计时减法）都不执行

        self.wave_t -= dt
        if self.wave_t <= 0:
            self.wave += 1
            self._spawn_wave()
            # 即使是最后一波，也给一个正常的冷却，但不影响上面的 return
            self.wave_t = max(15.0, 25.0 - self.wave * 1.5)

    def _spawn_wave(self):
        n = 3 + self.wave * 2 + (self.wave // 3)
        if self.wave < 3: pool = ["普通僵尸"]
        elif self.wave < 5: pool = ["普通僵尸", "路障僵尸"]
        elif self.wave < 7: pool = ["普通僵尸", "路障僵尸", "快速僵尸", "铁桶僵尸"]
        elif self.wave < 10: pool = ["普通僵尸", "路障僵尸", "快速僵尸", "铁桶僵尸", "巨型僵尸"]
        else: pool = list(ZOMBIE_DEFS.keys())

        red_eye_chance = min(0.1, self.wave * 0.03)
        for i in range(n):
            kind = random.choice(pool)
            if self.wave >= 8 and random.random() < red_eye_chance: kind = "红眼巨人"
            elif self.wave >= 6 and random.random() < 0.15: kind = "巨型僵尸"
            z = Zombie(kind, random.randint(0, ROWS - 1))
            z.x = W + 50 + random.randint(0, 150) + i * 60
            self.zombies.append(z)

    def _sky_sun_tick(self, dt):
        self.sky_sun_t -= dt
        if self.sky_sun_t <= 0:
            x = random.randint(GRID_X + 20, W - 50)
            self.sun_drops.append(SunDrop(x, UI_H))
            self.sky_sun_t = random.uniform(5.0, 9.0)

    def _plants_tick(self, dt):
        for p in self.plants:
            if not p.alive: continue

            # 无敌状态更新
            if p.invincible:
                p.invincible_timer -= dt
                if p.invincible_timer <= 0:
                    p.invincible = False

            d = PLANT_DEFS[p.kind]

            # 樱桃炸弹爆炸逻辑
            if p.explode_timer is not None:
                p.explode_timer -= dt
                if p.explode_timer <= 0:
                    self._cherry_explode(p)
                    p.alive = False
                continue

            # 修改点：更严谨的射击逻辑判断
            if p.timer > 0:
                p.timer -= dt

            if p.timer <= 0:
                if "shoot_cd" in d:
                    zombies_in_row = [z for z in self.zombies if z.alive and z.row == p.row and p.cx < z.x < W]
                    if zombies_in_row:
                        bullet_type = d.get("bullet_type", "豌豆")
                        bullet_count = d.get("bullet_count", 1)
                        for i in range(bullet_count):
                            offset = (i - (bullet_count - 1) / 2) * 10
                            self.bullets.append(Bullet(bullet_type, p.cx + CELL_W // 2 - 10 + offset, p.cy + offset * 0.5, p.row))
                        p.timer = d["shoot_cd"]
                    else:
                        p.timer = 0.25
                elif "sun_cd" in d:
                    self.sun_drops.append(SunDrop(p.cx, p.cy, p.cy + 45))
                    p.timer = d["sun_cd"]

        self.plants = [p for p in self.plants if p.alive]

    def _zombies_tick(self, dt):
        for z in self.zombies:
            if not z.alive: continue
            if z.slow_t > 0: z.slow_t -= dt
            blocker = None
            for p in self.plants:
                if p.alive and p.row == z.row:
                    gap = z.x - p.cx
                    if 0 < gap < CELL_W * 0.85:
                        if blocker is None or p.cx > blocker.cx:
                            blocker = p
            if blocker:
                z.atk_t -= dt
                if z.atk_t <= 0:
                    z.atk_t = 1.0
                    if not blocker.invincible:
                        blocker.hp -= z.atk
                        if blocker.hp <= 0: blocker.alive = False
            else:
                z.x -= z.eff_speed() * dt
        self.zombies = [z for z in self.zombies if z.alive]

    def _bullets_tick(self, dt):
        for b in self.bullets:
            if not b.alive: continue
            b.x += b.spd * dt
            if b.x > W: b.alive = False; continue
            for z in self.zombies:
                if not z.alive or z.row != b.row: continue
                if b.rect().colliderect(z.rect()):
                    if z.armor > 0: z.armor = max(0, z.armor - b.dmg)
                    else: z.hp -= b.dmg
                    if b.slow: z.slow_t = 3.0
                    if z.hp <= 0:
                        z.alive = False
                        self.sun += z.reward
                        self.score += z.reward
                    b.alive = False
                    break
        self.bullets = [b for b in self.bullets if b.alive]

    def _sun_drops_tick(self, dt):
        for s in self.sun_drops:
            if not s.alive: continue
            s.life -= dt
            if s.life <= 0: s.alive = False; continue
            if s.life <= AUTO_COLLECT_THRESHOLD:
                self.sun += 25
                s.alive = False; continue
            if s.y < s.dest: s.y = min(s.y + s.vy * dt, s.dest)
        self.sun_drops = [s for s in self.sun_drops if s.alive]

    def _explosions_tick(self, dt):
        for e in self.explosions:
            e.r += 300 * dt
            e.alpha -= 600 * dt
            if e.alpha <= 0: e.alive = False
        self.explosions = [e for e in self.explosions if e.alive]

    def _cherry_explode(self, p):
        self.explosions.append(Explosion(p.cx, p.cy))
        min_row, max_row = max(0, p.row - 1), min(ROWS - 1, p.row + 1)
        min_col, max_col = max(0, p.col - 1), min(COLS - 1, p.col + 1)
        for z in self.zombies[:]:
            if not z.alive: continue
            zombie_col = int((z.cx - GRID_X) // CELL_W)
            if (0 <= zombie_col < COLS and min_row <= z.row <= max_row and min_col <= zombie_col <= max_col):
                if z.kind == "巨型僵尸": z.hp -= z.max_hp // 2
                elif z.kind == "红眼巨人": z.hp -= z.max_hp // 4
                else: z.hp = 0
                if z.hp <= 0:
                    self.sun += z.reward
                    self.score += z.reward
                    z.alive = False

    def _check_end(self):
        for z in self.zombies:
            if z.alive and z.x < GRID_X + 10:
                self.state = "gameover"
                return

        # 核心修改：如果当前是最后一波（或之后），且场上没有活僵尸了
        if self.wave >= self.max_waves and not self.zombies:
            # 这里多加一个逻辑：确保最后一波的计时器已经触发过生成动作
            if self.wave_t < 10:  # 只要不是刚开始刷怪的一瞬间
                self.state = "win"

    def click(self, mx, my, right_click=False):
        if right_click:
            self.shovel_mode = not self.shovel_mode
            self.selected = None
            return
        if self.shovel_mode:
            if my > UI_H:
                col, row = (mx - GRID_X) // CELL_W, (my - UI_H) // CELL_H
                if 0 <= col < COLS and 0 <= row < ROWS:
                    for p in self.plants:
                        if p.row == row and p.col == col and p.alive:
                            self.sun += PLANT_DEFS[p.kind]["cost"] // 2
                            p.alive = False
                            self.shovel_mode = False
                            return
            return
        if my < UI_H:
            for i, name in enumerate(PLANT_ORDER):
                r = pygame.Rect(5 + i * (CARD_W + 5), 6, CARD_W, CARD_H)
                if r.collidepoint(mx, my):
                    self.selected = name if self.selected != name else None
                    return
        elif self.selected:
            col, row = (mx - GRID_X) // CELL_W, (my - UI_H) // CELL_H
            if not (0 <= col < COLS and 0 <= row < ROWS): return
            if any(p.row == row and p.col == col for p in self.plants): return
            d = PLANT_DEFS[self.selected]
            if self.sun < d["cost"] or self.card_cd[self.selected] > 0: return
            self.sun -= d["cost"]
            self.card_cd[self.selected] = CARD_CD_MAX.get(self.selected, 7)
            self.plants.append(Plant(self.selected, row, col))
            self.selected = None
        else:
            for s in self.sun_drops:
                if s.alive and s.rect().collidepoint(mx, my):
                    s.alive = False
                    self.sun += 25

    def draw(self):
        screen.fill(C["bg"])
        self._draw_grid()
        self._draw_plants()
        self._draw_zombies()
        self._draw_bullets()
        self._draw_sun_drops()
        self._draw_explosions()
        self._draw_ui()
        tip_text = "左键选卡牌→点草地放置  |  左键收集阳光  |  右键切换铲子模式  |  R 重开"
        if self.shovel_mode:
            tip_text = "【铲子模式激活】点击植物铲除（返还50%阳光）  |  右键取消铲子模式"
            tip_color = C["orange"]
        else: tip_color = (160, 210, 160)
        h = font_tip.render(tip_text, True, tip_color)
        screen.blit(h, (5, H - 18))
        if self.state != "playing": self._draw_overlay()
        pygame.display.flip()

    def _draw_grid(self):
        for row in range(ROWS):
            for col in range(COLS):
                x, y = GRID_X + col * CELL_W, UI_H + row * CELL_H
                col_c = C["grid_a"] if (row + col) % 2 == 0 else C["grid_b"]
                pygame.draw.rect(screen, col_c, (x, y, CELL_W, CELL_H))
                pygame.draw.rect(screen, C["grid_line"], (x, y, CELL_W, CELL_H), 1)
                if self.shovel_mode and self.hover_cell == (row, col):
                    hl = pygame.Surface((CELL_W, CELL_H), pygame.SRCALPHA)
                    hl.fill((255, 100, 100, 100)); screen.blit(hl, (x, y))
                elif self.hover_cell == (row, col) and self.selected:
                    hl = pygame.Surface((CELL_W, CELL_H), pygame.SRCALPHA)
                    hl.fill((255, 255, 160, 90)); screen.blit(hl, (x, y))

    def _draw_plants(self):
        for p in self.plants:
            r = p.rect()
            t = pygame.time.get_ticks() // 200
            if p.invincible and (pygame.time.get_ticks() // 100) % 2 == 0: col = C["white"]
            else: col = (C["red"] if t % 2 == 0 else p.color) if p.hp < p.max_hp * 0.3 else p.color
            pygame.draw.rect(screen, col, r, border_radius=8)
            pygame.draw.rect(screen, C["white"], r, 2, border_radius=8)
            draw_text_center(screen, PLANT_DEFS[p.kind]["short"], font_sm, C["white"], p.cx, p.cy - 2, 19)
            draw_bar(screen, r.left, r.bottom + 3, r.width, 5, p.hp, p.max_hp, C["green"], C["red"])
            if p.explode_timer is not None:
                ct = font_sm.render(f"{p.explode_timer:.1f}s", True, C["red"])
                screen.blit(ct, ct.get_rect(centerx=p.cx, centery=r.top - 11))
            bullet_count = PLANT_DEFS[p.kind].get("bullet_count", 1)
            if bullet_count > 1:
                for i in range(bullet_count):
                    pygame.draw.circle(screen, C["yellow"], (r.right - 8 - i * 6, r.centery - 5), 3)

    def _draw_zombies(self):
        for z in self.zombies:
            r = z.rect()
            zc = C["teal"] if z.slow_t > 0 else z.color
            pygame.draw.rect(screen, zc, r, border_radius=6)
            pygame.draw.rect(screen, C["black"], r, 2, border_radius=6)
            n = z.kind
            draw_text_center(screen, n[:2] + "\n" + n[2:] if len(n) > 4 else n, font_sm, C["white"], z.cx, z.cy, 19)
            bar_y = r.top - 13
            if z.max_armor > 0:
                draw_bar(screen, r.left, bar_y, r.width, 5, z.armor, z.max_armor, C["brown"], C["darkgray"])
                bar_y -= 8
            draw_bar(screen, r.left, bar_y, r.width, 5, z.hp, z.max_hp, C["green"], C["red"])

    def _draw_bullets(self):
        for b in self.bullets:
            pygame.draw.circle(screen, b.color, (int(b.x), int(b.y)), 7)
            pygame.draw.circle(screen, C["white"], (int(b.x), int(b.y)), 7, 2)

    def _draw_sun_drops(self):
        tick = int(pygame.time.get_ticks() / 200) % 2
        for s in self.sun_drops:
            is_about_to_expire = s.life <= AUTO_COLLECT_THRESHOLD
            if is_about_to_expire and tick == 0: continue
            cx, cy = int(s.x), int(s.y)
            pygame.draw.circle(screen, C["sun"], (cx, cy), 22)
            pygame.draw.circle(screen, C["orange"], (cx, cy), 22, 3)
            pygame.draw.circle(screen, (255, 240, 100), (cx - 3, cy - 3), 6)
            t = font_md.render("阳", True, C["orange"])
            screen.blit(t, t.get_rect(center=(cx, cy)))
            if is_about_to_expire:
                pulse = (pygame.time.get_ticks() / 100) % 4
                circle_surf = pygame.Surface((44, 44), pygame.SRCALPHA)
                pygame.draw.circle(circle_surf, (255, 255, 100, 100 + int(155 * (pulse / 4))), (22, 22), 26, 3)
                screen.blit(circle_surf, (cx - 22, cy - 22))

    def _draw_explosions(self):
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        for e in self.explosions:
            a = max(0, min(255, int(e.alpha)))
            pygame.draw.circle(surf, (255, 80, 0, a), (int(e.x), int(e.y)), int(e.r))
            pygame.draw.circle(surf, (255, 200, 30, a), (int(e.x), int(e.y)), int(e.r * 0.6))
        screen.blit(surf, (0, 0))

    def _draw_ui(self):
        pygame.draw.rect(screen, C["ui_bg"], (0, 0, W, UI_H))
        pygame.draw.line(screen, C["gray"], (0, UI_H), (W, UI_H), 2)
        for i, name in enumerate(PLANT_ORDER):
            d = PLANT_DEFS[name]
            rx, ry = 5 + i * (CARD_W + 5), 6
            r = pygame.Rect(rx, ry, CARD_W, CARD_H)
            ok = self.sun >= d["cost"] and self.card_cd[name] <= 0
            bg = C["orange"] if self.selected == name else (d["color"] if ok else C["darkgray"])
            pygame.draw.rect(screen, bg, r, border_radius=6)
            pygame.draw.rect(screen, C["white"] if self.selected == name else C["gray"], r, 2, border_radius=6)
            draw_text_center(screen, d["short"], font_sm, C["white"], r.centerx, r.centery - 10, 19)
            if d.get("bullet_count", 1) > 1:
                bullet_text = font_tip.render(f"x{d['bullet_count']}", True, C["yellow"])
                screen.blit(bullet_text, (rx + 5, r.bottom - 18))
            sun_col = C["sun"] if ok else C["gray"]
            pygame.draw.circle(screen, sun_col, (rx + 14, r.bottom - 13), 8)
            tc = font_sm.render(str(d["cost"]), True, sun_col)
            screen.blit(tc, tc.get_rect(left=rx + 25, centery=r.bottom - 13))
            if self.card_cd[name] > 0:
                frac = self.card_cd[name] / CARD_CD_MAX.get(name, 7)
                mask = pygame.Surface((CARD_W, int(CARD_H * frac)), pygame.SRCALPHA)
                mask.fill((0, 0, 0, 170)); screen.blit(mask, (rx, ry))
                ct = font_sm.render(f"{self.card_cd[name]:.0f}s", True, C["white"])
                screen.blit(ct, ct.get_rect(center=r.center))

        shovel_rect = pygame.Rect(W - 90, 5, 85, 80)
        pygame.draw.rect(screen, C["orange"] if self.shovel_mode else C["darkgray"], shovel_rect, border_radius=6)
        pygame.draw.rect(screen, C["white"], shovel_rect, 2, border_radius=6)
        draw_text_center(screen, "铲子\n模式", font_md, C["white"], shovel_rect.centerx, shovel_rect.centery, 22)
        info_x = W - 290
        pygame.draw.circle(screen, C["sun"], (info_x, 19), 13)
        screen.blit(font_lg.render(f"阳光：{self.sun}", True, C["sun"]), (info_x + 18, 8))
        screen.blit(font_lg.render(f"分数：{self.score}", True, C["white"]), (info_x, 36))
        screen.blit(font_lg.render(f"第 {self.wave}/{self.max_waves} 波", True, C["pink"]), (info_x, 62))
        if self.selected:
            tip = font_tip.render(f"已选：{self.selected}    点击草地放置  |  右键取消", True, C["yellow"])
            screen.blit(tip, tip.get_rect(left=5, top=UI_H + 4))

    def _draw_overlay(self):
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 170)); screen.blit(ov, (0, 0))
        msg = "游戏失败！" if self.state == "gameover" else "你赢了！"
        t1 = font_xl.render(msg, True, C["red"] if self.state == "gameover" else C["yellow"])
        t2 = font_md.render(f"最终得分：{self.score}        按 R 重新开始", True, C["white"])
        screen.blit(t1, t1.get_rect(center=(W // 2, H // 2 - 35)))
        screen.blit(t2, t2.get_rect(center=(W // 2, H // 2 + 20)))


def main():
    game = Game()
    prev = time.time()
    while True:
        now = time.time()
        dt = min(now - prev, 0.05)
        prev = now
        mx, my = pygame.mouse.get_pos()
        if my > UI_H:
            col, row = (mx - GRID_X) // CELL_W, (my - UI_H) // CELL_H
            game.hover_cell = (row, col) if (0 <= col < COLS and 0 <= row < ROWS) else None
        else: game.hover_cell = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r: game.reset()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game.state == "playing":
                    if event.button == 1: game.click(mx, my, right_click=False)
                    elif event.button == 3: game.click(mx, my, right_click=True)
        game.update(dt)
        game.draw()
        clock.tick(60)

if __name__ == "__main__":
    main()