"""요나 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

요나 1–3장, 기원전 8세기 욥바 항구·지중해. 요나 색은 예수님 관습(긴 머리 + 수염 + 흰 옷·붉은 겉옷)과 겹치지 않게
짧은 곱슬머리·짧은 수염 + 겨자색 옷 + 짙은 올리브색 겉옷. 배는 그 시대 페니키아식 나무 상선(네모 돛 하나, 노).
물고기는 성경대로 "큰 물고기" — 고래 만화처럼 웃는 얼굴이 아니게, 어둡고 거대한 옛 물고기로.
이 모델은 negative 를 무시하니 피할 것(유리 랜턴·근대 배·증기선 등)은 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += ", Jesus, halo, cross, church, candles, glass, glass lantern, steamship, modern ship, metal, rope ladder, pirate hat"
OUT = Path(sys.argv[1])
JONAH = ("Jonah, a Hebrew man of about forty with short dark curly hair and a short dark beard, wearing a mustard-ochre wool "
         "tunic with a brown leather belt and a dark olive-green travelling cloak")
SHIP = ("an ancient Phoenician wooden merchant ship of the 8th century BC with one large square linen sail, a curved wooden "
        "hull and long oars; no metal, no modern rigging")
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴(REVIEW H1): 폭풍 속 겁에 질린 요나. 15~18초 "throw me into the sea" 에서 한 번 더 쓴다.
 "a_storm": (f"Close-up of {JONAH}, soaked by rain and sea spray on the heaving wooden deck of {SHIP} in a violent storm at "
             f"night. His wide eyes are full of fear and guilt, his wet hair plastered to his forehead, one hand gripping a "
             f"wet rope. A flash of lightning lights his face clearly from the side; huge dark waves rise behind him. "
             f"His face is large and clearly visible in the middle of the picture. Dramatic, frightened mood."),
 # 욥바 항구 — 낮, 배 삯을 내며 어깨 너머를 돌아봄(달아남)
 "b_joppa": (f"Bright daytime at the ancient stone harbour of Joppa on the Mediterranean coast. {JONAH} stands on the wooden "
             f"pier beside {SHIP}, pressing a few silver coins into the open hand of a weathered sea captain, while glancing "
             f"nervously back over his shoulder toward the land, as if afraid someone is following. Sailors load clay "
             f"amphorae and bundles. Sunlit turquoise water, white stone houses on the hill behind, blue sky. "
             f"Medium shot, Jonah large and clearly visible. Tense, secretive mood."),
 # 폭풍 — 밤, 배를 넓게(선원들이 짐을 던짐)
 "c_storm": (f"Wide shot at night of {SHIP} tossed by an enormous storm on the open sea, tilting steeply on a giant wave, "
             f"the square sail torn and flapping. Frightened sailors in short tunics throw clay jars and bundles of cargo "
             f"overboard. Black clouds, driving rain, a jagged bolt of lightning lights the scene in cold silver-blue. "
             f"Dramatic, terrifying mood."),
 # 바닷속 — 어둡지만 수면의 희미한 빛, 큰 물고기가 다가옴
 "d_fish": (f"Deep underwater in the dark sea. {JONAH} sinks slowly with his arms spread and his cloak billowing, bubbles "
            f"rising from him, faint shafts of pale blue light filtering down from the surface far above. From the deep below, "
            f"an enormous ancient dark grey fish with a huge open mouth glides toward him, many times larger than a man; it "
            f"is a realistic giant fish, not a cartoon whale, with no smiling face. Calm, mysterious, awe-filled mood, "
            f"deep blue and teal tones."),
 # 물고기 배 속의 기도(검토 1회째 S1 — 기도는 삼켜진 뒤 배 속에서 했다). 어둡지만 위쪽 틈의 희미한 빛
 "h_belly": (f"Inside the belly of an enormous fish: a dark, curved, cave-like chamber of ribbed reddish-brown flesh, wet and "
             f"glistening, shallow seawater and strands of seaweed on the floor. {JONAH}, drenched, kneels in the shallow "
             f"water with his hands clasped, his face lifted upward in desperate, heartfelt prayer, eyes closed. A soft, "
             f"diffuse pale silver-blue glow from a narrow opening high above dimly lights the whole chamber and the water around "
             f"him; no visible beam of light touches his face. No other people. "
             f"Medium shot, his face clearly visible. Dark but tender, prayerful mood."),
 # 밝아지는 전환점 — 한낮 해변, 살아난 요나
 "e_shore": (f"Bright midday sunshine on a wide empty sandy beach beside a calm sparkling turquoise sea. {JONAH}, drenched "
             f"and exhausted, kneels on the wet sand at the water's edge, propped on one hand, gasping, lifting his face "
             f"toward the warm sunlight with wonder and relief, alive. Gentle foam around his knees, seaweed on his cloak, "
             f"clear blue sky with a few white clouds. Medium shot, his face large and clearly visible. Hopeful, "
             f"relieved mood."),
 # 끝 — 한낮, 바다를 등지고 정면으로 걸어오는 요나(M6: 옆을 보는 차분한 인물·노을과 다르게 — 정면·걷는 순간·한낮)
 "g_road": (f"Bright midday. {JONAH}, his clothes now dry, walks straight toward the viewer along a dusty dirt road that "
            f"leads inland from the coast, the blue sea and the beach far behind him, green hills and olive trees on either "
            f"side. He looks straight ahead toward the viewer with a calm, determined, peaceful face, mid-stride, a "
            f"walking staff in one hand and a small bundle on his shoulder. Clear blue sky, warm sunlight on his face. "
            f"Medium wide shot, centred, his face clearly visible in the upper half of the picture. Resolute, "
            f"hopeful mood."),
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
