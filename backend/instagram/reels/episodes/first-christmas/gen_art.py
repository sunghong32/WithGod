"""Mia 5화 「Her recipe」(그 사람 없는 첫 성탄) 장면 그림 — 로컬 Z-Image-Turbo, 세로. 시드 1·2 를 뽑아 고른다.

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...]

12월 — 밤 부엌에서 할머니 손글씨 레시피 카드를 찾음(눈물) → 반쯤 꾸민 트리 옆 바닥(밤) → 휴대폰에 적음 →
다음 날 아침 햇빛 속 반죽 그릇 앞에서 눈을 감고 하나님께 말함(S4: 밤 → 햇빛 전환점) → 엄마에게 전화 → 쿠키 쟁반과 카드 클로즈업 →
끝은 오후 햇빛 부엌 식탁에 나란히 앉아 정면으로 함께 웃는 Mia 와 엄마(M6 — 최근 4편의 두 손·문간·계단 통화·걸어옴과 다르게).
앱 화면은 그리지 않는다(휴대폰 뒷면만). 안경이 두 개 나오는 실수, 카드의 읽히는 글씨(가짜 글자)를 본 프롬프트로 막는다.
엄마는 Mia 와 같은 곱슬머리로 가족처럼 보이게, 파란 머릿수건·흰 옷 같은 성화 관습 색은 쓰지 않는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import mia  # noqa: E402
from mia import MIA, FAMILY  # noqa: E402

KITCHEN = ("a tiny cozy city apartment kitchen with a small round wooden table, two mismatched chairs, a window with blinds, "
           "a green-striped mug, a small potted plant on the windowsill")
ONE = "She wears only one pair of glasses; there is only one pair of glasses in the whole picture."
CARD = ("an old cream-colored index recipe card with faded looping handwriting in blue ink, the handwriting too small "
        "and blurry to read")
BACK = "The back of the phone faces the viewer; the phone screen is not visible."
MOM = (f"Mia's mother, a youthful warm woman in her early fifties {FAMILY}, shoulder-length coiled dark brown curly "
       "hair with only a few thin gray strands, smooth face, no wrinkles, no glasses, wearing a soft heather-gray cardigan")
# 12/17 사용자: 엄마가 너무 동양인처럼 보였다(피부색을 안 적음) → mia.FAMILY 로 Mia 와 같은 피부색. Mia 도 1화처럼 흑인으로 다시 뽑음(시드 5·6)
# 시드 1·2 의 엄마는 너무 나이 들어 보여 「돌아가신 할머니」로 읽힐 수 있었다 — 더 젊게 고쳐 시드 3·4 로 다시 뽑음(12/14)
SHOTS = {
 "a_recipe": (f"Close-up of {MIA} at night sitting at a small wooden kitchen table under one dim warm pendant lamp, an open "
              f"cardboard box of old kitchen things beside her. She holds {CARD} in both hands close to her chest level, looking "
              f"down at it, eyes glistening with tears about to fall, lips pressed together, eyebrows raised in sorrow. {ONE} "
              f"Dark kitchen around her, blue night outside the window. Vertical composition, her face large and clearly "
              f"visible in the upper middle of the frame."),
 "b_tree": (f"Night in a small cozy city apartment living room. A small half-decorated Christmas tree with warm tiny string "
            f"lights, an open box of old ornaments on the rug. {MIA} sits on the floor beside the tree hugging her knees, "
            f"holding a small handmade knitted red ornament in her hand, looking at it with a tired, sad, faraway expression. "
            f"The rug around her holds only the open ornament box and nothing else. The room is dark except for the warm glow of the tree lights. Vertical composition, seen from slightly "
            f"above, her whole sitting figure and the tree in the lower half of the frame."),
 "c_phone": (f"Close-up of {MIA} sitting on the living room floor at night next to a small Christmas tree with warm string "
             f"lights blurred in the background, holding a smartphone close with both hands; {BACK} Its soft white glow "
             f"lights her face and glasses. Quiet, honest, vulnerable expression, eyes wet, as if typing something she has "
             f"not said out loud. {ONE} Dark room. Vertical composition, her face in the upper middle of the frame."),
 "d_pray": (f"Bright sunny winter morning in {KITCHEN}. Warm golden sunlight floods through the open blinds across the table. "
            f"{MIA} sits at the table with both hands resting on the rim of a big ceramic mixing bowl of cookie dough, eyes "
            f"closed, head slightly bowed, quiet and honest, a tear line on her cheek, as if praying; {CARD} stands propped "
            f"against a glass jar of flour in front of her. The tabletop is clear: only the bowl, the card and the flour jar. "
            f"Light, fresh, hopeful mood, frost on the window glass. "
            f"Vertical composition, medium close shot, her face and the bowl in the middle of the frame."),
 "d_call": (f"Bright sunny winter morning in {KITCHEN}, warm golden sunlight. {MIA}, a little flour on her fingers and hoodie "
            f"sleeve, stands by the table holding a smartphone to her ear and talking, mouth open mid-sentence, eyes wet and "
            f"red but softening into a small brave smile; a mixing bowl and {CARD} on the table beside her. {ONE} "
            f"Three-quarter view of her face, medium close shot. Vertical composition, her face in the upper middle of the frame."),
 "e_cookies": (f"Close-up still life seen from slightly above of a small wooden kitchen table in bright winter afternoon "
               f"sunlight: a baking tray of freshly baked round golden sugar cookies, a few with red and green sprinkles, "
               f"next to {CARD} with a small grease spot on its corner, a dusting of flour on the wood and a wooden spoon. "
               f"No people, no hands. Warm sunlight and soft long shadows, calm, tender, hopeful mood. Vertical composition, "
               f"the cookies and the card in the middle of the frame."),
 "f_table": (f"Bright winter afternoon in {KITCHEN}, warm sunlight through the window. {MIA} and {MOM} sit side by side at "
             f"the small round wooden table facing the viewer, a plate of homemade sugar cookies and an old handwritten "
             f"recipe card on the table in front of them. Both are laughing together with wet, shining eyes, Mia's head "
             f"leaning toward her mother's shoulder, her mother holding a half-eaten cookie. {ONE} Eye-level medium shot, "
             f"both faces clearly visible from the front, warm, tender, hopeful mood. Vertical composition, the two women in "
             f"the middle of the frame. Mother and daughter have exactly the same warm medium-brown skin tone, "
             f"evenly lit by the soft window light."),
}

if __name__ == '__main__':
    # d_pray(식탁에 안경이 하나 더)·f_table(엄마가 너무 나이 들어 보임)은 프롬프트를 고치고 시드 3·4 로 다시 뽑았다(12/14)
    # 12/17 Mia 외모를 고정(mia.py)한 뒤 인물 장면을 시드 5·6 으로 다시 뽑았다 — 옛 _1~_4 와 파일이 겹치지 않게
    # 시드 5·6 에서 f_table 은 역광에 Mia 얼굴이 엄마보다 밝고, b_tree·d_pray 는 바닥·식탁에 안경이 하나 더 — 이 모델은 부정문을 무시해서
    # 「안경은 하나만」이라고 쓸수록 안경을 더 그린다. 두 장면은 안경 문장을 빼고 「여기엔 이것만」으로 고쳐 시드 7·8·9 로 다시
    retry = {'b_tree', 'd_pray', 'f_table'}
    names = sys.argv[2:]
    seeds = (7, 8, 9) if names and set(names) <= retry else (5, 6) if names else (1, 2)
    mia.generate(SHOTS, Path(sys.argv[1]), sys.argv[2:] or None, seeds=seeds)
