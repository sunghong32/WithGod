"""요셉 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

마태복음 1:18–25, 1세기 갈릴리 나사렛. 요셉 색은 예수님 관습(긴 머리 + 수염 + 흰 옷·붉은 겉옷)과 겹치지 않게
짧은 검은 머리·짧게 다듬은 수염 + 녹슨 갈색 튜닉 + 가죽 앞치마. 마리아는 회청색 머릿수건 + 생양모빛 옷(그녀가 마리아이니 성모로 읽혀도 맞다).
천사는 REVIEW F-인물대로 그림에 보이게 — 수염 없는 얼굴·짧은 머리·흰 날개, 빛은 천사 몸 둘레에서 번지고 얼굴에서 나가는 빛줄기는 없다.
실내 조명은 "small open clay oil lamp" 로 못박는다(유리 랜턴·촛불 금지). 예수님(아기)은 그리지 않는다.
이 모델은 negative 를 무시하니 피할 것은 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += ", Jesus, baby, halo, cross, church, candles, glass, glass lantern, metal tools of modern design, electric light"
OUT = Path(sys.argv[1])
JOSEPH = ("Joseph, a Galilean Jewish man of about thirty with short cropped dark hair above the ears and a short neatly trimmed dark beard, wearing a "
          "rust-brown wool tunic with a leather belt")
MARY = ("Mary, a young Galilean Jewish woman with dark hair under a dusty blue-grey linen head covering, wearing a simple "
        "undyed oatmeal-colored wool dress")
# 시드 1·2 의 등잔에 유리 굴뚝(근대 램프)이 섞였다 → 모양을 못박는다
LAMP = ("lit only by one tiny ancient clay oil lamp: a small flat brown clay saucer with a pinched spout and a single small "
        "bare flame at the spout, no glass chimney, no glass at all, no candles")
NOJ = "No halo. No baby."
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴(REVIEW H1): 소식을 들은 밤, 굳고 상처받은 얼굴
 "a_night": (f"Close-up of {JOSEPH} at night inside a simple stone house, {LAMP} on the table beside him. His face is quietly "
             f"devastated and deeply hurt, mouth closed, jaw tight, eyes wet and staring down into the distance, as if he has just heard news that broke "
             f"his heart. Warm amber lamplight on one side of his face, deep shadow on the other. His face is large and "
             f"clearly visible in the middle of the picture. {NOJ} Quiet, heartbroken mood."),
 # 작업장 — 낮, 평범한 나날(약혼)
 "b_shop": (f"Bright daytime inside a small first-century carpenter's workshop in the village of Nazareth: rough stone walls, "
            f"an open wooden doorway with sunlight pouring in, wood shavings on the earthen floor, simple wooden tools — a "
            f"hand adze, a wooden mallet, a bow drill. {JOSEPH}, wearing a worn leather apron, smooths a wooden beam on a "
            f"low workbench and glances toward the sunlit doorway with a warm, hopeful smile. Medium shot, his face clearly "
            f"visible. {NOJ} Peaceful, ordinary, happy mood."),
 # 낮의 작업장 — 파혼 결심(검토 1회째: 어두운 구간을 줄이려 낮으로. 문밖 햇빛은 있지만 그는 그늘에 앉아 있다)
 "c_plan": (f"Daytime inside the same small stone carpenter's workshop; pale daylight comes through the open doorway behind "
            f"him, but he sits in the shade. {JOSEPH} sits alone on a rough wooden stool beside the workbench, elbows on his "
            f"knees, his head held in both hands, eyes closed in grief and hard thinking. Wood shavings and a half-finished "
            f"wooden beam around him, his tools left untouched. Medium shot, his face and hands clearly visible. {NOJ} "
            f"Lonely, sorrowful, heavy mood."),
 # 꿈 — 천사가 보이게(F-인물). 수염 없는 얼굴·짧은 머리·흰 날개, 빛은 천사 둘레에서 번짐
 "d_dream": (f"Night inside a simple stone house. {JOSEPH} lies asleep on a woven straw mat on the floor under a rough wool "
             f"blanket, his face peaceful but tired. Standing beside him and looking down at him with great kindness is an "
             f"angel: a tall young figure with a smooth beardless face and short curly hair, in a plain long pale robe, with "
             f"two large clearly visible feathered white wings folded behind the shoulders. A soft warm golden glow surrounds "
             f"the angel's whole body and gently fills the whole room with warm amber light, so the room is warm rather than cold blue; no beam of light comes from anyone's face. "
             f"Wide medium shot, both figures fully visible. {NOJ} Holy, gentle, wondrous mood."),
 # 밝아지는 전환점 — 아침 햇빛, 문간에서 마음을 정함
 "e_morning": (f"Bright early morning sunshine. {JOSEPH} stands in the open wooden doorway of his stone house in Nazareth, "
               f"one hand on the door frame, soft even warm morning light on his whole face and body, with no light beam, "
               f"no light streak and no bright spot on his face. His eyes are relaxed and gently smiling, his "
               f"expression calm, resolved and quietly hopeful, as if he has just decided something important. Outside: a "
               f"bright village lane, olive trees and green hills, blue sky. Medium close shot, his face large and clearly "
               f"visible. {NOJ} Hopeful, peaceful mood."),
 # 나란히 선 두 사람 — 한낮
 "f_home": (f"Bright midday in front of a small stone and mud-brick house in the village of Nazareth. {JOSEPH} and {MARY} "
            f"stand side by side in front of the doorway; he holds her hand, and they look at each other with gentle, "
            f"relieved smiles. Olive tree, clay water jar, blue sky, warm sunlight. Medium shot, both faces clearly visible. "
            f"{NOJ} Warm, tender, hopeful mood."),
 # 끝 — 맞잡은 두 손 클로즈업(M6: 최근 4편의 문간 가족·계단 통화·정면 걷기·지도와 다르게 — 사물·손 클로즈업, 한낮)
 "g_hands": (f"Extreme close-up of two clasped hands in bright midday sunlight: a large, strong, work-roughened man's hand with "
             f"a little sawdust on the knuckles and the edge of a rust-brown wool sleeve, gently and firmly holding a young "
             f"woman's slender hand with the edge of an oatmeal-colored wool sleeve. Exactly two hands, five fingers each, "
             f"natural anatomy. The background is a softly blurred sunlit courtyard with an olive tree. No faces visible. "
             f"Warm, steady, tender mood."),
}
args = sys.argv[2:]
seeds = [1, 2]
if "--seeds" in args:
    k = args.index("--seeds")
    seeds, args = [int(x) for x in args[k + 1:]], args[:k]
names = args or list(SHOTS)
for name in names:
    g.generate(SHOTS[name], seeds, 9, OUT, name)
    print("done", name, flush=True)
