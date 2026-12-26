"""Mia 6화 「Dinner for one」(외로운 성탄) 장면 그림 — 로컬 Z-Image-Turbo, 세로. 시드 1·2 를 뽑아 고른다.

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...]

성탄 전야 밤 부엌에서 혼자 먹는 전자레인지 도시락 → 창가에서 길 건너 불 켜진 창들 → 소파에서 휴대폰 →
성탄 아침 햇빛 창턱에서 머그잔을 감싸고 위를 보며 소리 내어 말함(S4: 밤 → 햇빛 전환점) → 복도에서 교회 다녀와 혼자 문을 여는 맞은편 할머니 →
쿠키 접시를 들고 문을 두드리는 손 → 문을 활짝 열고 맞는 할머니와 접시를 든 Mia(금색 말씀) → 끝은 인물 없는 복도(M6 — 최근 4편의
걸어오는 목자·눈 풍경·식탁 정면 두 사람·맞잡은 손과 다르게 — 검토 1회째 M6: 문간 두 사람은 5화 끝과 같은 「Mia + 나이 든 여성이
웃음 + 쿠키」로 읽힘 → 금색까지만 문간, 끝은 인물 없는 장소 — 검토 2회째 M6: 햇빛 식탁·쿠키 정물(h_cups)도 5화 끝과 같은 소재라 h_doors 로, 정오 복도에 마주 보는 두 집 문이 다 열려 있음
(길 건너 「창마다 가족」을 되받고 끝 문장의 「문」이 화면에 있음)).
d_morning 은 5화(눈 감은 기도)와 겹치지 않게 창턱에 앉아 위를 보며 소리 내어 말함, e_hall 은 성탄 아침이라 장바구니 대신 교회 다녀온 코트 차림.
앱 화면은 그리지 않는다(휴대폰 뒷면만).
Mia 외모는 mia.MIA 만 쓴다(12/17). 리베라 할머니는 가족이 아니라 FAMILY 를 붙이지 않고, 두 장면에서 같은 사람으로 보이게 NEIGHBOR 로 고정.
이 모델은 부정문을 무시하고 「안경 하나만」을 쓰면 안경을 더 그린다(5화) — 할머니는 안경 없이, 식탁·바닥에는 「여기엔 이것만」으로 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import mia  # noqa: E402
from mia import MIA  # noqa: E402

KITCHEN = ("a tiny cozy city apartment kitchen with a small round wooden table, two mismatched chairs, a window with blinds, "
           "a green-striped mug, a small potted plant on the windowsill")
BACK = "The back of the phone faces the viewer; the phone screen is not visible."
NEIGHBOR = ("Mrs. Rivera, a small elderly Latina woman in her late seventies with short wavy silver-white hair, warm tan skin, "
            "a kind wrinkled face, small gold earrings, wearing a dark forest-green knitted cardigan over a cream blouse")
HALL = ("a clean old apartment building hallway with warm beige walls, dark wooden apartment doors with brass numbers, "
        "a small wreath on one door, bright morning sunlight streaming in from a tall window at the end of the hall")
SHOTS = {
 "a_alone": (f"Close-up of {MIA} at night sitting alone at a small round wooden kitchen table under one dim warm pendant lamp, "
             f"her chin resting on one hand, looking down at a single plastic microwave dinner tray with a fork, lonely, quiet, "
             f"lips pressed together, eyes a little wet. An empty wooden chair across the table. The table holds only the dinner "
             f"tray and the fork. Dark kitchen, blue night outside the window with tiny colored Christmas lights far away. "
             f"Vertical composition, her face large and clearly visible in the upper middle of the frame."),
 "b_window": (f"Night inside a small dark city apartment living room. {MIA} stands at a tall window in profile, one hand on the "
              f"window frame, looking out across a snowy street at an old brick apartment building where many windows glow warm "
              f"yellow, with Christmas trees and silhouettes of families gathered inside. Her face lit softly by the warm glow "
              f"from outside, wistful expression. Her room is dark. Vertical composition, Mia on the left third, the glowing "
              f"windows across the street filling the right side."),
 "c_phone": (f"Close-up of {MIA} curled up in the corner of a small sofa at night, knees pulled up under a blue blanket, "
             f"holding a smartphone close with both hands; {BACK} Its soft white glow lights her face and glasses. Quiet, "
             f"honest, lonely expression, as if typing something she has not said out loud. Dark living room, a small unlit "
             f"window behind her. Vertical composition, her face in the upper middle of the frame."),
 "d_morning": (f"Bright sunny Christmas morning in a small cozy city apartment living room. Warm golden sunlight floods "
               f"through a tall window with frost on the glass and snowy rooftops outside. {MIA} sits sideways on the wide "
               f"sunny windowsill with her knees up, a steaming green-striped mug held in both hands, her face tilted up toward "
               f"the sunlit sky, eyes open and wet, lips parted as if speaking softly out loud, honest and calm. Light, fresh, "
               f"hopeful mood. Vertical composition, medium close shot, her face and the mug in the middle of the frame. "
               f"Soft, even morning light that keeps her warm medium-brown skin tone exactly as it is at night, not washed "
               f"out or lightened."),
 "e_hall": (f"Morning in {HALL}. {NEIGHBOR}, now also wearing a long camel wool winter coat and a plum scarf, just home "
            f"from church, stands at her own apartment door across the hall holding a small handbag and turning a key in the "
            f"lock, seen in three-quarter view, a quiet, slightly lonely expression. She is the only person in the hallway. "
            f"Warm sunlight, calm mood. Vertical composition, medium shot, the woman and her door in the middle of the frame."),
 "f_knock": (f"Close-up in {HALL}: the hand of a young Black woman, dark warm medium-brown skin like Mia's, with the cuff of a "
             f"mustard-yellow hoodie sleeve, curled into a loose fist and knocking with the knuckles on the middle of a dark "
             f"wooden apartment door with a small brass number, far from the doorknob, her other brown hand "
             f"holding a white plate of round homemade sugar cookies with red and green sprinkles covered in clear plastic wrap. "
             f"Only the two brown hands, the plate and the door are in the picture; there is nobody else. Bright warm morning sunlight and soft "
             f"shadows, hopeful mood. Vertical composition, the knocking hand and the plate in the middle of the frame."),
 "g_door": (f"Morning in {HALL}. An apartment door is wide open; in the doorway {NEIGHBOR} opens both arms wide in welcome with "
            f"a big delighted smile, warm lamp light and a small decorated Christmas tree inside her apartment behind her. "
            f"Facing her in the hallway, {MIA} holds a white plate of sugar cookies with both hands and smiles shyly and happily. "
            f"The two women face each other, both seen from the side in profile and three-quarter view, both faces clearly "
            f"visible. Bright warm sunlight in the hallway, joyful, tender mood. Vertical composition, medium shot, the two "
            f"women in the middle of the frame."),
 "h_doors": (f"Noon in {HALL}, seen from just inside Mia's open apartment doorway looking across the hall: both apartment "
             f"doors facing each other are wide open, Mia's door frame in the near foreground and Mrs. Rivera's open door "
             f"across the hall with a small wreath on it. Through her open door, far in the soft blurred background, a sunny "
             f"little kitchen table with two coffee cups and a small decorated Christmas tree glowing. No people anywhere in "
             f"the picture. Bright warm noon sunlight across the hallway floor, calm, warm, open mood. Vertical composition, "
             f"the two open doorways facing each other in the middle of the frame."),
}

if __name__ == '__main__':
    # d_morning 시드 1·2 는 햇빛에 피부가 밝게 바래 1화 Mia 와 달라 보였다(V3) — 빛 문장을 고쳐 시드 3·4 로 다시
    # f_knock 시드 1·2 는 손이 밝은 피부로 나오고 손잡이를 잡았다(V3) — 「Black」·갈색 손·주먹으로 두드림을 적어 시드 3·4 로 다시
    names = sys.argv[2:]
    seeds = (3, 4) if names and set(names) <= {'d_morning', 'f_knock'} else (1, 2)
    mia.generate(SHOTS, Path(sys.argv[1]), names or None, seeds=seeds)
