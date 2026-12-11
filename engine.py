from dataclasses import dataclass


@dataclass
class PrompterEngine:
    is_playing: bool = False
    speed: float = 30.0          # pixels por segundo
    font_size: int = 48
    margin_x: int = 120
    mirror_x: bool = False
    mirror_y: bool = False
    always_on_top: bool = False
    is_fullscreen: bool = False
    edit_mode: bool = False
    scroll_accumulator: float = 0.0

    def toggle_play(self) -> bool:
        if self.edit_mode:
            return self.is_playing
        self.is_playing = not self.is_playing
        return self.is_playing

    def set_speed(self, value: float) -> float:
        self.speed = max(5.0, min(180.0, float(value)))
        return self.speed

    def adjust_speed(self, delta: float) -> float:
        return self.set_speed(self.speed + delta)

    def change_font_size(self, delta: int) -> int:
        self.font_size = max(18, min(140, self.font_size + delta))
        return self.font_size

    def transform_text(self, text: str) -> str:
        lines = text.splitlines()
        if self.mirror_x:
            lines = [line[::-1] for line in lines]
        if self.mirror_y:
            lines = lines[::-1]
        return "\n".join(lines)

    def compute_scroll_step(self, dt_sec: float, total_height: float, current_top_frac: float) -> float | None:
        if not self.is_playing or self.edit_mode:
            return None
        self.scroll_accumulator += self.speed * dt_sec
        step_px = int(self.scroll_accumulator)
        if step_px <= 0:
            return None
        self.scroll_accumulator -= step_px
        safe_height = max(total_height, 1.0)
        return min(1.0, current_top_frac + (step_px / safe_height))
