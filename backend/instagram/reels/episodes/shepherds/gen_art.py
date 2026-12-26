"""목자들 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

누가복음 2:8–20, 베들레헴 근처 들판. 아기 예수가 나오는 장면은 그리지 않고 PD 성화(혼트호르스트 1622)를 쓴다(README).
목자 색은 예수님 관습(긴 머리 + 수염 + 흰 옷·붉은 겉옷)과 겹치지 않게 — 젊은 목자는 수염 없는 짧은 머리 + 줄무늬 머릿수건 + 갈색 양털 겉옷,
나이 든 목자는 짧은 회색 수염 + 흙빛 머릿수건. 천사는 REVIEW F-인물대로 그림에 보이게 — 수염 없는 얼굴·짧은 머리·흰 날개,
빛은 천사 몸 둘레에서 번지고 얼굴에서 나가는 빛줄기는 없다. 불은 "small open campfire of sticks" 로 못박는다(랜턴·촛불 금지).
이 모델은 negative 를 무시하니 피할 것은 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += ", Jesus, baby, halo, cross, church, candles, glass, glass lantern, modern buildings, electric light, fence wire"
OUT = Path(sys.argv[1])
YOUNG = ("a young Judean shepherd of about eighteen with a smooth beardless face, short curly dark hair under a brown-and-cream "
         "striped wool head cloth, wearing a rough brown sheepskin cloak over a plain tunic")
OLD = ("an older Judean shepherd with a short grey beard and a weathered face, an earth-colored head cloth, and a heavy dark "
       "wool cloak, holding a wooden shepherd's staff")
FIRE = "a small open campfire of sticks on the ground, no lantern, no candles, no glass"
ANGEL = ("an angel: a tall young figure with a smooth beardless face and short curly hair, in a plain long pale robe, with two "
         "large clearly visible feathered white wings spread behind the shoulders")
NOJ = "No halo. No baby."
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴(REVIEW H1): 들판의 밤, 하늘에서 쏟아진 빛에 놀라 올려다보는 젊은 목자
 "a_face": (f"Close-up of {YOUNG} at night in an open field, looking up into the sky with wide eyes and parted lips, stunned "
            f"with fear and wonder, one hand raised halfway. Soft warm golden light falls evenly over his whole face from above, "
            f"with no light beam or bright spot coming from his face. Dark night hills behind him. His face is large and clearly "
            f"visible in the middle of the picture. {NOJ} Awestruck, frightened, wondrous mood."),
 # 밤의 들판 — 평범한 밤일(어두운 구간)
 "b_field": (f"Night on a rocky hillside field outside the small village of Bethlehem, under a dark blue starry sky. {OLD} and "
             f"{YOUNG} sit wrapped in their cloaks beside {FIRE}, keeping watch; a flock of sheep rests around them on the "
             f"grass, a low stone wall sheepfold behind. The young shepherd yawns and pulls his cloak tighter against the cold; "
             f"the old one leans on his staff and watches the flock. Wide medium shot, both faces visible in the firelight, "
             f"tiny distant flat-roofed houses of Bethlehem on the far hill. {NOJ} Quiet, tired, ordinary night mood."),
 # 천사 — 밝아지는 전환점: 주의 영광이 들판을 비춤(F-인물: 보이게)
 "c_angel": (f"Night on the same rocky hillside field with sheep, now flooded with warm golden light. Standing on the grass a "
             f"few steps in front of two shepherds is {ANGEL}. A soft warm golden glow surrounds the angel's whole body and "
             f"lights up the whole field, the sheep and the shepherds as bright as morning; no beam of light comes from anyone's "
             f"face. {OLD} and {YOUNG} have fallen back on the ground, shielding their eyes and staring up at the angel, "
             f"terrified. Wide medium shot, the angel and both shepherds fully visible. {NOJ} Holy, overwhelming, wondrous mood."),
 # 하늘 군대 — "Glory to God in the highest"
 "d_host": (f"Night sky over rolling hills outside Bethlehem filled with a great crowd of many angels with white feathered wings, "
            f"in pale robes, rising in rows across the whole sky, praising God with raised hands, all glowing with warm golden "
            f"light so the night sky shines gold and bright. Below, small on the hillside among the sheep, two shepherds stand "
            f"and look up in amazement. Wide shot. {NOJ} Joyful, glorious, triumphant mood."),
 # 끝 — 아침 해가 뜰 때 양 떼에게 돌아가며 찬양(M6: 최근 4편 — 맑은 한낮 넓은 마을 풍경·부엌 식탁·맞잡은 두 손·문간 가족 — 과 다르게:
 #      걸어오며 팔을 든 움직이는 순간, 해 뜨는 들판)
 "g_return": (f"Early morning sunrise over green rocky hills outside Bethlehem, bright warm golden sunlight and a clear pale blue "
              f"sky. {YOUNG} and {OLD} walk toward the viewer along a dirt path back to their flock of sheep, the young one "
              f"laughing with joy, both arms raised high in praise, the old one smiling broadly and lifting his staff; sheep "
              f"trot ahead of them. Medium wide shot, both faces clearly visible and lit by the sun. {NOJ} Joyful, free, bright mood."),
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
