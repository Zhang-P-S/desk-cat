from __future__ import annotations

import json
import math
import base64
import io
import mimetypes
import os
import random
import shutil
import struct
import sys
import ctypes
import ctypes.wintypes
import urllib.error
import urllib.request
import wave
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import winsound

import tkinter as tk
from tkinter import font as tkfont
from tkinter import filedialog, messagebox, simpledialog

from PIL import Image, ImageDraw, ImageStat, ImageTk


APP_NAME = "DeskCat"
SPRITE_SIZE = 128
DISPLAY_BASE_SIZE = 96
DISPLAY_SIZES = (80, 96, 112, 128)
PACK_VERSION = 5
AI_REPAIR_VERSION = 3
CANDIDATE_VERSION = 1
SCALE_VERSION = 3
TRANSPARENT = "#ff00ff"
ACTION_ORDER = ("idle", "sleep", "eat", "drink", "groom", "stretch", "run", "chase", "hide", "look", "meow")
GIFT_TYPES = ("feather", "fish", "twig", "leaf", "bell", "shell")
POMODORO_DEFAULT_MINUTES = 25
MAVIS_MEOW_URL = "https://cdn.freesound.org/previews/825/825630_478491-lq.mp3"
AI_BASE_URL = "https://api.ofox.ai/v1"
AI_IMAGE_MODEL = "volcengine/doubao-seedream-5.0-lite"
LANGUAGES = ("zh", "en", "ja")

I18N = {
    "zh": {
        "subtitle": "小猫控制台",
        "current_action": "当前动作",
        "active": "正在活动",
        "paused": "已暂停",
        "close_app": "关闭 DeskCat",
        "close_panel": "关闭面板",
        "language": "语言",
        "actions": "动作",
        "interaction": "互动",
        "focus": "番茄钟",
        "settings": "设置",
        "idle": "待机",
        "sleep": "睡觉",
        "eat": "吃猫粮",
        "drink": "喝水",
        "groom": "舔毛",
        "stretch": "伸懒腰",
        "run": "跑动",
        "chase": "追鼠标",
        "hide": "躲猫猫",
        "meow": "喵一下",
        "ai_refine": "AI 精修",
        "change_cat": "更换猫咪",
        "candidate_cats": "候选猫",
        "candidate_title": "选择候选猫",
        "select": "选择",
        "rename": "改名",
        "photo_cat": "照片猫咪",
        "start_focus": "开始专注",
        "stop_focus": "停止提醒",
        "gift": "送个礼物",
        "smaller": "小一点",
        "bigger": "大一点",
        "pause_resume": "暂停 / 恢复",
        "exit": "退出程序",
        "look": "看主人",
        "walkaway": "走开",
    },
    "en": {
        "subtitle": "Cat Control",
        "current_action": "Current",
        "active": "Active",
        "paused": "Paused",
        "close_app": "Close DeskCat",
        "close_panel": "Close Panel",
        "language": "Language",
        "actions": "Actions",
        "interaction": "Play",
        "focus": "Focus",
        "settings": "Settings",
        "idle": "Idle",
        "sleep": "Sleep",
        "eat": "Eat",
        "drink": "Drink",
        "groom": "Groom",
        "stretch": "Stretch",
        "run": "Run",
        "chase": "Chase",
        "hide": "Hide",
        "meow": "Meow",
        "ai_refine": "AI Refine",
        "change_cat": "Change Cat",
        "candidate_cats": "Cat Picks",
        "candidate_title": "Choose a Cat",
        "select": "Select",
        "rename": "Rename",
        "photo_cat": "Photo Cat",
        "start_focus": "Start Focus",
        "stop_focus": "Stop Alert",
        "gift": "Gift",
        "smaller": "Smaller",
        "bigger": "Bigger",
        "pause_resume": "Pause / Resume",
        "exit": "Exit",
        "look": "Look",
        "walkaway": "Walk Away",
    },
    "ja": {
        "subtitle": "ねこコントロール",
        "current_action": "現在",
        "active": "動作中",
        "paused": "一時停止",
        "close_app": "DeskCat を終了",
        "close_panel": "閉じる",
        "language": "言語",
        "actions": "アクション",
        "interaction": "ふれあい",
        "focus": "ポモドーロ",
        "settings": "設定",
        "idle": "待機",
        "sleep": "寝る",
        "eat": "食べる",
        "drink": "水を飲む",
        "groom": "毛づくろい",
        "stretch": "伸びる",
        "run": "走る",
        "chase": "追いかける",
        "hide": "かくれんぼ",
        "meow": "鳴く",
        "ai_refine": "AI 仕上げ",
        "change_cat": "猫を変更",
        "candidate_cats": "候補猫",
        "candidate_title": "猫を選択",
        "select": "選択",
        "rename": "名前変更",
        "photo_cat": "写真の猫",
        "start_focus": "開始",
        "stop_focus": "停止",
        "gift": "プレゼント",
        "smaller": "小さく",
        "bigger": "大きく",
        "pause_resume": "停止 / 再開",
        "exit": "終了",
        "look": "見る",
        "walkaway": "歩く",
    },
}

CANDIDATE_CATS = (
    {
        "id": "black",
        "names": {"zh": "小黑", "en": "Noir", "ja": "クロ"},
        "palette": {
            "fur": (25, 29, 28),
            "shadow": (4, 6, 6),
            "highlight": (72, 83, 78),
            "pattern": (47, 54, 51),
            "cream": (38, 42, 40),
            "nose": (66, 49, 58),
            "inner_ear": (84, 62, 70),
            "eye": (226, 183, 66),
            "eye_light": (255, 243, 198),
            "collar": None,
            "patches": (),
            "white_ratio": 0.0,
            "tabby_strength": 0.15,
        },
    },
    {
        "id": "orange",
        "names": {"zh": "橘子", "en": "Marmalade", "ja": "ミカン"},
        "palette": {
            "fur": (221, 143, 48),
            "shadow": (126, 73, 34),
            "highlight": (255, 187, 76),
            "pattern": (175, 95, 21),
            "cream": (248, 239, 214),
            "nose": (220, 116, 110),
            "inner_ear": (237, 132, 104),
            "eye": (80, 54, 20),
            "eye_light": (255, 243, 210),
            "collar": (192, 28, 35),
            "patches": ((255, 243, 218),),
            "white_ratio": 0.28,
            "tabby_strength": 0.78,
        },
    },
    {
        "id": "tabby",
        "names": {"zh": "狸花", "en": "Tabby", "ja": "キジ"},
        "palette": {
            "fur": (125, 114, 88),
            "shadow": (53, 48, 39),
            "highlight": (178, 166, 127),
            "pattern": (50, 48, 38),
            "cream": (219, 207, 174),
            "nose": (158, 94, 83),
            "inner_ear": (205, 138, 126),
            "eye": (128, 145, 72),
            "eye_light": (235, 244, 201),
            "collar": None,
            "patches": (),
            "white_ratio": 0.08,
            "tabby_strength": 0.92,
        },
    },
    {
        "id": "ragdoll",
        "names": {"zh": "布偶", "en": "Ragdoll", "ja": "ラグ"},
        "palette": {
            "fur": (235, 229, 216),
            "shadow": (139, 139, 137),
            "highlight": (255, 251, 238),
            "pattern": (151, 151, 152),
            "cream": (255, 252, 240),
            "nose": (225, 143, 150),
            "inner_ear": (235, 169, 174),
            "eye": (82, 143, 205),
            "eye_light": (232, 248, 255),
            "collar": None,
            "patches": ((156, 158, 160),),
            "white_ratio": 0.62,
            "tabby_strength": 0.18,
        },
    },
    {
        "id": "british_gray",
        "names": {"zh": "银灰", "en": "Ash", "ja": "アッシュ"},
        "palette": {
            "fur": (128, 139, 141),
            "shadow": (55, 66, 69),
            "highlight": (183, 194, 195),
            "pattern": (89, 101, 103),
            "cream": (152, 164, 166),
            "nose": (80, 88, 94),
            "inner_ear": (178, 132, 134),
            "eye": (214, 169, 53),
            "eye_light": (255, 239, 185),
            "collar": None,
            "patches": (),
            "white_ratio": 0.0,
            "tabby_strength": 0.25,
        },
    },
    {
        "id": "abyssinian",
        "names": {"zh": "阿比", "en": "Cinnamon", "ja": "シナモン"},
        "palette": {
            "fur": (173, 96, 40),
            "shadow": (86, 49, 28),
            "highlight": (226, 151, 76),
            "pattern": (103, 54, 23),
            "cream": (210, 143, 78),
            "nose": (102, 55, 42),
            "inner_ear": (219, 143, 108),
            "eye": (202, 149, 39),
            "eye_light": (255, 236, 177),
            "collar": None,
            "patches": (),
            "white_ratio": 0.02,
            "tabby_strength": 0.36,
        },
    },
    {
        "id": "tuxedo",
        "names": {"zh": "奶牛", "en": "Tux", "ja": "タキシード"},
        "palette": {
            "fur": (31, 31, 32),
            "shadow": (7, 8, 9),
            "highlight": (74, 76, 78),
            "pattern": (45, 46, 48),
            "cream": (250, 247, 237),
            "nose": (221, 137, 124),
            "inner_ear": (190, 129, 129),
            "eye": (86, 128, 166),
            "eye_light": (228, 245, 255),
            "collar": None,
            "patches": ((250, 247, 237),),
            "white_ratio": 0.42,
            "tabby_strength": 0.08,
        },
    },
    {
        "id": "siamese",
        "names": {"zh": "暹罗", "en": "Siam", "ja": "シャム"},
        "palette": {
            "fur": (224, 209, 180),
            "shadow": (67, 52, 44),
            "highlight": (251, 238, 212),
            "pattern": (49, 39, 35),
            "cream": (242, 230, 205),
            "nose": (56, 43, 45),
            "inner_ear": (180, 126, 118),
            "eye": (87, 167, 224),
            "eye_light": (231, 249, 255),
            "collar": None,
            "patches": ((58, 45, 39),),
            "white_ratio": 0.08,
            "tabby_strength": 0.12,
        },
    },
    {
        "id": "maine",
        "names": {"zh": "缅因", "en": "Maine", "ja": "メイン"},
        "palette": {
            "fur": (143, 108, 67),
            "shadow": (63, 43, 31),
            "highlight": (216, 180, 120),
            "pattern": (72, 49, 31),
            "cream": (245, 235, 207),
            "nose": (218, 142, 151),
            "inner_ear": (228, 158, 151),
            "eye": (213, 166, 52),
            "eye_light": (255, 237, 185),
            "collar": None,
            "patches": ((245, 235, 207),),
            "white_ratio": 0.30,
            "tabby_strength": 0.86,
        },
    },
)


def app_data_dir() -> Path:
    root = os.environ.get("LOCALAPPDATA")
    if root:
        return Path(root) / APP_NAME
    return Path.home() / f".{APP_NAME.lower()}"


def asset_dir() -> Path:
    path = app_data_dir() / "cat_pack"
    path.mkdir(parents=True, exist_ok=True)
    return path


def candidate_root_dir() -> Path:
    path = app_data_dir() / "candidate_packs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def candidate_pack_dir(candidate_id: str) -> Path:
    path = candidate_root_dir() / candidate_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def bundled_candidate_pack_dir(candidate_id: str) -> Path:
    return bundled_asset(f"assets/candidate_packs/{candidate_id}")


def config_path() -> Path:
    return app_data_dir() / "config.json"


