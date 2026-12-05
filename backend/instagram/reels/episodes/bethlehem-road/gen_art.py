"""나사렛에서 베들레헴까지 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).
지도는 AI 로 그리지 않는다 — draw_map.py 가 실제 위경도로 그린다.

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

누가복음 2:1–6, 헤롯 때 갈릴리 나사렛 → 유대 산지 베들레헴. 성경에 나귀는 나오지 않으니 그리지 않는다(걸어가는 두 사람, 짐 보따리·지팡이).
마리아는 이 편의 주인공이라 성모 관습 색(옅은 남색 머릿수건)을 그대로 두되 흰 옷 대신 생지 크림색 양모 옷. 예수님은 나오지 않는다(태어나기 전).
요셉은 짧은 갈색 수염의 젊은 목수 — 긴 머리 + 흰 옷(예수님으로 읽힘)을 피한다. 모든 장면은 햇빛(어두운 장면 없음, REVIEW S4).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += (", donkey, horse, camel, cart, wagon, halo, angel, wings, Jesus, baby, cross, church, glass, asphalt, "
               "paved road, modern clothing, backpack, sneakers, power lines, cars")
OUT = Path(sys.argv[1])
MARY = ("Mary, a young Middle Eastern Jewish woman of about seventeen, visibly pregnant with a rounded belly, wearing a faded "
        "indigo-blue wool head wrap and a long undyed cream wool robe with a brown woven belt, simple leather sandals")
JOSEPH = ("Joseph, a young Middle Eastern Jewish carpenter of about twenty-five with short dark-brown curly hair and a short "
          "trimmed brown beard, wearing a brown and ochre striped wool cloak over a tan tunic, a cloth bundle slung over his "
          "shoulder and a wooden walking staff")
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴·몸짓(REVIEW H1): 오르막 돌길에서 숨을 고르는 마리아, 팔을 붙드는 요셉
 "a_road": (f"Close medium shot on a dusty, stony first-century dirt path among dry hills in bright midday sun. {MARY} has "
            f"stopped to catch her breath, one hand on her rounded belly and the other pressed to her lower back, eyes half "
            f"closed, tired but determined. {JOSEPH} holds her elbow to steady her and looks at her face with deep concern. "
            f"Both faces large and clearly visible in the upper half of the picture. Warm sunlight, pale blue sky, "
            f"rocky hillside and a few olive trees behind. No animals. Tender, weary mood."),
 # 칙령 — 나사렛 마을 광장(낮)
 "b_decree": (f"Bright daylight in the small square of Nazareth, a first-century Galilean village of flat-roofed stone and mud "
              f"houses on a hillside. A Roman official in a red-bordered white toga, flanked by a Roman soldier with a "
              f"helmet and spear, stands on a stone step reading aloud from an unrolled parchment scroll. A crowd of Jewish "
              f"villagers in plain earth-coloured robes and head coverings listen, some worried. In the right foreground "
              f"{JOSEPH.replace(', a cloth bundle slung over his shoulder and a wooden walking staff', '')} listens with a "
              f"serious, thoughtful face, turned three-quarters toward us. Medium wide shot, sunny, warm colours."),
 # 마지막 오르막 — 유대 산지(밝은 한낮), 두 사람은 작게
 "c_hills": (f"Wide landscape in bright midday sunlight: a narrow dirt footpath winds up and up through the rocky, terraced "
             f"limestone hills of Judea, dotted with olive trees and low stone walls, under a big clear blue sky. Two small "
             f"figures walk up the steep path together, seen from behind and slightly to the side: a pregnant young woman in "
             f"a faded indigo-blue head wrap and cream robe, and a young man in a brown striped cloak with a walking staff "
             f"and a bundle. No animals. Sense of a long, steep climb. Bright, airy, hopeful."),
 # 도착 — 늦은 오후 금빛, 언덕 위 작은 베들레헴을 올려다봄
 "d_town": (f"Late afternoon golden sunlight. {MARY} and {JOSEPH} stand together at the bottom of a hill, seen from the "
            f"side, looking up at the small first-century village of Bethlehem on the hilltop above them: a cluster of "
            f"simple flat-roofed limestone houses, a low stone wall, terraced olive groves and a few sheep pens on the slope. "
            f"Their faces are tired but relieved, a hint of a smile; Joseph points up toward the village, Mary's hand on her "
            f"belly. Warm golden light on their faces, long soft shadows, clear sky. No animals. Medium wide shot, the two "
            f"of them large in the lower left, the village on the hill in the upper right."),
}
args = sys.argv[2:]
seeds = [1, 2]
if "--seeds" in args:
    k = args.index("--seeds")
    seeds, args = [int(x) for x in args[k + 1:]], args[:k]
for name in args or list(SHOTS):
    g.generate(SHOTS[name], seeds, 9, OUT, name)
    print("done", name, flush=True)
