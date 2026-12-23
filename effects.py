# ------------------
"""총알이 닿은 지점의 불꽃과 적이 파괴된 자리의 폭발."""
from functools import cache
from math import hypot

import pygame

from entities import load_frame


HIT_DURATION = 10  # 타격 효과를 표시할 게임 프레임 수
EXPLOSION_DURATION = 24  # 폭발 효과를 표시할 게임 프레임 수
EXPLOSION_DELAY = 4  # 총알 명중 후 폭발까지 기다리는 프레임 수


@cache
def _load_frames(name, size):
    sheet = load_frame(name)
    # 두 시트 모두 정사각형 프레임이 가로 한 줄로 배치되어 있다.
    side = sheet.get_height()
    frame_count = sheet.get_width() // side  # 오른쪽에 남는 불완전한 칸은 제외한다.
    return tuple(
        pygame.transform.scale(sheet.subsurface(i * side, 0, side, side), (size, size))
        for i in range(frame_count)
    )


class Effect(pygame.sprite.Sprite):
    """그림을 한 번 재생하고 그룹에서 제거한다."""

    _blank = pygame.Surface((1, 1), pygame.SRCALPHA)

    def __init__(self, center, frames, duration, delay=0):
        super().__init__()
        frames = frames or (self._blank,)  # 완전한 칸이 하나도 없으면 효과를 표시하지 않는다.
        self.frames = frames
        self.duration = duration
        self.age = -delay
        self.rect = frames[0].get_rect(center=center)
        self.image = self._blank if delay else frames[0]

    def update(self):
        self.age += 1
        if self.age < 0:
            return
        if self.age >= self.duration:
            self.kill()
            return
        # 시트의 그림 수가 달라도 전체 재생 시간은 일정하게 유지한다.
        index = self.age * len(self.frames) // self.duration
        self.image = self.frames[index]


class HitEffect(Effect):
    def __init__(self, center):
        super().__init__(center, _load_frames("hit_effects.png", 50), HIT_DURATION)


class Explosion(Effect):
    def __init__(self, enemy_rect, delay=0):
        size = round(hypot(*enemy_rect.size) * 1.5)
        frames = _load_frames("explosion_effects.png", size)
        super().__init__(enemy_rect.center, frames, EXPLOSION_DURATION, delay)
# ------------------