def bundled_asset(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(clamp(round(a[i] * (1 - t) + b[i] * t), 0, 255) for i in range(3))


def enable_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def luminance(color: tuple[int, int, int]) -> float:
    return color[0] * 0.299 + color[1] * 0.587 + color[2] * 0.114


def saturation(color: tuple[int, int, int]) -> int:
    return max(color) - min(color)


@dataclass
class Palette:
    fur: tuple[int, int, int]
    shadow: tuple[int, int, int]
    highlight: tuple[int, int, int]
    pattern: tuple[int, int, int]
    cream: tuple[int, int, int]
    nose: tuple[int, int, int]
    inner_ear: tuple[int, int, int]
    eye: tuple[int, int, int]
    eye_light: tuple[int, int, int]
    collar: tuple[int, int, int] | None
    patches: tuple[tuple[int, int, int], ...]
    white_ratio: float
    tabby_strength: float


class PixelCatGenerator:
    def __init__(self, output: Path):
        self.output = output

    def build_from_images(self, files: list[str]) -> None:
        palette = self._palette_from_images(files) if files else self._default_palette()
        self.build_from_palette(palette, source="photo_or_default")

    def build_from_palette(self, palette: Palette, source: str = "local_palette") -> None:
        self._clear_old_pack()
        for action in ACTION_ORDER:
            frames = getattr(self, f"_draw_{action}")(palette)
            action_dir = self.output / action
            action_dir.mkdir(parents=True, exist_ok=True)
            for index, frame in enumerate(frames):
                frame.save(action_dir / f"{index:02d}.png")
        (self.output / "manifest.json").write_text(
            json.dumps(
                {
                    "actions": list(ACTION_ORDER),
                    "size": SPRITE_SIZE,
                    "version": PACK_VERSION,
                    "source": source,
                    "repair_version": AI_REPAIR_VERSION,
                    "frames": {action: len(list((self.output / action).glob("*.png"))) for action in ACTION_ORDER},
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    def build_from_sprite_sheet(self, sheet: Image.Image) -> None:
        sheet = sheet.convert("RGBA").resize((1024, 1024), Image.Resampling.NEAREST)
        mapping = [
            ("idle", 0, 0),
            ("sleep", 1, 0),
            ("eat", 2, 0),
            ("drink", 3, 0),
            ("groom", 0, 1),
            ("stretch", 1, 1),
            ("run", 2, 1),
            ("meow", 3, 1),
        ]
        cells = self._extract_ai_slots(sheet, mapping)

        for action, _col, _row in mapping:
            if self._sprite_coverage(cells[action]) < 0.035 or not self._is_complete_sprite(cells[action]):
                raise RuntimeError(f"AI sprite for {action} is incomplete. Please regenerate.")

        cells["look"] = cells["meow"]
        cells["chase"] = cells["run"]
        cells["hide"] = cells["idle"]
        self._clear_old_pack()
        for action in ACTION_ORDER:
            action_dir = self.output / action
            action_dir.mkdir(parents=True, exist_ok=True)
            frames = self._ai_variants(cells[action], action)
            for index, frame in enumerate(frames):
                frame.save(action_dir / f"{index:02d}.png")

        (self.output / "manifest.json").write_text(
            json.dumps(
                {
                    "actions": list(ACTION_ORDER),
                    "size": SPRITE_SIZE,
                    "version": PACK_VERSION,
                    "source": "ai_sprite_sheet",
                    "repair_version": AI_REPAIR_VERSION,
                    "frames": {action: len(list((self.output / action).glob("*.png"))) for action in ACTION_ORDER},
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    def _extract_ai_slots(self, sheet: Image.Image, mapping: list[tuple[str, int, int]]) -> dict[str, Image.Image]:
        clean = self._remove_sheet_background(sheet)
        alpha = clean.getchannel("A")
        components = self._sheet_components(alpha)
        if not components:
            raise RuntimeError("AI sprite sheet contains no visible sprites.")

        slots: dict[tuple[int, int], list[tuple[int, tuple[int, int, int, int]]]] = {(col, row): [] for _action, col, row in mapping}
        for count, bbox in components:
            left, top, right, bottom = bbox
            width = right - left
            height = bottom - top
            if count < 80 or width < 10 or height < 10:
                continue
            cx = (left + right) / 2
            cy = (top + bottom) / 2
            col = clamp(int(cx / (clean.width / 4)), 0, 3)
            row = clamp(int(cy / (clean.height / 2)), 0, 1)
            slots.setdefault((col, row), []).append((count, bbox))

        cells: dict[str, Image.Image] = {}
        for action, col, row in mapping:
            bboxes = [bbox for count, bbox in slots.get((col, row), []) if count >= 80]
            if not bboxes:
                crop = sheet.crop((col * 256, row * 512, col * 256 + 256, row * 512 + 512))
                cells[action] = self._prepare_ai_cell(crop, action)
                continue
            bbox = self._union_bbox(bboxes)
            cells[action] = self._prepare_ai_bbox(clean, bbox)
        return cells

    def _remove_sheet_background(self, sheet: Image.Image) -> Image.Image:
        sheet = sheet.convert("RGBA")
        data = []
        for r, g, b, a in sheet.getdata():
            color = (r, g, b)
            if a < 12 or (luminance(color) > 224 and saturation(color) < 45):
                data.append((r, g, b, 0))
            else:
                data.append((r, g, b, a))
        result = sheet.copy()
        result.putdata(data)
        return result

    def _sheet_components(self, alpha: Image.Image) -> list[tuple[int, tuple[int, int, int, int]]]:
        width, height = alpha.size
        pixels = alpha.load()
        seen: set[tuple[int, int]] = set()
        components: list[tuple[int, tuple[int, int, int, int]]] = []
        for y in range(height):
            for x in range(width):
                if pixels[x, y] <= 20 or (x, y) in seen:
                    continue
                stack = [(x, y)]
                seen.add((x, y))
                count = 0
                min_x = max_x = x
                min_y = max_y = y
                while stack:
                    px, py = stack.pop()
                    count += 1
                    min_x = min(min_x, px)
                    max_x = max(max_x, px)
                    min_y = min(min_y, py)
                    max_y = max(max_y, py)
                    for nx in (px - 1, px, px + 1):
                        for ny in (py - 1, py, py + 1):
                            if nx < 0 or ny < 0 or nx >= width or ny >= height or (nx, ny) in seen:
                                continue
                            if pixels[nx, ny] > 20:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                components.append((count, (min_x, min_y, max_x + 1, max_y + 1)))
        return components

    def _union_bbox(self, bboxes: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
        return (
            min(bbox[0] for bbox in bboxes),
            min(bbox[1] for bbox in bboxes),
            max(bbox[2] for bbox in bboxes),
            max(bbox[3] for bbox in bboxes),
        )

    def _prepare_ai_bbox(self, image: Image.Image, bbox: tuple[int, int, int, int]) -> Image.Image:
        margin = 8
        left = max(0, bbox[0] - margin)
        top = max(0, bbox[1] - margin)
        right = min(image.width, bbox[2] + margin)
        bottom = min(image.height, bbox[3] + margin)
        crop = image.crop((left, top, right, bottom))
        crop = self._remove_detached_artifacts(crop)
        crop_bbox = crop.getbbox()
        if not crop_bbox:
            return Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        crop = crop.crop(crop_bbox)
        crop.thumbnail((SPRITE_SIZE - 8, SPRITE_SIZE - 8), Image.Resampling.NEAREST)
        canvas = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        canvas.alpha_composite(crop, ((SPRITE_SIZE - crop.width) // 2, SPRITE_SIZE - crop.height + 2))
        return canvas

    def repair_existing_ai_pack(self) -> None:
        procedural_run = self._draw_run(self._default_palette())
        for action in ACTION_ORDER:
            action_dir = self.output / action
            action_dir.mkdir(parents=True, exist_ok=True)
            if action in {"run", "chase"}:
                for old in action_dir.glob("*.png"):
                    old.unlink()
                for index, frame in enumerate(procedural_run):
                    frame.save(action_dir / f"{index:02d}.png")
                continue

            paths = sorted(action_dir.glob("*.png"))
            if not paths:
                frames = self._ai_variants(self._fallback_sprite_for_action(action), action)
                for index, frame in enumerate(frames):
                    frame.save(action_dir / f"{index:02d}.png")
                continue

            for path in paths:
                try:
                    image = Image.open(path).convert("RGBA").resize((SPRITE_SIZE, SPRITE_SIZE), Image.Resampling.NEAREST)
                except Exception:
                    image = self._fallback_sprite_for_action(action)
                cleaned = self._remove_detached_artifacts(image)
                if self._sprite_coverage(cleaned) < 0.035 or not self._is_complete_sprite(cleaned):
                    cleaned = self._fallback_sprite_for_action(action)
                cleaned.save(path)

        manifest_path = self.output / "manifest.json"
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        except Exception:
            data = {}
        data.update(
            {
                "actions": list(ACTION_ORDER),
                "size": SPRITE_SIZE,
                "version": PACK_VERSION,
                "source": "ai_sprite_sheet",
                "repair_version": AI_REPAIR_VERSION,
                "frames": {action: len(list((self.output / action).glob("*.png"))) for action in ACTION_ORDER},
            }
        )
        manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def validate_and_repair_pack(self, strict: bool = False) -> bool:
        changed = False
        for action in ACTION_ORDER:
            action_dir = self.output / action
            action_dir.mkdir(parents=True, exist_ok=True)
            paths = sorted(action_dir.glob("*.png"))
            if not paths:
                if strict:
                    raise RuntimeError(f"Missing AI frames for {action}.")
                continue
            for path in paths:
                try:
                    image = Image.open(path).convert("RGBA").resize((SPRITE_SIZE, SPRITE_SIZE), Image.Resampling.NEAREST)
                except Exception:
                    if strict:
                        raise RuntimeError(f"Broken AI frame: {path.name}.")
                    continue
                cleaned = self._remove_detached_artifacts(image)
                if self._sprite_coverage(cleaned) < 0.035 or not self._is_complete_sprite(cleaned):
                    if strict:
                        raise RuntimeError(f"Incomplete AI frame: {action}/{path.name}.")
                    continue
                if cleaned.tobytes() != image.tobytes():
                    changed = True
                    cleaned.save(path)
        if changed:
            manifest_path = self.output / "manifest.json"
            try:
                data = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
            except Exception:
                data = {}
            data.update(
                {
                    "actions": list(ACTION_ORDER),
                    "size": SPRITE_SIZE,
                    "version": PACK_VERSION,
                    "repair_version": AI_REPAIR_VERSION,
                    "frames": {action: len(list((self.output / action).glob("*.png"))) for action in ACTION_ORDER},
                }
            )
            manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return changed

    def _prepare_ai_cell(self, crop: Image.Image, action: str = "") -> Image.Image:
        crop = crop.convert("RGBA")
        corners = [crop.getpixel((0, 0)), crop.getpixel((crop.width - 1, 0)), crop.getpixel((0, crop.height - 1)), crop.getpixel((crop.width - 1, crop.height - 1))]
        corner = tuple(round(sum(px[i] for px in corners) / len(corners)) for i in range(3))
        data = []
        for r, g, b, a in crop.getdata():
            if a < 12 or (abs(r - corner[0]) + abs(g - corner[1]) + abs(b - corner[2]) < 36 and luminance((r, g, b)) > 218):
                data.append((r, g, b, 0))
            else:
                data.append((r, g, b, a))
        crop.putdata(data)
        crop = self._remove_detached_artifacts(crop)
        bbox = crop.getbbox()
        if not bbox:
            return Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        margin = 10
        if bbox[0] <= margin or bbox[1] <= margin or bbox[2] >= crop.width - margin or bbox[3] >= crop.height - margin:
            return Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        if bbox:
            crop = crop.crop(bbox)
        crop.thumbnail((SPRITE_SIZE - 8, SPRITE_SIZE - 8), Image.Resampling.NEAREST)
        canvas = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        canvas.alpha_composite(crop, ((SPRITE_SIZE - crop.width) // 2, SPRITE_SIZE - crop.height + 2))
        return canvas

    def _fallback_sprite_for_action(self, action: str) -> Image.Image:
        palette = self._default_palette()
        if action == "sleep":
            return self._draw_sleep(palette)[0]
        if action == "eat":
            return self._draw_eat(palette)[0]
        if action == "drink":
            return self._draw_drink(palette)[0]
        if action in {"run", "chase"}:
            return self._draw_run(palette)[0]
        if action == "stretch":
            return self._draw_stretch(palette)[0]
        if action == "groom":
            return self._draw_groom(palette)[0]
        if action == "meow":
            return self._draw_meow(palette)[1]
        return self._cute_sit(palette, look=True)

    def _is_complete_sprite(self, sprite: Image.Image) -> bool:
        bbox = sprite.getchannel("A").getbbox()
        if not bbox:
            return False
        left, top, right, bottom = bbox
        edge_margin = 3
        if left <= edge_margin or top <= edge_margin or right >= SPRITE_SIZE - edge_margin:
            return False
        width = right - left
        height = bottom - top
        if width < 24 or height < 24:
            return False
        return True

    def _largest_component_only(self, image: Image.Image) -> Image.Image:
        image = image.convert("RGBA")
        alpha = image.getchannel("A")
        width, height = image.size
        pixels = alpha.load()
        seen: set[tuple[int, int]] = set()
        best: list[tuple[int, int]] = []
        for y in range(height):
            for x in range(width):
                if pixels[x, y] <= 20 or (x, y) in seen:
                    continue
                component: list[tuple[int, int]] = []
                stack = [(x, y)]
                seen.add((x, y))
                while stack:
                    px, py = stack.pop()
                    component.append((px, py))
                    for nx in (px - 1, px, px + 1):
                        for ny in (py - 1, py, py + 1):
                            if nx < 0 or ny < 0 or nx >= width or ny >= height or (nx, ny) in seen:
                                continue
                            if pixels[nx, ny] > 20:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                if len(component) > len(best):
                    best = component
        if not best:
            return image
        mask = Image.new("L", image.size, 0)
        mask_pixels = mask.load()
        for x, y in best:
            mask_pixels[x, y] = pixels[x, y]
        result = Image.new("RGBA", image.size, (0, 0, 0, 0))
        result.alpha_composite(image)
        result.putalpha(mask)
        return result

    def _remove_detached_artifacts(self, image: Image.Image) -> Image.Image:
        image = image.convert("RGBA")
        alpha = image.getchannel("A")
        width, height = image.size
        pixels = alpha.load()
        seen: set[tuple[int, int]] = set()
        components: list[tuple[int, tuple[int, int, int, int], list[tuple[int, int]]]] = []
        for y in range(height):
            for x in range(width):
                if pixels[x, y] <= 20 or (x, y) in seen:
                    continue
                stack = [(x, y)]
                seen.add((x, y))
                points: list[tuple[int, int]] = []
                while stack:
                    px, py = stack.pop()
                    points.append((px, py))
                    for nx in (px - 1, px, px + 1):
                        for ny in (py - 1, py, py + 1):
                            if nx < 0 or ny < 0 or nx >= width or ny >= height or (nx, ny) in seen:
                                continue
                            if pixels[nx, ny] > 20:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                xs = [point[0] for point in points]
                ys = [point[1] for point in points]
                components.append((len(points), (min(xs), min(ys), max(xs) + 1, max(ys) + 1), points))
        if not components:
            return image

        components.sort(key=lambda item: item[0], reverse=True)
        main_count, main_bbox, _points = components[0]
        keep: list[tuple[int, int]] = []
        for count, bbox, points in components:
            distance = self._bbox_gap(main_bbox, bbox)
            if bbox == main_bbox or (distance <= 8 and count >= main_count * 0.035) or (distance <= 22 and count >= main_count * 0.16):
                keep.extend(points)
        mask = Image.new("L", image.size, 0)
        mask_pixels = mask.load()
        for x, y in keep:
            mask_pixels[x, y] = pixels[x, y]
        result = Image.new("RGBA", image.size, (0, 0, 0, 0))
        result.alpha_composite(image)
        result.putalpha(mask)
        return result

    def _bbox_gap(self, a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> int:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        dx = max(ax1 - bx2, bx1 - ax2, 0)
        dy = max(ay1 - by2, by1 - ay2, 0)
        return max(dx, dy)

    def _sprite_coverage(self, sprite: Image.Image) -> float:
        alpha = sprite.getchannel("A")
        bbox = alpha.getbbox()
        if not bbox:
            return 0.0
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        return (width * height) / float(SPRITE_SIZE * SPRITE_SIZE)

    def _ai_variants(self, sprite: Image.Image, action: str) -> list[Image.Image]:
        if action in {"run", "chase"}:
            offsets = [(0, 0), (2, -2), (0, 1), (-2, -1)]
        elif action in {"eat", "drink", "groom", "meow"}:
            offsets = [(0, 0), (0, 2), (0, 0), (0, -1)]
        elif action == "sleep":
            offsets = [(0, 1), (0, 0), (0, -1), (0, 0)]
        else:
            offsets = [(0, 0), (0, -1), (0, 0)]
        frames = []
        for dx, dy in offsets:
            canvas = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
            bbox = sprite.getchannel("A").getbbox()
            if bbox:
                dx = clamp(dx, 4 - bbox[0], SPRITE_SIZE - 4 - bbox[2])
                dy = clamp(dy, 4 - bbox[1], SPRITE_SIZE - bbox[3])
            canvas.alpha_composite(sprite, (dx, dy))
            frames.append(canvas)
        return frames

    def _clear_old_pack(self) -> None:
        if self.output.exists():
            for path in self.output.iterdir():
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
        self.output.mkdir(parents=True, exist_ok=True)

    def _palette_from_images(self, files: list[str]) -> Palette:
        pixels: list[tuple[int, int, int]] = []

        for file in files[:5]:
            try:
                image = Image.open(file).convert("RGB")
            except Exception:
                continue
            image.thumbnail((180, 180))
            crop = self._center_crop(image)
            crop = crop.resize((64, 64), Image.Resampling.BILINEAR)
            for color in crop.getdata():
                r, g, b = color
                if luminance(color) < 28:
                    continue
                pixels.append(color)

        if not pixels:
            return self._default_palette()

        whites = [p for p in pixels if luminance(p) > 178 and saturation(p) < 62]
        blacks = [p for p in pixels if luminance(p) < 70 and saturation(p) < 70]
        colored = [p for p in pixels if p not in whites and luminance(p) > 36]
        if len(colored) < 24:
            colored = pixels

        swatches = self._dominant_swatches(colored)
        fur = swatches[0] if swatches else self._mean_color(colored)
        if len(blacks) > len(pixels) * 0.30 and luminance(fur) > 95:
            fur = self._mean_color(blacks)

        white_ratio = len(whites) / max(1, len(pixels))
        dark_ratio = len(blacks) / max(1, len(pixels))
        colored.sort(key=luminance)
        shadow_source = colored[max(0, int(len(colored) * 0.15) - 1)]
        high_source = colored[min(len(colored) - 1, int(len(colored) * 0.86))]

        values = [luminance(p) for p in colored]
        mean_lum = sum(values) / len(values)
        variance = sum((v - mean_lum) ** 2 for v in values) / len(values)
        texture_score = clamp(round((variance ** 0.5) * 2.0), 8, 82) / 100
        tabby_strength = texture_score
        if len(swatches) >= 3:
            tabby_strength = max(tabby_strength, 0.34)
        if dark_ratio > 0.55:
            tabby_strength *= 0.45

        patch_colors = tuple(
            color
            for color in swatches[1:4]
            if abs(luminance(color) - luminance(fur)) > 28 or self._color_distance(color, fur) > 58
        )

        cream = (248, 239, 214) if white_ratio > 0.10 else mix(fur, high_source, 0.28)
        eye = (39, 28, 18) if luminance(fur) > 105 else (229, 184, 68)
        nose = (220, 116, 110) if luminance(fur) > 75 else (92, 64, 71)
        collar = self._detect_collar_color(pixels, fur)

        return Palette(
            fur=fur,
            shadow=mix(shadow_source, (20, 20, 24), 0.18),
            highlight=mix(high_source, (255, 255, 235), 0.12),
            pattern=mix(shadow_source, fur, 0.18),
            cream=cream,
            nose=nose,
            inner_ear=(238, 137, 110),
            eye=eye,
            eye_light=(255, 244, 215),
            collar=collar,
            patches=patch_colors,
            white_ratio=white_ratio,
            tabby_strength=tabby_strength,
        )

    def _mean_color(self, colors: list[tuple[int, int, int]]) -> tuple[int, int, int]:
        strip = Image.new("RGB", (len(colors), 1))
        strip.putdata(colors)
        return tuple(round(v) for v in ImageStat.Stat(strip).mean)

    def _dominant_swatches(self, colors: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
        buckets: Counter[tuple[int, int, int]] = Counter()
        for r, g, b in colors:
            key = (round(r / 24) * 24, round(g / 24) * 24, round(b / 24) * 24)
            buckets[key] += 1
        swatches: list[tuple[int, int, int]] = []
        for key, _count in buckets.most_common(12):
            color = tuple(clamp(channel, 0, 255) for channel in key)
            if all(self._color_distance(color, existing) > 38 for existing in swatches):
                swatches.append(color)
            if len(swatches) == 4:
                break
        return swatches

    def _color_distance(self, a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
        return sum((a[index] - b[index]) ** 2 for index in range(3)) ** 0.5

    def _detect_collar_color(self, pixels: list[tuple[int, int, int]], fur: tuple[int, int, int]) -> tuple[int, int, int] | None:
        saturated = [
            color
            for color in pixels
            if saturation(color) > 88 and luminance(color) > 45 and self._color_distance(color, fur) > 80
        ]
        if len(saturated) / max(1, len(pixels)) < 0.012:
            return None
        swatches = self._dominant_swatches(saturated)
        if not swatches:
            return None
        return swatches[0]

    def _center_crop(self, image: Image.Image) -> Image.Image:
        w, h = image.size
        side = min(w, h)
        left = max(0, (w - side) // 2)
        top = max(0, (h - side) // 2)
        return image.crop((left, top, left + side, top + side))

    def _default_palette(self) -> Palette:
        return Palette(
            fur=(221, 143, 48),
            shadow=(126, 73, 34),
            highlight=(255, 187, 76),
            pattern=(175, 95, 21),
            cream=(248, 239, 214),
            nose=(220, 116, 110),
            inner_ear=(237, 132, 104),
            eye=(43, 31, 20),
            eye_light=(255, 243, 210),
            collar=(192, 28, 35),
            patches=((255, 243, 218), (160, 88, 28)),
            white_ratio=0.28,
            tabby_strength=0.74,
        )

    def _new(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        img = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        return img, ImageDraw.Draw(img)

    def _poly(self, draw: ImageDraw.ImageDraw, points: list[tuple[int, int]], fill: tuple[int, int, int], outline: tuple[int, int, int] | None = None) -> None:
        if outline:
            draw.polygon(points, fill=outline + (255,))
            cx = sum(p[0] for p in points) / len(points)
            cy = sum(p[1] for p in points) / len(points)
            inner = [(round(cx + (x - cx) * 0.88), round(cy + (y - cy) * 0.88)) for x, y in points]
            draw.polygon(inner, fill=fill + (255,))
        else:
            draw.polygon(points, fill=fill + (255,))

    def _ellipse(self, draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill: tuple[int, int, int], outline: tuple[int, int, int], width: int = 3) -> None:
        draw.ellipse(box, fill=fill + (255,), outline=outline + (255,), width=width)

    def _line(self, draw: ImageDraw.ImageDraw, points: list[tuple[int, int]], color: tuple[int, int, int], width: int) -> None:
        draw.line(points, fill=color + (255,), width=width, joint="curve")

    def _stripe(self, draw: ImageDraw.ImageDraw, points: list[tuple[int, int]], palette: Palette, width: int = 5) -> None:
        self._line(draw, points, palette.pattern, width)
        if width > 3:
            self._line(draw, [(x + 1, y + 1) for x, y in points], mix(palette.pattern, palette.highlight, 0.18), max(1, width // 3))

    def _body_mask(self, palette: Palette) -> bool:
        return palette.white_ratio > 0.08

    def _draw_markings(self, draw: ImageDraw.ImageDraw, palette: Palette, body_shift: int, head_x: int, head_y: int) -> None:
        self._draw_color_patches(draw, palette, body_shift, head_x, head_y)
        if palette.tabby_strength < 0.22:
            return
        stripes = [
            [(36, 45 + body_shift), (44, 39 + body_shift), (54, 38 + body_shift)],
            [(48, 52 + body_shift), (56, 44 + body_shift), (68, 43 + body_shift)],
            [(59, 62 + body_shift), (67, 53 + body_shift), (79, 52 + body_shift)],
            [(31, 62 + body_shift), (42, 67 + body_shift), (49, 77 + body_shift)],
            [(72, 67 + body_shift), (82, 70 + body_shift), (90, 80 + body_shift)],
        ]
        for index, points in enumerate(stripes):
            if index / len(stripes) <= palette.tabby_strength:
                self._stripe(draw, points, palette, 5)

        for offset in (0, 7, 14):
            self._stripe(draw, [(head_x + 19 + offset, head_y + 6), (head_x + 20 + offset, head_y + 18)], palette, 3)

    def _draw_color_patches(self, draw: ImageDraw.ImageDraw, palette: Palette, body_shift: int, head_x: int, head_y: int) -> None:
        if not palette.patches:
            return
        patch_shapes = [
            [(43, 47 + body_shift), (58, 40 + body_shift), (70, 47 + body_shift), (68, 61 + body_shift), (50, 63 + body_shift)],
            [(62, 66 + body_shift), (80, 60 + body_shift), (91, 70 + body_shift), (86, 84 + body_shift), (67, 82 + body_shift)],
            [(30, 58 + body_shift), (42, 55 + body_shift), (50, 67 + body_shift), (43, 79 + body_shift), (29, 74 + body_shift)],
            [(head_x + 9, head_y + 21), (head_x + 25, head_y + 15), (head_x + 31, head_y + 29), (head_x + 22, head_y + 40), (head_x + 10, head_y + 34)],
        ]
        for index, color in enumerate(palette.patches):
            shape = patch_shapes[index % len(patch_shapes)]
            draw.polygon(shape, fill=mix(color, palette.fur, 0.12) + (255,))

    def _draw_tail(self, draw: ImageDraw.ImageDraw, palette: Palette, base: tuple[int, int], curl: int, lift: int) -> None:
        x, y = base
        points = [(x, y), (x - 13, y + 3 - lift), (x - 25 - curl, y + 14 - lift), (x - 30 - curl, y + 32)]
        self._line(draw, points, palette.shadow, 17)
        self._line(draw, points, palette.fur, 12)
        for t in (0.30, 0.52, 0.75):
            px = round(x + (points[-1][0] - x) * t)
            py = round(y + (points[-1][1] - y) * t)
            self._line(draw, [(px - 4, py - 5), (px + 5, py + 7)], palette.pattern, 4)

    def _standing_cat(
        self,
        palette: Palette,
        body_shift: int = 0,
        head_shift: int = 0,
        tail_lift: int = 0,
        blink: bool = False,
        look: bool = False,
        mouth_open: bool = False,
        leg_phase: int = 0,
    ) -> Image.Image:
        img, draw = self._new()
        outline = palette.shadow
        body_y = 45 + body_shift
        head_x = 70
        head_y = 29 + head_shift

        self._draw_tail(draw, palette, (35, body_y + 20), curl=tail_lift // 2, lift=tail_lift)

        self._ellipse(draw, (25, body_y - 9, 92, body_y + 34), palette.fur, outline, 3)
        draw.rectangle((35, body_y + 17, 78, body_y + 37), fill=palette.fur + (255,))
        draw.line((32, body_y + 24, 88, body_y + 24), fill=mix(palette.shadow, palette.fur, 0.45) + (255,), width=2)

        if self._body_mask(palette):
            draw.pieslice((36, body_y + 4, 86, body_y + 47), 8, 176, fill=palette.cream + (255,))
            draw.rectangle((73, body_y + 16, 92, body_y + 40), fill=palette.cream + (255,))

        self._draw_markings(draw, palette, body_shift, head_x, head_y)

        back_leg_x = 32 + min(4, leg_phase)
        front_leg_x = 78 - min(5, leg_phase)
        has_socks = palette.white_ratio > 0.12
        self._leg(draw, palette, (back_leg_x, body_y + 26), bent=True, white=palette.white_ratio > 0.24, phase=leg_phase)
        self._leg(draw, palette, (55 - leg_phase, body_y + 28), bent=False, white=has_socks, phase=-leg_phase)
        self._leg(draw, palette, (front_leg_x, body_y + 25), bent=False, white=has_socks, phase=-leg_phase)
        self._leg(draw, palette, (91 + leg_phase, body_y + 22), bent=False, white=palette.white_ratio > 0.18, phase=leg_phase)

        self._head(draw, palette, head_x, head_y, blink=blink, look=look, mouth_open=mouth_open)
        if palette.collar:
            self._line(draw, [(82, head_y + 37), (105, head_y + 44)], palette.shadow, 5)
            self._line(draw, [(83, head_y + 36), (104, head_y + 43)], palette.collar, 4)
            draw.rectangle((96, head_y + 42, 101, head_y + 47), fill=(230, 151, 34, 255))
        return img

    def _leg(self, draw: ImageDraw.ImageDraw, palette: Palette, origin: tuple[int, int], bent: bool, white: bool, phase: int) -> None:
        x, y = origin
        foot = palette.cream if white else palette.fur
        outline = palette.shadow
        if bent:
            points = [(x, y), (x + 12, y + 1), (x + 11 + phase, y + 20), (x - 2 + phase, y + 24)]
        else:
            points = [(x, y), (x + 11, y), (x + 13 + phase, y + 31), (x + 2 + phase, y + 34)]
        self._poly(draw, points, palette.fur, outline)
        draw.rounded_rectangle((points[-1][0] - 2, points[-1][1] - 4, points[-1][0] + 14, points[-1][1] + 6), radius=2, fill=foot + (255,), outline=outline + (255,), width=2)
        for toe in (0, 5, 10):
            draw.line((points[-1][0] + toe, points[-1][1] + 1, points[-1][0] + toe + 2, points[-1][1] + 4), fill=mix(outline, foot, 0.55) + (255,), width=1)

    def _head(self, draw: ImageDraw.ImageDraw, palette: Palette, x: int, y: int, blink: bool, look: bool, mouth_open: bool = False) -> None:
        outline = palette.shadow
        self._poly(draw, [(x + 5, y + 13), (x + 12, y - 11), (x + 26, y + 12)], palette.fur, outline)
        self._poly(draw, [(x + 32, y + 12), (x + 48, y - 9), (x + 53, y + 17)], palette.fur, outline)
        self._poly(draw, [(x + 12, y + 11), (x + 15, y + 0), (x + 24, y + 12)], palette.inner_ear)
        self._poly(draw, [(x + 37, y + 12), (x + 46, y + 1), (x + 48, y + 15)], palette.inner_ear)
        self._ellipse(draw, (x + 4, y + 8, x + 55, y + 53), palette.fur, outline, 3)

        draw.pieslice((x + 11, y + 29, x + 36, y + 56), 180, 360, fill=palette.cream + (255,))
        draw.pieslice((x + 26, y + 29, x + 52, y + 56), 180, 360, fill=palette.cream + (255,))
        self._stripe(draw, [(x + 25, y + 10), (x + 23, y + 23)], palette, 3)
        self._stripe(draw, [(x + 31, y + 9), (x + 31, y + 23)], palette, 3)
        self._stripe(draw, [(x + 37, y + 11), (x + 40, y + 24)], palette, 3)

        eye_dx = 3 if look else 0
        if blink:
            draw.line((x + 16, y + 29, x + 25, y + 29), fill=palette.eye + (255,), width=3)
            draw.line((x + 39, y + 29, x + 48, y + 29), fill=palette.eye + (255,), width=3)
        else:
            self._eye(draw, palette, x + 17 + eye_dx, y + 23)
            self._eye(draw, palette, x + 40 + eye_dx, y + 23)

        draw.polygon([(x + 31, y + 36), (x + 36, y + 36), (x + 33, y + 40)], fill=palette.nose + (255,))
        if mouth_open:
            draw.rectangle((x + 28, y + 43, x + 40, y + 51), fill=(84, 22, 28, 255))
            draw.rectangle((x + 31, y + 47, x + 37, y + 52), fill=(210, 54, 61, 255))
            draw.line((x + 33, y + 40, x + 33, y + 43), fill=outline + (255,), width=2)
        else:
            draw.line((x + 33, y + 40, x + 32, y + 44, x + 27, y + 45), fill=outline + (255,), width=2)
            draw.line((x + 34, y + 40, x + 36, y + 44, x + 42, y + 44), fill=outline + (255,), width=2)
        for wy in (36, 40):
            draw.line((x + 24, y + wy, x + 4, y + wy - 4), fill=mix(outline, palette.cream, 0.45) + (255,), width=1)
            draw.line((x + 43, y + wy, x + 57, y + wy - 3), fill=mix(outline, palette.cream, 0.45) + (255,), width=1)

    def _eye(self, draw: ImageDraw.ImageDraw, palette: Palette, x: int, y: int) -> None:
        draw.rectangle((x - 2, y - 2, x + 8, y + 11), fill=(38, 27, 18, 255))
        draw.rectangle((x, y, x + 7, y + 9), fill=palette.eye + (255,))
        draw.rectangle((x + 3, y + 1, x + 6, y + 8), fill=(18, 14, 12, 255))
        draw.rectangle((x + 5, y + 1, x + 7, y + 3), fill=palette.eye_light + (255,))

    def _cute_sit(
        self,
        palette: Palette,
        bob: int = 0,
        blink: bool = False,
        look: bool = False,
        mouth_open: bool = False,
    ) -> Image.Image:
        img, draw = self._new()
        outline = palette.shadow
        ox = 16
        oy = 12 + bob
        shadow = mix(outline, (0, 0, 0), 0.18)
        draw.ellipse((31, 103, 96, 118), fill=shadow + (90,))

        tail = [(34, 83 + bob), (18, 82 + bob), (13, 63 + bob), (26, 51 + bob)]
        self._line(draw, tail, outline, 15)
        self._line(draw, tail, palette.fur, 10)
        for y in (60, 70, 80):
            self._line(draw, [(21, y + bob), (31, y + 5 + bob)], palette.pattern, 3)

        self._ellipse(draw, (40, 59 + bob, 88, 109 + bob), palette.fur, outline, 4)
        if self._body_mask(palette):
            draw.rectangle((55, 72 + bob, 75, 103 + bob), fill=palette.cream + (255,))
            draw.rectangle((50, 91 + bob, 80, 108 + bob), fill=palette.cream + (255,))
        self._draw_color_patches(draw, palette, 25 + bob, 38, 28 + bob)

        for x in (45, 75):
            draw.rectangle((x, 91 + bob, x + 12, 109 + bob), fill=palette.fur + (255,), outline=outline + (255,), width=3)
            if palette.white_ratio > 0.10:
                draw.rectangle((x, 101 + bob, x + 12, 109 + bob), fill=palette.cream + (255,))
            draw.line((x + 4, 105 + bob, x + 4, 109 + bob), fill=outline + (255,), width=1)
            draw.line((x + 8, 105 + bob, x + 8, 109 + bob), fill=outline + (255,), width=1)

        self._poly(draw, [(37, 47 + bob), (46, 24 + bob), (57, 50 + bob)], palette.fur, outline)
        self._poly(draw, [(71, 50 + bob), (83, 24 + bob), (91, 49 + bob)], palette.fur, outline)
        self._poly(draw, [(44, 45 + bob), (47, 34 + bob), (53, 49 + bob)], palette.inner_ear)
        self._poly(draw, [(76, 49 + bob), (82, 34 + bob), (85, 49 + bob)], palette.inner_ear)
        self._ellipse(draw, (34, 39 + bob, 94, 85 + bob), palette.fur, outline, 4)
        if palette.tabby_strength > 0.20:
            for x in (55, 63, 71):
                self._stripe(draw, [(x, 40 + bob), (x - 1, 54 + bob)], palette, 3)

        if self._body_mask(palette):
            draw.rectangle((51, 67 + bob, 77, 84 + bob), fill=palette.cream + (255,))
            draw.rectangle((48, 61 + bob, 80, 74 + bob), fill=palette.cream + (255,))

        eye_shift = 2 if look else 0
        if blink:
            draw.line((48, 61 + bob, 57, 61 + bob), fill=palette.eye + (255,), width=3)
            draw.line((73, 61 + bob, 82, 61 + bob), fill=palette.eye + (255,), width=3)
        else:
            self._eye(draw, palette, 49 + eye_shift, 55 + bob)
            self._eye(draw, palette, 74 + eye_shift, 55 + bob)
        draw.polygon([(64, 69 + bob), (69, 69 + bob), (66, 73 + bob)], fill=palette.nose + (255,))
        if mouth_open:
            draw.rectangle((60, 75 + bob, 72, 82 + bob), fill=(82, 22, 28, 255))
            draw.rectangle((63, 79 + bob, 69, 84 + bob), fill=(210, 54, 61, 255))
        else:
            draw.line((66, 73 + bob, 62, 77 + bob, 57, 76 + bob), fill=outline + (255,), width=2)
            draw.line((66, 73 + bob, 70, 77 + bob, 75, 76 + bob), fill=outline + (255,), width=2)
        for wy in (69, 73):
            draw.line((55, wy + bob, 35, wy - 5 + bob), fill=mix(outline, palette.cream, 0.45) + (255,), width=1)
            draw.line((77, wy + bob, 96, wy - 5 + bob), fill=mix(outline, palette.cream, 0.45) + (255,), width=1)
        return img

    def _draw_idle(self, palette: Palette) -> list[Image.Image]:
        return [
            self._cute_sit(palette, bob=0),
            self._cute_sit(palette, bob=-1),
            self._cute_sit(palette, bob=-2),
            self._cute_sit(palette, bob=-1, blink=True),
            self._cute_sit(palette, bob=0),
        ]

    def _draw_look(self, palette: Palette) -> list[Image.Image]:
        return [
            self._cute_sit(palette, look=True),
            self._cute_sit(palette, bob=-1, look=True),
            self._cute_sit(palette, look=True, blink=True),
            self._cute_sit(palette, look=True),
        ]

    def _draw_meow(self, palette: Palette) -> list[Image.Image]:
        return [
            self._cute_sit(palette, look=True),
            self._cute_sit(palette, bob=-1, look=True, mouth_open=True),
            self._cute_sit(palette, bob=-1, look=True, mouth_open=True),
            self._cute_sit(palette, look=True),
        ]

    def _draw_sleep(self, palette: Palette) -> list[Image.Image]:
        frames = []
        for index, breath in enumerate((0, -1, -2, -1, 0)):
            img, draw = self._new()
            outline = palette.shadow
            self._ellipse(draw, (30, 59 + breath, 103, 91 + breath), palette.fur, outline, 3)
            draw.rectangle((42, 76 + breath, 93, 96 + breath), fill=palette.fur + (255,))
            if self._body_mask(palette):
                draw.pieslice((41, 70 + breath, 96, 102 + breath), 0, 180, fill=palette.cream + (255,))
            self._line(draw, [(89, 72 + breath), (72, 84 + breath), (51, 88 + breath), (35, 82 + breath)], palette.shadow, 13)
            self._line(draw, [(88, 71 + breath), (72, 82 + breath), (52, 86 + breath), (36, 81 + breath)], palette.fur, 9)
            for offset in (0, 9):
                self._line(draw, [(78 - offset, 80 + breath), (72 - offset, 86 + breath)], palette.pattern, 3)
            self._ellipse(draw, (16, 58 + breath, 56, 88 + breath), palette.fur, outline, 3)
            self._poly(draw, [(23, 62 + breath), (31, 45 + breath), (39, 64 + breath)], palette.fur, outline)
            draw.line((29, 75 + breath, 44, 75 + breath), fill=palette.eye + (255,), width=3)
            draw.rectangle((22, 90 + breath, 48, 100 + breath), fill=palette.cream + (255,))
            draw.text((91 + index, 43 - index * 2), "z", fill=palette.highlight + (255,))
            frames.append(img)
        return frames

    def _draw_eat(self, palette: Palette) -> list[Image.Image]:
        frames = []
        for dip in (8, 14, 20, 14, 8):
            img = self._standing_cat(palette, head_shift=dip, tail_lift=1)
            draw = ImageDraw.Draw(img)
            draw.ellipse((100, 101, 127, 118), fill=(92, 135, 153, 255), outline=palette.shadow + (255,), width=2)
            draw.rectangle((105, 99, 123, 106), fill=(143, 179, 190, 255))
            for x in (108, 114, 120):
                draw.rectangle((x, 96 + dip // 2, x + 4, 101 + dip // 2), fill=(151, 78, 48, 255))
            frames.append(img)
        return frames

    def _draw_drink(self, palette: Palette) -> list[Image.Image]:
        frames = []
        for ripple, dip in ((0, 12), (1, 18), (2, 22), (1, 18), (0, 12)):
            img = self._standing_cat(palette, head_shift=dip, tail_lift=0)
            draw = ImageDraw.Draw(img)
            draw.ellipse((100, 101, 127, 118), fill=(63, 118, 157, 255), outline=palette.shadow + (255,), width=2)
            draw.arc((104, 103 + ripple, 125, 114 + ripple), 0, 180, fill=(193, 234, 239, 255), width=2)
            frames.append(img)
        return frames

    def _draw_groom(self, palette: Palette) -> list[Image.Image]:
        frames = []
        for paw in (0, 5, 10, 7, 3, 0):
            img = self._standing_cat(palette, blink=paw > 6, tail_lift=2)
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle((68 + paw // 2, 65 - paw, 82 + paw // 2, 83 - paw), radius=3, fill=palette.cream + (255,), outline=palette.shadow + (255,), width=2)
            frames.append(img)
        return frames

    def _draw_stretch(self, palette: Palette) -> list[Image.Image]:
        frames = []
        poses = [(0, 0, 2), (4, 5, 7), (8, 9, 12), (5, 4, 8), (0, 0, 2)]
        for body_down, head_down, lift in poses:
            img, draw = self._new()
            outline = palette.shadow
            self._draw_tail(draw, palette, (34, 67 + body_down), curl=-2, lift=lift)
            self._ellipse(draw, (24, 53 + body_down, 95, 83 + body_down), palette.fur, outline, 3)
            draw.rectangle((38, 73 + body_down, 92, 96 + body_down), fill=palette.fur + (255,))
            if self._body_mask(palette):
                draw.pieslice((44, 64 + body_down, 95, 101 + body_down), 0, 180, fill=palette.cream + (255,))
            has_socks = palette.white_ratio > 0.12
            self._leg(draw, palette, (25, 80 + body_down), bent=False, white=has_socks, phase=-4)
            self._leg(draw, palette, (81, 80 + body_down), bent=False, white=has_socks, phase=6)
            self._head(draw, palette, 70, 41 + head_down, blink=False, look=False)
            self._draw_markings(draw, palette, body_down + 8, 70, 41 + head_down)
            frames.append(img)
        return frames

    def _draw_run(self, palette: Palette) -> list[Image.Image]:
        frames = []
        phases = (-7, -2, 5, 9, 5, -2)
        for index, phase in enumerate(phases):
            frames.append(
                self._standing_cat(
                    palette,
                    body_shift=-2 if index in (1, 4) else 1,
                    head_shift=-1 if index in (0, 3) else 1,
                    tail_lift=8 + abs(phase) // 2,
                    leg_phase=phase,
                )
            )
        return frames

    def _draw_chase(self, palette: Palette) -> list[Image.Image]:
        return self._draw_run(palette)

    def _draw_hide(self, palette: Palette) -> list[Image.Image]:
        return [self._cute_sit(palette, bob=0, look=True)]


class DeskCatApp:
    def __init__(self) -> None:
        enable_dpi_awareness()
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.overrideredirect(True)
        self.root.configure(bg=TRANSPARENT)
        self.root.attributes("-topmost", True)
        try:
            self.root.attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            self.root.attributes("-alpha", 0.96)

        self.scale = 1
        self.paused = False
        self.action = "idle"
        self.frame_index = 0
        self.direction = 1
        self.walkaway_steps = 0
        self.hidden_target: tuple[int, int, int, int] | None = None
        self.mouse_was_down = False
        self.pomodoro_after_id: str | None = None
        self.gift_window: tk.Toplevel | None = None
        self.gift_photo: ImageTk.PhotoImage | None = None
        self.menu_window: tk.Toplevel | None = None
        self.startup_splash: tk.Toplevel | None = None
        self.startup_splash_canvas: tk.Canvas | None = None
        self.startup_splash_status_id: int | None = None
        self.startup_splash_photo: ImageTk.PhotoImage | None = None
        self.menu_mousewheel_widget: tk.Widget | None = None
        self.menu_mousewheel_bound = False
        self.just_closed_menu = False
        self.active_pack_validated = False
        self.candidate_photos: list[ImageTk.PhotoImage] = []
        self.photos: dict[str, dict[str, list[ImageTk.PhotoImage]]] = {}
        self.config = self._load_config()
        self.language = self._normalize_language(str(self.config.get("language", "zh")))
        self.candidate_names = self._load_candidate_names()
        self.ui_font = self._choose_ui_font()
        configured_scale = clamp(int(self.config.get("scale", 1)), 0, len(DISPLAY_SIZES) - 1)
        if self.config.get("scale_version") != SCALE_VERSION:
            configured_scale = clamp(configured_scale - 1, 0, len(DISPLAY_SIZES) - 1)
            self.config["scale_version"] = SCALE_VERSION
            self.config["scale"] = configured_scale
            self._save_config()
        self.scale = configured_scale

        self.meow_sound = self._ensure_meow_sound()

        size = self._display_size()
        self.canvas = tk.Canvas(self.root, width=size, height=size, bg=TRANSPARENT, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.sprite_id = self.canvas.create_image(size // 2, size // 2, anchor="center")

        self.root.bind("<Button-1>", self.on_click)
        self.root.bind("<Button-3>", self.show_menu)
        self.root.bind("<Escape>", self.on_escape)

        self.root.withdraw()
        self._show_startup_splash()
        try:
            self._ensure_pack()
            self._load_sprites()
        finally:
            self._close_startup_splash()
            self.root.deiconify()
        self._place_initial()
        self._schedule_next_action()
        self._schedule_gift()
        self._poll_hide_click()
        self._tick()

    def run(self) -> None:
        self.root.mainloop()

    def _load_config(self) -> dict:
        try:
            return json.loads(config_path().read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _save_config(self) -> None:
        app_data_dir().mkdir(parents=True, exist_ok=True)
        self.config["scale"] = self.scale
        self.config["scale_version"] = SCALE_VERSION
        self.config["language"] = self.language
        self.config["candidate_names"] = self.candidate_names
        config_path().write_text(json.dumps(self.config, indent=2), encoding="utf-8")

    def _show_startup_splash(self) -> None:
        win = tk.Toplevel(self.root)
        self.startup_splash = win
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg="#fffdf8")
        width, height = 420, 300
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        win.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")
        canvas = tk.Canvas(win, width=width, height=height, bg="#fffdf8", highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        self.startup_splash_canvas = canvas
        self._draw_startup_cat_logo(canvas, width)
        canvas.create_text(width // 2, 225, text="DeskCat", fill="#111111", font=self._font(20, "bold"))
        self.startup_splash_status_id = canvas.create_text(
            width // 2,
            256,
            text="正在启动...",
            fill="#5f574a",
            font=self._font(11),
        )
        try:
            win.update_idletasks()
            win.update()
        except tk.TclError:
            pass

    def _draw_startup_cat_logo(self, canvas: tk.Canvas, width: int) -> None:
        path = bundled_asset("assets/startup/loading_cat.png")
        if not path.exists():
            canvas.create_text(width // 2, 128, text="DeskCat", fill="#111111", font=self._font(24, "bold"))
            return
        image = Image.open(path).convert("RGBA")
        image.thumbnail((176, 176), Image.Resampling.LANCZOS)
        self.startup_splash_photo = ImageTk.PhotoImage(image)
        canvas.create_image(width // 2, 122, image=self.startup_splash_photo, anchor="center")

    def _update_startup_splash(self, text: str) -> None:
        canvas = self.startup_splash_canvas
        win = self.startup_splash
        if not canvas or not win:
            return
        try:
            if self.startup_splash_status_id is not None:
                canvas.itemconfigure(self.startup_splash_status_id, text=text)
            win.update_idletasks()
            win.update()
        except tk.TclError:
            pass

    def _close_startup_splash(self) -> None:
        win = self.startup_splash
        self.startup_splash = None
        self.startup_splash_canvas = None
        self.startup_splash_status_id = None
        self.startup_splash_photo = None
        if win:
            try:
                if win.winfo_exists():
                    win.destroy()
            except tk.TclError:
                pass

    def _load_candidate_names(self) -> dict[str, str]:
        saved = self.config.get("candidate_names")
        names: dict[str, str] = {}
        if isinstance(saved, dict):
            names.update({str(key): str(value) for key, value in saved.items() if value})
        for candidate in CANDIDATE_CATS:
            candidate_id = str(candidate["id"])
            if candidate_id not in names:
                names[candidate_id] = self._default_candidate_name(candidate_id)
        return names

    def _normalize_language(self, language: str) -> str:
        language = language.lower().split("-")[0].split("_")[0]
        return language if language in LANGUAGES else "zh"

    def _choose_ui_font(self) -> str:
        available = set(tkfont.families(self.root))
        preferred = {
            "zh": ("Noto Sans CJK SC", "Source Han Sans SC", "思源黑体", "Microsoft YaHei UI", "Microsoft YaHei", "DengXian", "Segoe UI"),
            "en": ("Noto Sans", "Noto Sans CJK SC", "Source Han Sans SC", "Segoe UI Variable Text", "Segoe UI", "Tahoma"),
            "ja": ("Noto Sans CJK JP", "Source Han Sans JP", "Yu Gothic UI", "Meiryo UI", "Yu Gothic", "Meiryo", "Segoe UI"),
        }
        for family in preferred.get(self.language, preferred["zh"]):
            if family in available:
                return family
        return "TkDefaultFont"

    def _font(self, size: int, weight: str = "normal") -> tuple[str, int, str]:
        return (self.ui_font, size, weight)

    def _t(self, key: str) -> str:
        return I18N.get(self.language, I18N["zh"]).get(key, I18N["zh"].get(key, key))

    def _default_candidate_name(self, candidate_id: str) -> str:
        for candidate in CANDIDATE_CATS:
            if candidate["id"] == candidate_id:
                names = candidate.get("names", {})
                if isinstance(names, dict):
                    return str(names.get(self.language) or names.get("zh") or candidate_id)
        return candidate_id

    def _candidate_display_name(self, candidate_id: str) -> str:
        return self.candidate_names.get(candidate_id) or self._default_candidate_name(candidate_id)

    def _candidate_palette(self, candidate_id: str) -> Palette:
        for candidate in CANDIDATE_CATS:
            if candidate["id"] == candidate_id:
                data = candidate["palette"]
                return Palette(
                    fur=tuple(data["fur"]),
                    shadow=tuple(data["shadow"]),
                    highlight=tuple(data["highlight"]),
                    pattern=tuple(data["pattern"]),
                    cream=tuple(data["cream"]),
                    nose=tuple(data["nose"]),
                    inner_ear=tuple(data["inner_ear"]),
                    eye=tuple(data["eye"]),
                    eye_light=tuple(data["eye_light"]),
                    collar=tuple(data["collar"]) if data.get("collar") else None,
                    patches=tuple(tuple(color) for color in data.get("patches", ())),
                    white_ratio=float(data["white_ratio"]),
                    tabby_strength=float(data["tabby_strength"]),
                )
        return PixelCatGenerator(asset_dir())._default_palette()

    def _set_language(self, language: str) -> None:
        self.language = self._normalize_language(language)
        self.ui_font = self._choose_ui_font()
        self._save_config()
        self._show_control_panel()

    def _display_size(self) -> int:
        return DISPLAY_SIZES[clamp(self.scale, 0, len(DISPLAY_SIZES) - 1)]

    def _ensure_meow_sound(self) -> Path:
        path = app_data_dir() / "mavis_cat_meow_soft_whine_01.mp3"
        if path.exists():
            return path
        app_data_dir().mkdir(parents=True, exist_ok=True)
        bundled = bundled_asset("assets/sounds/mavis_meow.mp3")
        if bundled.exists():
            shutil.copy2(bundled, path)
            return path
        try:
            urllib.request.urlretrieve(MAVIS_MEOW_URL, path)
            return path
        except Exception:
            path = app_data_dir() / "tiny_meow.wav"
            if path.exists():
                return path
        sample_rate = 22050
        duration = 0.46
        total = int(sample_rate * duration)
        frames = bytearray()
        phase = 0.0
        for index in range(total):
            t = index / sample_rate
            progress = t / duration
            freq = 1120 - 330 * progress + 70 * math.sin(progress * math.pi * 3)
            phase += 2 * math.pi * freq / sample_rate
            attack = min(1.0, progress / 0.08)
            release = min(1.0, (1.0 - progress) / 0.16)
            envelope = max(0.0, min(attack, release)) ** 1.6
            vibrato = 1 + 0.055 * math.sin(2 * math.pi * 24 * t)
            sample = (
                math.sin(phase * vibrato) * 0.58
                + math.sin(phase * 2.01) * 0.20
                + math.sin(phase * 3.04) * 0.08
            )
            sample += math.sin(2 * math.pi * (1760 - 850 * progress) * t) * 0.08
            value = int(clamp(round(sample * envelope * 24500), -32767, 32767))
            frames.extend(struct.pack("<h", value))
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(bytes(frames))
        return path

    def _ensure_candidate_packs(self) -> None:
        total = len(CANDIDATE_CATS)
        for index, candidate in enumerate(CANDIDATE_CATS, start=1):
            self._update_startup_splash(f"正在准备候选猫 {index}/{total}...")
            self._ensure_candidate_pack(str(candidate["id"]), validate=True)
        self._update_startup_splash("正在唤醒小猫...")

    def _ensure_candidate_pack(self, candidate_id: str, validate: bool = True) -> None:
        pack_dir = candidate_pack_dir(candidate_id)
        bundled = bundled_candidate_pack_dir(candidate_id)
        if not bundled.exists():
            return
        manifest = pack_dir / "manifest.json"
        needs_copy = True
        if manifest.exists():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                needs_copy = not (
                    data.get("source") == "candidate_ai_builtin"
                    and data.get("candidate_id") == candidate_id
                    and data.get("candidate_version") == CANDIDATE_VERSION
                    and data.get("repair_version") == AI_REPAIR_VERSION
                )
            except Exception:
                needs_copy = True
        if needs_copy:
            if pack_dir.exists():
                shutil.rmtree(pack_dir)
            shutil.copytree(bundled, pack_dir)
        if not validate:
            return
        try:
            PixelCatGenerator(pack_dir).validate_and_repair_pack(strict=True)
        except Exception:
            if pack_dir.exists():
                shutil.rmtree(pack_dir)
            shutil.copytree(bundled, pack_dir)
            PixelCatGenerator(pack_dir).validate_and_repair_pack(strict=True)

    def _candidate_pack_source(self, candidate_id: str) -> Path | None:
        local = candidate_pack_dir(candidate_id)
        if (local / "manifest.json").exists():
            return local
        bundled = bundled_candidate_pack_dir(candidate_id)
        if (bundled / "manifest.json").exists():
            return bundled
        return None

    def _ensure_pack(self) -> None:
        self._ensure_candidate_packs()
        manifest = asset_dir() / "manifest.json"
        if manifest.exists():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                if data.get("size") == SPRITE_SIZE and data.get("source") == "ai_sprite_sheet":
                    if int(data.get("repair_version", 0)) < AI_REPAIR_VERSION:
                        PixelCatGenerator(asset_dir()).repair_existing_ai_pack()
                    PixelCatGenerator(asset_dir()).validate_and_repair_pack(strict=True)
                    self.active_pack_validated = True
                    return
                if data.get("size") == SPRITE_SIZE and data.get("version") == PACK_VERSION:
                    PixelCatGenerator(asset_dir()).validate_and_repair_pack(strict=True)
                    self.active_pack_validated = True
                    return
            except Exception:
                pass
        active_candidate_id = str(self.config.get("active_candidate_id") or "black")
        self._ensure_candidate_pack(active_candidate_id, validate=True)
        if not (candidate_pack_dir(active_candidate_id) / "manifest.json").exists():
            active_candidate_id = "black"
            self._ensure_candidate_pack(active_candidate_id, validate=True)
        if not (candidate_pack_dir("black") / "manifest.json").exists():
            raise RuntimeError("Built-in AI candidate 'black' is missing or failed validation.")
        self._activate_candidate_pack(active_candidate_id, reload_sprites=False)

    def _replace_active_pack(self, source: Path) -> None:
        target = asset_dir()
        self.active_pack_validated = False
        if target.exists():
            for path in target.iterdir():
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
        target.mkdir(parents=True, exist_ok=True)
        for path in source.iterdir():
            destination = target / path.name
            if path.is_dir():
                shutil.copytree(path, destination)
            else:
                shutil.copy2(path, destination)

    def _activate_candidate_pack(self, candidate_id: str, reload_sprites: bool = True) -> None:
        self._ensure_candidate_pack(candidate_id, validate=True)
        source = candidate_pack_dir(candidate_id)
        self._replace_active_pack(source)
        self.config["active_candidate_id"] = candidate_id
        self.config["active_cat_kind"] = "candidate"
        self._save_config()
        PixelCatGenerator(asset_dir()).validate_and_repair_pack(strict=True)
        self.active_pack_validated = True
        if reload_sprites:
            self._load_sprites()
            self.action = "look"
            self.frame_index = 0

    def ask_for_images(self, initial: bool = False) -> list[str]:
        title = "选择 1-5 张猫咪照片" if initial else "重新选择猫咪照片"
        paths = filedialog.askopenfilenames(
            title=title,
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.webp *.bmp"), ("所有文件", "*.*")],
        )
        selected = list(paths)[:5]
        if not selected and initial:
            messagebox.showinfo("DeskCat", "没有选择照片，将先使用默认像素猫。之后可右键小猫更换。")
        return selected

    def _load_sprites(self) -> None:
        if not self.active_pack_validated:
            PixelCatGenerator(asset_dir()).validate_and_repair_pack(strict=True)
            self.active_pack_validated = True
        self.photos.clear()
        size = self._display_size()
        for action in ACTION_ORDER:
            right_frames = []
            left_frames = []
            for path in sorted((asset_dir() / action).glob("*.png")):
                image = Image.open(path).convert("RGBA")
                image = image.resize((size, size), Image.Resampling.NEAREST)
                right_frames.append(ImageTk.PhotoImage(image))
                left_frames.append(ImageTk.PhotoImage(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)))
            if right_frames:
                self.photos[action] = {"right": right_frames, "left": left_frames}

    def _place_initial(self) -> None:
        width = self.root.winfo_screenwidth()
        height = self.root.winfo_screenheight()
        size = self._display_size()
        x = width - size - 80
        y = height - size - 80
        self.root.geometry(f"{size}x{size}+{x}+{y}")

    def _schedule_next_action(self) -> None:
        if not self.paused and self.action not in {"meow", "walkaway", "hide"}:
            self.action = random.choices(
                ["idle", "sleep", "eat", "drink", "groom", "stretch", "run", "chase", "hide"],
                weights=[23, 16, 10, 9, 12, 10, 14, 6, 2],
            )[0]
            if self.action == "hide":
                self._start_hide_and_seek()
                return
            self.frame_index = 0
            self.direction = random.choice([-1, 1])
        self.root.after(random.randint(3500, 9000), self._schedule_next_action)

    def _tick(self) -> None:
        if not self.paused and not self.hidden_target:
            action_key = "run" if self.action == "walkaway" else self.action
            side = "left" if self.direction < 0 else "right"
            action_pack = self.photos.get(action_key) or self.photos.get("idle") or {}
            frames = action_pack.get(side) or action_pack.get("right") or []
            if frames:
                self.canvas.itemconfigure(self.sprite_id, image=frames[self.frame_index % len(frames)])
                self.frame_index += 1
                if self.action == "meow" and self.frame_index >= len(frames):
                    self.action = "walkaway"
                    self.frame_index = 0
                    self.walkaway_steps = random.randint(18, 32)
                    self.direction = -1 if self.root.winfo_x() > self.root.winfo_screenwidth() // 2 else 1
            if self.action == "run":
                self._move(14 * self.direction, random.choice([-2, 0, 2]))
            elif self.action == "chase":
                self._chase_pointer()
            elif self.action == "walkaway":
                self._move(10 * self.direction, random.choice([-1, 0, 1]))
                self.walkaway_steps -= 1
                if self.walkaway_steps <= 0:
                    self.action = "idle"
                    self.frame_index = 0
        self.root.after(150 if self.action in {"run", "chase", "walkaway"} else 310, self._tick)

    def _move(self, dx: int, dy: int) -> None:
        size = self._display_size()
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        max_x = self.root.winfo_screenwidth() - size
        max_y = self.root.winfo_screenheight() - size
        if x < 0 or x > max_x:
            self.direction *= -1
            x = clamp(x, 0, max_x)
        y = clamp(y, 0, max_y)
        self.root.geometry(f"{size}x{size}+{x}+{y}")

    def _chase_pointer(self) -> None:
        size = self._display_size()
        center_x = self.root.winfo_x() + size // 2
        center_y = self.root.winfo_y() + size // 2
        pointer_x = self.root.winfo_pointerx()
        pointer_y = self.root.winfo_pointery()
        if pointer_x != center_x:
            self.direction = 1 if pointer_x > center_x else -1
        dx = clamp(pointer_x - center_x, -14, 14)
        dy = clamp(pointer_y - center_y, -14, 14)
        if abs(pointer_x - center_x) < 34 and abs(pointer_y - center_y) < 34:
            self.action = "look"
            self.frame_index = 0
            return
        self._move(dx, dy)

    def _start_hide_and_seek(self) -> None:
        cells = self._desktop_icon_cells()
        x, y, w, h = random.choice(cells)
        size = self._display_size()
        self.hidden_target = (x, y, w, h)
        self.action = "hide"
        self.frame_index = 0
        self.root.geometry(f"{size}x{size}+{x + max(0, (w - size) // 2)}+{y + max(0, h - size)}")
        self.root.withdraw()

    def _desktop_icon_cells(self) -> list[tuple[int, int, int, int]]:
        desktop_paths = [Path.home() / "Desktop", Path(os.environ.get("PUBLIC", "C:/Users/Public")) / "Desktop"]
        count = 0
        for path in desktop_paths:
            if path.exists():
                count += len([item for item in path.iterdir() if not item.name.startswith(".")])
        count = max(1, min(count, 60))
        width = self.root.winfo_screenwidth()
        height = self.root.winfo_screenheight()
        cell_w, cell_h = 96, 92
        cols = max(1, width // cell_w)
        cells = []
        for index in range(count):
            col = index // max(1, height // cell_h)
            row = index % max(1, height // cell_h)
            x = 8 + col * cell_w
            y = 8 + row * cell_h
            if x + cell_w < width and y + cell_h < height:
                cells.append((x, y, cell_w, cell_h))
        return cells or [(24, 24, cell_w, cell_h)]

    def _poll_hide_click(self) -> None:
        if self.hidden_target:
            pressed = bool(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000)
            if pressed and not self.mouse_was_down:
                point = ctypes.wintypes.POINT()
                ctypes.windll.user32.GetCursorPos(ctypes.byref(point))
                x, y, w, h = self.hidden_target
                if x <= point.x <= x + w and y <= point.y <= y + h:
                    self._reveal_from_hide()
            self.mouse_was_down = pressed
        self.root.after(90, self._poll_hide_click)

    def _reveal_from_hide(self) -> None:
        if not self.hidden_target:
            return
        x, y, w, h = self.hidden_target
        size = self._display_size()
        self.hidden_target = None
        self.root.deiconify()
        self.root.attributes("-topmost", True)
        self.root.geometry(f"{size}x{size}+{x + max(0, (w - size) // 2)}+{y + max(0, h - size)}")
        self.action = "meow"
        self.frame_index = 0
        self._play_meow()

    def _schedule_gift(self) -> None:
        self.root.after(random.randint(75_000, 210_000), self._maybe_give_gift)

    def _maybe_give_gift(self) -> None:
        if not self.paused and not self.hidden_target and random.random() < 0.55:
            self._show_gift(random.choice(GIFT_TYPES))
        self._schedule_gift()

    def _show_gift(self, gift: str | None = None) -> None:
        if gift is None:
            gift = random.choice(GIFT_TYPES)
        if self.gift_window and self.gift_window.winfo_exists():
            self.gift_window.destroy()
        image = self._gift_image(gift).resize((44, 44), Image.Resampling.NEAREST)
        self.gift_photo = ImageTk.PhotoImage(image)
        win = tk.Toplevel(self.root)
        self.gift_window = win
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=TRANSPARENT)
        try:
            win.attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            pass
        label = tk.Label(win, image=self.gift_photo, bg=TRANSPARENT, bd=0)
        label.pack()
        x = clamp(self.root.winfo_x() + self._display_size() // 2, 0, self.root.winfo_screenwidth() - 50)
        y = clamp(self.root.winfo_y() - 40, 0, self.root.winfo_screenheight() - 50)
        win.geometry(f"50x50+{x}+{y}")
        win.after(7000, win.destroy)

    def _gift_image(self, gift: str) -> Image.Image:
        img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        dark = (80, 48, 38)
        if gift == "feather":
            draw.line((7, 27, 25, 5), fill=dark + (255,), width=3)
            draw.polygon([(9, 23), (10, 9), (21, 3), (24, 8), (18, 22)], fill=(230, 239, 243, 255), outline=(50, 82, 140, 255))
            draw.line((11, 21, 20, 8), fill=(84, 138, 202, 255), width=2)
        elif gift == "fish":
            draw.ellipse((7, 10, 24, 22), fill=(107, 169, 159, 255), outline=dark + (255,), width=2)
            draw.polygon([(7, 16), (2, 10), (2, 22)], fill=(83, 139, 158, 255), outline=dark + (255,))
            draw.rectangle((20, 13, 22, 15), fill=(30, 20, 18, 255))
        elif gift == "twig":
            draw.line((7, 25, 23, 7), fill=(124, 70, 31, 255), width=5)
            draw.line((14, 17, 24, 18), fill=(124, 70, 31, 255), width=3)
            draw.line((18, 12, 24, 5), fill=(38, 128, 42, 255), width=4)
        elif gift == "leaf":
            draw.polygon([(5, 21), (15, 7), (28, 6), (24, 20), (12, 27)], fill=(74, 167, 42, 255), outline=(30, 91, 30, 255))
            draw.line((8, 22, 24, 9), fill=(44, 113, 28, 255), width=2)
        elif gift == "bell":
            draw.ellipse((12, 3, 20, 10), fill=(255, 215, 42, 255), outline=dark + (255,), width=2)
            draw.pieslice((7, 7, 25, 28), 180, 360, fill=(238, 171, 29, 255), outline=dark + (255,), width=2)
            draw.rectangle((9, 19, 23, 25), fill=(255, 205, 38, 255), outline=dark + (255,))
        else:
            draw.pieslice((5, 8, 27, 30), 180, 360, fill=(244, 188, 202, 255), outline=(102, 58, 88, 255), width=2)
            for x in (10, 16, 22):
                draw.line((16, 19, x, 9), fill=(255, 235, 216, 255), width=2)
        return img

    def on_click(self, _event: tk.Event) -> None:
        if self.paused:
            return
        self.action = "meow"
        self.frame_index = 0
        self._play_meow()

    def _play_meow(self) -> None:
        sound = str(self.meow_sound)
        if sound.lower().endswith(".mp3"):
            alias = f"deskcat_meow_{random.randint(1000, 9999)}"
            winmm = ctypes.windll.winmm
            winmm.mciSendStringW(f'open "{sound}" type mpegvideo alias {alias}', None, 0, None)
            winmm.mciSendStringW(f"play {alias}", None, 0, None)
            self.root.after(2200, lambda: winmm.mciSendStringW(f"close {alias}", None, 0, None))
            return
        try:
            winsound.PlaySound(sound, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except RuntimeError:
            pass

    def show_menu(self, event: tk.Event) -> None:
        self._show_control_panel()

    def show_more_actions_menu(self) -> None:
        self._show_control_panel()

    def show_focus_menu(self) -> None:
        self._show_control_panel()

    def show_settings_menu(self) -> None:
        self._show_control_panel()

    def show_main_menu_at_pointer(self) -> None:
        self._show_control_panel()

    def _show_control_panel(self) -> None:
        self._close_menu()
        menu = tk.Toplevel(self.root)
        self.menu_window = menu
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)
        menu.configure(bg="#efe3c1")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = max(860, min(1040, screen_w - 48))
        height = max(590, min(700, screen_h - 48))
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        menu.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")

        outer = tk.Frame(menu, bg="#efe3c1", padx=18, pady=18)
        outer.pack(fill="both", expand=True)
        shell = tk.Frame(outer, bg="#fffaf0", highlightthickness=1, highlightbackground="#cdbf9c")
        shell.pack(fill="both", expand=True)
        shell.grid_columnconfigure(0, minsize=250)
        shell.grid_columnconfigure(1, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(shell, bg="#fffaf0", padx=26, pady=24)
        sidebar.grid(row=0, column=0, sticky="nsew")
        tk.Label(sidebar, text="DeskCat", bg="#fffaf0", fg="#151515", font=self._font(20, "bold"), anchor="w").pack(fill="x")
        tk.Label(sidebar, text=self._t("subtitle"), bg="#fffaf0", fg="#5f574a", font=self._font(11), anchor="w", pady=4).pack(fill="x")
        tk.Frame(sidebar, bg="#cdbf9c", height=1).pack(fill="x", pady=22)
        tk.Label(sidebar, text=self._t("current_action"), bg="#fffaf0", fg="#5f574a", font=self._font(9, "bold"), anchor="w").pack(fill="x")
        tk.Label(
            sidebar,
            text=self._action_label(self.action),
            bg="#fffaf0",
            fg="#151515",
            font=self._font(18, "bold"),
            anchor="w",
            pady=6,
        ).pack(fill="x")
        pause_text = self._t("paused") if self.paused else self._t("active")
        tk.Label(sidebar, text=pause_text, bg="#fffaf0", fg="#5f574a", font=self._font(11), anchor="w").pack(fill="x")
        tk.Frame(sidebar, bg="#cdbf9c", height=1).pack(fill="x", pady=18)
        tk.Label(sidebar, text=self._t("language"), bg="#fffaf0", fg="#5f574a", font=self._font(9, "bold"), anchor="w").pack(fill="x", pady=(0, 7))
        language_row = tk.Frame(sidebar, bg="#fffaf0")
        language_row.pack(fill="x")
        for code, label in (("zh", "中"), ("en", "EN"), ("ja", "日")):
            button = self._control_button(language_row, label, lambda c=code: self._set_language(c), compact=True, selected=self.language == code)
            button.pack(side="left", fill="x", expand=True, padx=(0, 5 if code != "ja" else 0))
        tk.Frame(sidebar, bg="#fffaf0").pack(fill="both", expand=True)
        self._close_button(sidebar, self._t("close_panel")).pack(fill="x")

        main = tk.Frame(shell, bg="#fffaf0", padx=8, pady=18)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        self._control_section(
            main,
            self._t("actions"),
            (
                (self._t("idle"), lambda: self.choose_action("idle")),
                (self._t("sleep"), lambda: self.choose_action("sleep")),
                (self._t("eat"), lambda: self.choose_action("eat")),
                (self._t("drink"), lambda: self.choose_action("drink")),
                (self._t("groom"), lambda: self.choose_action("groom")),
                (self._t("stretch"), lambda: self.choose_action("stretch")),
                (self._t("run"), lambda: self.choose_action("run")),
                (self._t("chase"), lambda: self.choose_action("chase")),
            ),
            0,
            0,
        )
        self._control_section(
            main,
            self._t("interaction"),
            (
                (self._t("hide"), lambda: self.choose_action("hide")),
                (self._t("meow"), self.meow_now),
                (self._t("candidate_cats"), self.show_candidate_panel),
                (self._t("ai_refine"), self.refine_cat_with_ai),
                (self._t("change_cat"), self.change_cat),
            ),
            0,
            1,
        )
        self._control_section(
            main,
            self._t("focus"),
            (
                (self._t("start_focus"), self.start_pomodoro),
                (self._t("stop_focus"), self.stop_pomodoro),
                (self._t("gift"), self._show_gift),
            ),
            1,
            0,
        )
        self._control_section(
            main,
            self._t("settings"),
            (
                (self._t("smaller"), lambda: self.resize_cat(-1)),
                (self._t("bigger"), lambda: self.resize_cat(1)),
                (self._t("pause_resume"), self.toggle_pause),
                (self._t("exit"), self.quit),
            ),
            1,
            1,
        )
        menu.bind("<Escape>", lambda _event: self._close_menu())
        menu.focus_force()

    def _control_section(self, parent: tk.Frame, title: str, items: tuple[tuple[str, object], ...], row: int, column: int) -> None:
        section = tk.Frame(parent, bg="#f3efe6", highlightthickness=1, highlightbackground="#cdbf9c", padx=14, pady=12)
        section.grid(row=row, column=column, sticky="nsew", padx=8, pady=8)
        section.grid_columnconfigure(0, weight=1)
        section.grid_columnconfigure(1, weight=1)
        tk.Label(section, text=title, bg="#f3efe6", fg="#4f483d", font=self._font(10, "bold"), anchor="w").grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, 9)
        )
        for index, (label, command) in enumerate(items):
            button = self._control_button(section, label, command, compact=True, danger=(label == self._t("exit")))
            button.grid(row=1 + index // 2, column=index % 2, sticky="ew", padx=3, pady=3)

    def _control_button(self, parent: tk.Frame, text: str, command, compact: bool = False, danger: bool = False, selected: bool = False) -> tk.Label:
        normal_bg = "#1f1f1f" if danger else ("#eadfc8" if selected else "#fffaf0")
        hover_bg = "#4a2522" if danger else "#e1d2b5"
        fg = "#fffaf0" if danger else "#171717"
        label = tk.Label(
            parent,
            text=text,
            bg=normal_bg,
            fg=fg,
            font=self._font(10 if compact else 11, "bold" if danger or selected else "normal"),
            anchor="center",
            padx=10,
            pady=8 if compact else 11,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground="#cdbf9c",
        )
        label.bind("<Enter>", lambda _event: label.configure(bg=hover_bg))
        label.bind("<Leave>", lambda _event: label.configure(bg=normal_bg))
        label.bind("<Button-1>", lambda _event: self._run_menu_command(command))
        return label

    def _close_button(self, parent: tk.Frame, text: str) -> tk.Label:
        return self._control_button(parent, text, self._close_menu)

    def _action_label(self, action: str) -> str:
        return self._t(action)

    def _run_menu_command(self, command) -> None:
        if getattr(command, "__name__", "") == "_close_menu":
            self._close_menu()
            return
        self._close_menu()
        command()

    def meow_now(self) -> None:
        self.action = "meow"
        self.frame_index = 0
        self._play_meow()

    def _close_menu(self) -> None:
        if self.menu_mousewheel_bound:
            try:
                self.root.unbind_all("<MouseWheel>")
            except tk.TclError:
                pass
            self.menu_mousewheel_bound = False
        self.menu_mousewheel_widget = None
        window = self.menu_window
        self.menu_window = None
        if window:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tk.TclError:
                pass
        self.just_closed_menu = True
        try:
            self.root.after(250, self._clear_just_closed_menu)
        except tk.TclError:
            self.just_closed_menu = False

    def _clear_just_closed_menu(self) -> None:
        self.just_closed_menu = False

    def on_escape(self, _event: tk.Event | None = None) -> None:
        if self.menu_window:
            try:
                if self.menu_window.winfo_exists():
                    self._close_menu()
                    return
            except tk.TclError:
                self.menu_window = None
                return
        if self.just_closed_menu:
            return
        self.quit()

    def choose_action(self, action: str) -> None:
        if action == "hide":
            self._start_hide_and_seek()
            return
        if self.hidden_target:
            self.hidden_target = None
            self.root.deiconify()
        self.action = action
        self.frame_index = 0
        self.walkaway_steps = 0
        if action == "run":
            self.direction = random.choice([-1, 1])

    def show_candidate_panel(self) -> None:
        self._close_menu()
        win = tk.Toplevel(self.root)
        self.menu_window = win
        self.candidate_photos.clear()
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg="#efe3c1")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = max(520, min(980, screen_w - 40))
        height = max(440, min(760, screen_h - 40))
        win.geometry(f"{width}x{height}+{(screen_w - width) // 2}+{(screen_h - height) // 2}")

        shell = tk.Frame(win, bg="#fffaf0", highlightthickness=1, highlightbackground="#cdbf9c", padx=22, pady=20)
        shell.pack(fill="both", expand=True, padx=18, pady=18)
        header = tk.Frame(shell, bg="#fffaf0")
        header.pack(fill="x", pady=(0, 14))
        tk.Label(header, text=self._t("candidate_title"), bg="#fffaf0", fg="#151515", font=self._font(19, "bold"), anchor="w").pack(side="left")
        self._close_button(header, self._t("close_panel")).pack(side="right")

        canvas = tk.Canvas(shell, bg="#fffaf0", highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(shell, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        grid = tk.Frame(canvas, bg="#fffaf0")
        canvas_window = canvas.create_window((0, 0), window=grid, anchor="nw")
        grid.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(canvas_window, width=event.width))
        self.menu_mousewheel_widget = canvas
        canvas.bind_all("<MouseWheel>", self._on_menu_mousewheel)
        self.menu_mousewheel_bound = True
        for column in range(3):
            grid.grid_columnconfigure(column, weight=1)
        for index, candidate in enumerate(CANDIDATE_CATS):
            candidate_id = str(candidate["id"])
            if not self._candidate_pack_source(candidate_id):
                continue
            card = tk.Frame(grid, bg="#f3efe6", highlightthickness=1, highlightbackground="#cdbf9c", padx=10, pady=9)
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=7, pady=7)
            thumb = self._candidate_thumbnail(candidate_id)
            photo = ImageTk.PhotoImage(thumb)
            self.candidate_photos.append(photo)
            tk.Label(card, image=photo, bg="#f3efe6").pack()
            tk.Label(card, text=self._candidate_display_name(candidate_id), bg="#f3efe6", fg="#151515", font=self._font(11, "bold")).pack(fill="x", pady=(5, 6))
            row = tk.Frame(card, bg="#f3efe6")
            row.pack(fill="x")
            self._control_button(row, self._t("select"), lambda cid=candidate_id: self._select_candidate(cid), compact=True).pack(side="left", fill="x", expand=True, padx=(0, 4))
            self._control_button(row, self._t("rename"), lambda cid=candidate_id: self._rename_candidate(cid), compact=True).pack(side="left", fill="x", expand=True)
        win.bind("<Escape>", lambda _event: self._close_menu())
        win.focus_force()

    def _on_menu_mousewheel(self, event: tk.Event) -> None:
        widget = self.menu_mousewheel_widget
        if not widget or not self.menu_window:
            return
        try:
            if not widget.winfo_exists():
                return
            delta = -1 * int(event.delta / 120)
            if delta:
                widget.yview_scroll(delta, "units")
        except tk.TclError:
            self.menu_mousewheel_widget = None

    def _candidate_thumbnail(self, candidate_id: str) -> Image.Image:
        source = self._candidate_pack_source(candidate_id)
        path = (source / "idle" / "00.png") if source else Path()
        if path.exists():
            image = Image.open(path).convert("RGBA")
        else:
            image = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            draw.rounded_rectangle((30, 24, 98, 104), radius=8, fill=(255, 250, 240, 255), outline=(205, 191, 156, 255), width=2)
            draw.text((56, 55), "?", fill=(31, 31, 31, 255))
        return image.resize((96, 96), Image.Resampling.NEAREST)

    def _select_candidate(self, candidate_id: str) -> None:
        self._activate_candidate_pack(candidate_id)
        self._close_menu()

    def _rename_candidate(self, candidate_id: str) -> None:
        name = simpledialog.askstring(self._t("rename"), self._candidate_display_name(candidate_id), initialvalue=self._candidate_display_name(candidate_id))
        if not name:
            return
        self.candidate_names[candidate_id] = name.strip()
        self._save_config()
        self.show_candidate_panel()

    def _generate_candidate_pack(self, candidate_id: str) -> None:
        api_key = self._ask_api_key()
        if not api_key:
            return
        busy = self._show_busy("Generating AI pixel cat...")
        temp_dir = app_data_dir() / f"tmp_candidate_{candidate_id}"
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        temp_dir.mkdir(parents=True, exist_ok=True)
        try:
            sheet = self._generate_image_generation(api_key, self._candidate_prompt(candidate_id))
            generator = PixelCatGenerator(temp_dir)
            generator.build_from_sprite_sheet(sheet)
            generator.validate_and_repair_pack(strict=True)
            target = candidate_pack_dir(candidate_id)
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(temp_dir, target)
            data = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
            data.update({"source": "candidate", "candidate_id": candidate_id, "candidate_version": CANDIDATE_VERSION})
            (target / "manifest.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
            self._activate_candidate_pack(candidate_id)
            self.show_candidate_panel()
        except Exception as exc:
            messagebox.showerror("AI candidate failed", f"{exc}\n\nNo local fallback was used. Please regenerate.")
        finally:
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            if busy.winfo_exists():
                busy.destroy()

    def _candidate_prompt(self, candidate_id: str) -> str:
        descriptions = {
            "black": "a sleek solid black cat with golden eyes, cute but elegant",
            "orange": "an orange tabby cat with warm stripes and a pale chest",
            "tabby": "a brown gray tabby cat with round green eyes and clear dark stripes",
            "ragdoll": "a fluffy white and gray ragdoll cat with blue eyes",
            "british_gray": "a plush blue gray British shorthair cat with amber eyes",
            "abyssinian": "a slim cinnamon Abyssinian cat with large ears and golden eyes",
            "tuxedo": "a black and white tuxedo cat with a white chest and blue eyes",
            "siamese": "a cream Siamese cat with dark face paws and blue eyes",
            "maine": "a fluffy brown Maine coon cat with white chest, ear tufts and golden eyes",
        }
        cat = descriptions.get(candidate_id, "a cute cat")
        return (
            f"Create a transparent-background pixel art sprite sheet of {cat}. "
            "Use exactly 4 columns and 2 rows, eight separate complete full-body sprites, no text, no labels, no grid, transparent background. "
            "Every cell must contain exactly one complete cat with 20 percent empty transparent margin on all sides. "
            "No detached tails, no loose paws, no split body parts, no cropped ears, paws, tail, whiskers, or bowls. "
            "Same character and markings in every cell. Polished cozy farming RPG pixel art, crisp readable pixels, dark outline, limited palette. "
            "Top row: idle standing facing right; curled sleeping pose; eating from a bowl in front of mouth; drinking from water bowl in front of mouth. "
            "Bottom row: grooming paw; stretching; running facing right; looking toward viewer with mouth open meowing."
        )

    def _ask_api_key(self) -> str | None:
        api_key = os.environ.get("OFOX_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if api_key:
            return api_key
        return simpledialog.askstring("Ofox API Key", "Enter your Ofox API Key. It is used once and not saved.", show="*")

    def start_pomodoro(self) -> None:
        minutes = simpledialog.askinteger("Pomodoro", "Minutes", initialvalue=POMODORO_DEFAULT_MINUTES, minvalue=1, maxvalue=180)
        if not minutes:
            return
        self.stop_pomodoro()
        self.pomodoro_after_id = self.root.after(minutes * 60 * 1000, self._pomodoro_done)

    def stop_pomodoro(self) -> None:
        if self.pomodoro_after_id:
            try:
                self.root.after_cancel(self.pomodoro_after_id)
            except tk.TclError:
                pass
        self.pomodoro_after_id = None

    def _pomodoro_done(self) -> None:
        self.pomodoro_after_id = None
        self.root.deiconify()
        self.action = "meow"
        self.frame_index = 0
        self._play_meow()
        if random.random() < 0.7:
            self._show_gift(random.choice(GIFT_TYPES))
        messagebox.showinfo("Pomodoro", "Time to rest. Stand up, blink, and drink some water.")

    def change_cat(self) -> None:
        self._close_menu()
        files = self.ask_for_images()
        if not files:
            return
        PixelCatGenerator(asset_dir()).build_from_images(files)
        self._load_sprites()
        self.action = "look"
        self.frame_index = 0

    def refine_cat_with_ai(self) -> None:
        self._close_menu()
        files = self.ask_for_images()
        if not files:
            return
        allowed = messagebox.askyesno(
            "AI 精修猫咪",
            "AI 精修会把你选择的第一张猫咪照片上传到图像生成服务，用来生成高质量像素动作表。原图不会保存在本地应用目录。是否继续？",
        )
        if not allowed:
            return
        api_key = self._ask_api_key()
        if not api_key:
            return
        busy = self._show_busy("正在生成像素动作表...")
        temp_dir = app_data_dir() / "tmp_ai_refine_pack"
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        temp_dir.mkdir(parents=True, exist_ok=True)
        try:
            sheet = self._generate_ai_sprite_sheet(api_key, files[0])
            generator = PixelCatGenerator(temp_dir)
            generator.build_from_sprite_sheet(sheet)
            generator.validate_and_repair_pack(strict=True)
            self._replace_active_pack(temp_dir)
            self.config["active_cat_kind"] = "ai_refined"
            self.config.pop("active_candidate_id", None)
            self._save_config()
            self._load_sprites()
            self.action = "look"
            self.frame_index = 0
            messagebox.showinfo("AI 精修猫咪", "高质量像素素材已生成。")
        except Exception as exc:
            messagebox.showerror("AI 精修失败", f"{exc}\n\n已保留当前本地素材。")
        finally:
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            if busy.winfo_exists():
                busy.destroy()

    def _show_busy(self, text: str) -> tk.Toplevel:
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg="#f7f7f7")
        tk.Label(win, text=text, bg="#f7f7f7", fg="#222222", font=self._font(11), padx=22, pady=18).pack()
        x = self.root.winfo_x()
        y = self.root.winfo_y() - 62
        win.geometry(f"+{max(0, x)}+{max(0, y)}")
        win.update()
        return win

    def _generate_ai_sprite_sheet(self, api_key: str, image_path: str) -> Image.Image:
        source = Image.open(image_path).convert("RGBA")
        source.thumbnail((1536, 1536), Image.Resampling.LANCZOS)
        image_buffer = io.BytesIO()
        source.save(image_buffer, format="PNG")
        image_bytes = image_buffer.getvalue()
        mime = "image/png"
        prompt = (
            "Create a transparent-background pixel art sprite sheet from the reference cat photo. "
            "Use exactly 4 columns and 2 rows as eight separate icon-like sprites, no labels, no text, no grid lines, no background. "
            "Each cell must contain exactly one complete full-body cat sprite, centered with at least 20 percent empty transparent margin on every side. "
            "Do not crop ears, paws, tail, whiskers, bowls, or body. Do not let any sprite cross into another cell. "
            "Each cell must contain the same cat, preserving breed, coat colors, markings, eye color and collar if present. "
            "Style: polished cozy farming RPG pixel art, crisp pixels, readable silhouette, dark outline, limited palette, professional game sprite quality. "
            "Top row left to right: idle standing facing right; natural curled sleeping pose; eating from a bowl placed in front of the mouth; drinking from a water bowl placed in front of the mouth. "
            "Bottom row left to right: grooming paw; stretching; running facing right; looking toward viewer with mouth open meowing. "
            "Use a simple sprite-sheet composition: eight evenly spaced complete sprites, all fully visible."
        )
        try:
            return self._generate_image_edit(api_key, image_path, image_bytes, mime, prompt)
        except RuntimeError as edit_error:
            generation_prompt = (
                f"{prompt} The user provided a cat reference image, but this provider may not support image edits. "
                "If no reference image is available to the model, create a cute polished pixel cat sprite sheet with coherent markings."
            )
            try:
                return self._generate_image_generation(api_key, generation_prompt)
            except RuntimeError as generation_error:
                raise RuntimeError(f"AI refine failed. Edit endpoint: {edit_error}. Generation endpoint: {generation_error}") from generation_error

    def _generate_image_edit(self, api_key: str, image_path: str, image_bytes: bytes, mime: str, prompt: str) -> Image.Image:
        fields = {
            "model": AI_IMAGE_MODEL,
            "prompt": prompt,
            "size": "1024x1024",
        }
        boundary = "DeskCatBoundary7b3d5d8b"
        body = bytearray()
        for name, value in fields.items():
            body.extend(f"--{boundary}\r\n".encode())
            body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="image"; filename="{Path(image_path).name}"\r\n'.encode())
        body.extend(f"Content-Type: {mime}\r\n\r\n".encode())
        body.extend(image_bytes)
        body.extend(f"\r\n--{boundary}--\r\n".encode())

        request = urllib.request.Request(
            f"{AI_BASE_URL.rstrip('/')}/images/edits",
            data=bytes(body),
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"image edit returned error: {detail[:500]}") from exc
        return self._image_from_ai_payload(payload)

    def _generate_image_generation(self, api_key: str, prompt: str) -> Image.Image:
        payload = {
            "model": AI_IMAGE_MODEL,
            "prompt": prompt,
            "size": "1024x1024",
        }
        request = urllib.request.Request(
            f"{AI_BASE_URL.rstrip('/')}/images/generations",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"image generation returned error: {detail[:500]}") from exc
        return self._image_from_ai_payload(data)

    def _image_from_ai_payload(self, payload: dict) -> Image.Image:
        data = payload.get("data") or []
        if not data:
            raise RuntimeError("image API returned no data")
        first = data[0]
        if "b64_json" in first:
            raw = base64.b64decode(first["b64_json"])
            return Image.open(io.BytesIO(raw)).convert("RGBA")
        if "url" in first:
            with urllib.request.urlopen(first["url"], timeout=120) as response:
                raw = response.read()
            return Image.open(io.BytesIO(raw)).convert("RGBA")
        raise RuntimeError("image API returned neither b64_json nor url")

    def resize_cat(self, delta: int) -> None:
        self.scale = clamp(self.scale + delta, 0, len(DISPLAY_SIZES) - 1)
        size = self._display_size()
        self.canvas.config(width=size, height=size)
        self.canvas.coords(self.sprite_id, size // 2, size // 2)
        self._load_sprites()
        self.root.geometry(f"{size}x{size}+{self.root.winfo_x()}+{self.root.winfo_y()}")
        self._save_config()

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def quit(self) -> None:
        self._save_config()
        self.root.destroy()


def main() -> int:
    try:
        DeskCatApp().run()
        return 0
    except Exception as exc:
        messagebox.showerror("DeskCat", f"启动失败：{exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
