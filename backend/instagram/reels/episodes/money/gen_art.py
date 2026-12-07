"""Mia 4화 「$38」(돈 걱정) 장면 그림 — 로컬 Z-Image-Turbo q8, 세로. 시드 1·2 를 뽑아 고른다.

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...]

12월 둘째 주 — 밤 마트 계산대에서 카드가 거절됨 → 부엌 식탁의 청구서·계산기(밤) → WithGod 앱에 적음 →
다음 날 아침 햇빛 속 같은 식탁에서 「오늘 할 일」만 적음(S4: 밤 → 햇빛 전환점) → 쪽지 클로즈업 →
끝은 눈 덮인 건물 앞 계단에 앉아 집주인과 통화하며 말하는 Mia(M6 — 걷는 인물·정면·사물·창가와 다르게, 3회째 검토 제안).
앱 화면은 그리지 않는다(휴대폰 뒷면만 — 실제 앱 녹화를 끼운다). 안경이 두 개 나오는 실수를 본 프롬프트로 막는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import mia  # noqa: E402
from mia import MIA  # noqa: E402

KITCHEN = ("a tiny cozy city apartment kitchen with a small round wooden table, two mismatched chairs, a window with blinds, "
           "a green-striped mug, a small potted plant on the windowsill")
ONE = "She wears only one pair of glasses; there is only one pair of glasses in the whole picture."
BACK = "The back of the phone faces the viewer; the phone screen is not visible."
SHOTS = {
 "a_store": (f"Close-up of {MIA}, wearing a dark green winter coat over the hoodie, standing at a grocery store self-checkout at "
             f"night, holding a bank card next to a small card reader whose little screen glows red. Her cheeks are flushed with "
             f"embarrassment, eyes wide, biting her lower lip, frozen for a second. A small basket with bread, a milk carton and "
             f"a few apples in front of her. Harsh cold fluorescent store lights, blurred shoppers waiting in line behind her. "
             f"{ONE} Vertical composition, her face large and clearly visible in the upper middle of the frame."),
 "b_table": (f"Night in {KITCHEN}. {MIA} sits at the small table under one dim warm pendant lamp, elbows on the table, both hands "
             f"pushed into her hair, staring down at a messy pile of opened envelopes and paper bills, a pocket calculator and "
             f"a pen in front of her, a cold cup of tea. Tired, worried, overwhelmed expression. {ONE} Dark blue night outside "
             f"the window, the rest of the kitchen in shadow. Vertical composition, seen from slightly above, her upper body "
             f"and the table in the lower half of the frame."),
 "c_phone": (f"Close-up of {MIA} sitting at the small kitchen table at night, the pile of envelopes blurred in the foreground, "
             f"holding a smartphone close with both hands; {BACK} Its soft white glow lights her face and glasses. Quiet, "
             f"honest, a little vulnerable expression, as if typing something she has not said out loud. {ONE} Dark kitchen, "
             f"dim warm pendant lamp. Vertical composition, her face in the upper middle of the frame."),
 "d_morning": (f"Bright sunny winter morning in {KITCHEN}. Warm golden sunlight floods through the open blinds across the table. "
               f"{MIA} sits at the table writing a short list on a small notepad with a pen, a steaming mug beside her, the "
               f"envelopes now stacked neatly in one tidy pile at the edge of the table. Steady, determined, focused face, "
               f"lips pressed together, not smiling, like someone making a plan. {ONE} Light, fresh, hopeful mood, frost on the window glass. Vertical composition, medium shot, "
               f"her upper body and the table in the lower half of the frame."),
 "e_list": (f"Close-up still life seen from above of a small round wooden kitchen table in bright winter morning sunlight: "
            f"a small open notepad with three short lines of neat handwriting, a pen lying across it, a steaming green-striped "
            f"mug, and a neat stack of envelopes tied with a rubber band at the edge. A young woman's hand with the sleeve of "
            f"a mustard-yellow hoodie rests gently next to the notepad. Warm sunlight and soft long shadows across the wood, "
            f"calm, simple, hopeful mood. Vertical composition, the notepad in the middle of the frame."),
  "f_call": (f"Bright sunny winter late morning outside an old brick city apartment building with a thin layer of fresh snow. "
             f"{MIA}, wearing a dark green winter coat over the hoodie, sits on the front steps of the building with a small "
             f"folded note resting on her knee, holding a smartphone to her ear and talking, mouth open mid-sentence, eyebrows "
             f"slightly raised, earnest and brave. Three-quarter view of her face at eye level, medium shot. {ONE} Crisp clear "
             f"daylight, a little white breath in the cold air, everyday hopeful mood. Vertical composition, her upper body in "
             f"the middle of the frame, building door and snowy railings around her."),
}

if __name__ == '__main__':
    mia.generate(SHOTS, Path(sys.argv[1]), sys.argv[2:] or None)
