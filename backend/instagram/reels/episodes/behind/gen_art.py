"""Mia 3화 「Behind」(나만 뒤처진 것 같다) 장면 그림 — 로컬 Z-Image-Turbo q8, 세로. 시드 1·2 를 뽑아 고른다.

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...]

1화 Mia 의 방(mia.ROOM)으로 돌아온다 — 12월 첫 주 밤 11:48, 소파에서 SNS 를 넘기다 → 동틀 무렵 하나님께 말함(S4: 빛이 바뀌는 전환점) → 아침 햇살 속 창가의 작은 화분.
앱 화면은 그리지 않는다(휴대폰 뒷면만 — 실제 앱 녹화를 끼운다). 안경이 두 개 나오는 실수를 본 프롬프트로 막는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import mia  # noqa: E402
from mia import MIA  # noqa: E402

LIVING = ("a small cozy city apartment living room at night, a worn grey sofa with a rumpled blue blanket, a window with blinds "
          "and blurry city lights outside, a small potted plant on the windowsill, only one small warm floor lamp on in the corner")
ONE = "She wears only one pair of glasses; there is only one pair of glasses in the whole picture."
BACK = "The back of the phone faces the viewer; the phone screen is not visible."
SHOTS = {
 "a_couch": (f"Close-up of {MIA} curled up on the sofa in {LIVING}, holding a smartphone close; {BACK} The cold white glow of "
             f"the phone lights her face from below. Her eyes are glassy and tired, her mouth pulled into a small hurt frown, "
             f"the look of someone quietly comparing herself and feeling left behind. {ONE} Dark room, cool blue phone light. "
             f"Vertical composition, her face large and clearly visible in the middle of the frame."),
 "b_scroll": (f"{MIA} lies on her back on the sofa in {LIVING}, holding a smartphone up above her face with one hand, thumb "
              f"scrolling; {BACK} Her other arm is draped over her forehead, a heavy sigh, deflated expression. {ONE} "
              f"Dark room lit only by the phone glow and the corner lamp. Vertical composition, seen from slightly above, her "
              f"whole upper body in the lower half of the frame."),
 "c_phone": (f"Close-up of {MIA} sitting up on the sofa in {LIVING}, holding a smartphone close with both hands; {BACK} "
             f"Its soft white glow lights her face and glasses. Quiet, thoughtful, a little hopeful expression, as if about to "
             f"say something honest. {ONE} Vertical composition, her face in the upper middle of the frame."),
 "d_calm": (f"Early dawn in the same small city apartment living room. {MIA} sits on the grey sofa wrapped in the rumpled "
            f"blue blanket, knees pulled up, eyes closed, face relaxed, a slow calm exhale and a faint small smile; her "
            f"smartphone lies face-down on the cushion beside her. {ONE} The first pale golden light of sunrise is beginning "
            f"to glow through the window blinds behind her and falls softly across her face, the city outside turning from "
            f"blue to gold, peaceful hopeful mood. Vertical composition, medium shot."),
 "e_morning": (f"Bright winter morning in the same small city apartment. {MIA} stands by the sunny window holding a "
               f"green-striped mug in one hand, gently watering a small potted plant on the windowsill with a small "
               f"watering can, smiling softly at one fresh new green leaf. {ONE} Warm golden sunlight streams through the "
               f"open blinds, a short string of small warm fairy lights along the window frame, light and hopeful mood. "
               f"Vertical composition, her upper body and the plant in the lower half of the frame, sunny window above."),
}

if __name__ == '__main__':
    mia.generate(SHOTS, Path(sys.argv[1]), sys.argv[2:] or None)
