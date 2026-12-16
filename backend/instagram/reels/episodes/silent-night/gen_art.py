"""「Silent Night」 찬송가 이야기 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

1816~1818 잘츠부르크 지방(마리아프파르·오베른도르프). 요제프 모어는 스물여섯 살 보좌 신부 — 예수님 관습(긴 머리 + 수염 + 흰 옷)과
겹치지 않게 수염 없는 얼굴·짧은 머리·검은 수단. 그루버는 서른한 살 마을 교사 겸 오르가니스트, 1818년 비더마이어 차림.
기타는 19세기 초 작은 6현 기타(허리가 잘록한 8자 몸통). 이 모델은 negative 를 무시하니 시대 착오(전구·유리 랜턴)는 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += (", Jesus, halo, beard on the priest, Virgin Mary, blue veil, electric light, light bulb, glass lantern, "
               "kerosene lamp, eyeglasses, wristwatch, modern guitar, electric guitar, Christmas tree, Santa")
OUT = Path(sys.argv[1])
MOHR = ("Joseph Mohr, a slim young Austrian Catholic priest of twenty-six, clean-shaven (no beard, no moustache), with short "
        "wavy dark brown hair and lively dark eyes, wearing a plain black cassock buttoned to the neck with a narrow white collar")
GRUBER = ("Franz Gruber, an Austrian village schoolteacher and church organist of thirty-one, clean-shaven with short brown "
          "hair and sideburns, wearing a dark brown tailcoat, a white high-collared shirt and a white cravat in the 1818 style")
GUITAR = ("a small early-nineteenth-century six-string guitar with a narrow figure-eight body of honey-colored wood")
ERA = "Austria, 1818; no modern objects, no electric light, no glass lanterns, no Christmas tree."
CHURCH = ("the small baroque village church of St. Nicholas in Oberndorf: white plastered walls, a gilded baroque altar, "
          "simple dark wooden pews")
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴(REVIEW H1): 기타를 치며 처음 이 노래를 부르는 모어.
 # 시드 1·2(12/16)는 소리치는 듯한 만화 표정 + 만화식 눈물방울이라 표정을 못박았다(시드 3·4).
 "a_sing": (f"Close medium shot of {MOHR}, standing in {CHURCH} at midnight on Christmas Eve, playing {GUITAR} and singing "
            f"softly with his whole heart: a tender, deeply moved face, eyes glistening and looking slightly upward, "
            f"lips gently parted in song, a faint warm smile (calm and sincere, not shouting, no comic expression, no "
            f"cartoon tear drops). Warm golden glow of many beeswax "
            f"candles on the altar behind him, softly out of focus. {ERA} His face large and clearly visible, filling the "
            f"right half of the picture, intimate, moving mood."),
 # 1816 — 전쟁이 끝난 뒤 여름이 오지 않은 해(회색). 산골 마을의 젊은 신부와 굶주린 가족.
 "b_hunger": (f"A poor mountain village high in the Austrian Alps in the cold, rainy summer of 1816: a ruined field of "
              f"flattened, rotting grain under a heavy grey sky in July, with fresh summer snow lying on the flattened green wheat in the valley fields and on the farmhouse roofs, wooden farmhouses "
              f"with stone-weighted roofs, and a small onion-domed white church. {MOHR} stands at the edge of the field "
              f"beside a thin farming family in worn patched clothes — a father, a mother holding a small child — "
              f"looking at the spoiled harvest with worried faces. {ERA} Wide shot, grey, cold, somber mood."),
 # 1816 — 촛불 하나 아래 시를 쓰는 모어(밤)
 "c_write": (f"Night, a small bare room in an Alpine parish house: {MOHR} sits at a plain wooden desk writing a poem with a "
             f"quill pen on a sheet of paper, lit by one small tallow candle in a simple brass holder; through the small "
             f"window, dark snowy mountains under a few stars. His face is thoughtful and gentle, a faint hopeful smile. "
             f"No other people are in the picture. {ERA} Medium shot, his face clearly visible, quiet intimate mood."),
 # 1818년 성탄 전야 낮 — 모어가 시를 건네고 그루버가 읽는다(밝은 눈빛 — 이 편의 밝아지는 순간)
 "d_ask": (f"Bright winter afternoon on Christmas Eve, inside a simple whitewashed schoolroom in an Austrian village: "
           f"brilliant sunlight pours through a large window onto fresh white snow outside and fills the room with light. "
           f"{GRUBER} stands by the window reading a handwritten poem on one sheet of paper with a delighted, inspired "
           f"face, while {MOHR}, holding {GUITAR}, watches him with an eager, hopeful smile. A small wooden table with "
           f"music paper and a quill. No other people are in the picture. {ERA} Medium shot, both faces clearly visible, "
           f"bright, warm, joyful high-key light."),
 # 그날 밤 — 처음 부른 순간(금빛, 밝음)
 "e_church": (f"Midnight on Christmas Eve inside {CHURCH}, brightly lit by dozens of beeswax candles that fill the whole "
              f"church with warm golden light. In front of the altar, {MOHR} plays {GUITAR} and sings beside {GRUBER}, "
              f"who sings too, both faces glowing. Village families — boatmen, mothers and children in simple dark wool "
              f"winter clothes — fill the pews and listen, moved and smiling. {ERA} Medium wide shot, warm, radiant, "
              f"luminous golden light, joyful, intimate mood."),
 # 끝 — 오늘의 오베른도르프, 맑은 한낮의 눈(넓은 풍경, 노을·새벽 아님)
 "g_snow": (f"A wide winter landscape of a small Austrian town on the bank of a wide calm river on a clear, sunny Christmas "
            f"morning: fresh white snow on the riverbank and the roofs, a tiny white octagonal chapel with a dark onion-shaped "
            f"roof on a little hill by the river, children in colorful winter coats and families walking along a snowy "
            f"path toward it, smoke from chimneys, clear bright blue sky, sparkling sunlight on the snow. Present day but "
            f"timeless, no cars, no signs. Wide peaceful landscape, bright, joyful, hopeful mood."),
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
