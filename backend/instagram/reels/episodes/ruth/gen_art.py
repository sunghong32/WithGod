"""룻 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

룻기 1–4장. 룻의 색은 성모(파란 수건 + 흰 옷)·한나(붉은 수건 + 올리브색 옷)와 겹치지 않게 겨자색 수건 + 적갈색 옷(REVIEW F-인물).
이 모델은 negative 를 무시하니 피할 것은 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += ", halo, cross, church, candles, glass, modern buildings, asphalt road, electric light"
OUT = Path(sys.argv[1])
RUTH = ("Ruth, a young Middle Eastern woman in her twenties with warm brown skin and long wavy dark hair showing under a "
        "mustard-yellow linen head scarf, wearing a rust-brown wool dress with a woven belt")
NAOMI = ("Naomi, a Middle Eastern woman of about sixty with a lined face and grey-streaked hair under a dark plum-colored shawl, "
         "wearing a plain grey-brown wool robe")
BOAZ = ("Boaz, a kind middle-aged Middle Eastern man with a short dark beard with a little grey, a cream-colored turban and a "
        "dark green striped wool robe")
OLDT = "Ancient Israel, about 1100 BC, no modern objects, no halo."
SHOTS = {
 "a_face": (f"Close-up of {RUTH}, standing on a dusty road in dry hills on an overcast pale grey day, facing the viewer, heartbroken, "
            f"eyes full of tears, a tear on her cheek, lips slightly parted, one hand clutching her scarf at her chest. Her face is "
            f"large and clearly visible in the middle of the picture. {OLDT} Grieving, pleading mood."),
 "b_road": (f"Overcast pale grey daylight on a winding dirt road through dry bare hills. {NAOMI} walks in front, tired and sad, "
            f"leaning on a walking stick, with a small cloth bundle on her back. {RUTH} walks close behind her, looking at her with "
            f"worry. Medium shot, the two women close together in the middle of the picture, both faces visible. No other people. "
            f"{OLDT} Weary, lonely mood."),
 "c_hold": (f"On a dirt road in dry hills, warm sunlight breaks through the clouds. {RUTH} holds {NAOMI} tightly in both arms, her "
            f"cheek pressed against the older woman's head, eyes closed, determined and loving; Naomi weeps on her shoulder. Medium "
            f"close shot, only the two women, in the middle of the picture. {OLDT} Tender, loyal, moving mood."),
 "d_gate": (f"In the shade inside the stone gate of the small ancient town of Bethlehem. {NAOMI} stands in the middle looking down at "
            f"her two empty open hands, sorrowful. {RUTH} stands beside her with a hand on her arm. Behind them a few townswomen in "
            f"plain earth-colored robes look on with concern. Medium shot. {OLDT} Sad, quiet mood, soft cool shade."),
 "e_field": (f"Bright golden morning sunlight over a wide field of ripe barley near Bethlehem, clear blue sky. In the middle of the "
             f"picture {RUTH} bends down and gathers fallen stalks of barley from the ground, a small bundle of barley in her other "
             f"arm, her face visible and hopeful. Far behind her a few harvesters cut barley with sickles. Medium wide shot. {OLDT} "
             f"Fresh, hopeful, bright mood."),
 "f_boaz": (f"Bright midday sunlight in a golden barley field, tall vertical picture. In the middle {BOAZ} stands smiling and gives an "
            f"order, pointing down at the ground. Right beside him a tall grown-up bearded harvester, a man in a plain undyed tunic "
            f"with a sheaf of barley under one arm, drops loose barley stalks onto the ground on purpose. Behind the two men, smaller, "
            f"{RUTH} bends down and gathers stalks. Three adults only, no children. All faces visible in the upper half. {OLDT} "
            f"Kind, warm, generous mood."),
 "g_evening": (f"Inside a simple ancient mud-brick house at golden sunset, warm orange sunlight pours in through the open doorway and "
               f"fills the room. {RUTH} stands smiling, holding a big cloth bundle overflowing with barley grain in her arms. Facing "
               f"her, {NAOMI} raises both hands in amazement and thanks, laughing through tears. Medium shot, the two women close "
               f"together, both faces visible. {OLDT} Joyful, grateful, warm mood."),
 "h_home": (f"Bright midday sunlight in the courtyard of a stone farmhouse in Bethlehem, blue sky, green vines, sheaves of barley, "
            f"tall vertical picture. In the middle {NAOMI} laughs and lifts a happy baby boy in a brown tunic high up in the air above "
            f"her head with both hands. Close beside her on the left {RUTH} laughs, looking up at the baby. Close behind them on the "
            f"right stands {BOAZ}, smiling. The three adults stand tightly together, all faces and the baby fully visible in the upper "
            f"half of the picture. {OLDT} Overflowing joy, playful, bright mood."),
}
args = sys.argv[2:]
seeds = [1, 2]
if "--seeds" in args:
    k = args.index("--seeds")
    seeds, args = [int(x) for x in args[k + 1:]], args[:k]
TALL = ('f_boaz', 'h_home')          # 여럿이 나란히 서면 가로 그림은 9:16 으로 잘릴 때 얼굴이 빠진다 — 세로로 그린다
for name in args or list(SHOTS):
    g.WIDTH, g.HEIGHT = (1088, 1936) if name in TALL else (1600, 1200)
    g.generate(SHOTS[name], seeds, 9, OUT, name)
    print("done", name, flush=True)
