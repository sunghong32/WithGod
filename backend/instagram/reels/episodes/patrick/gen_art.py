"""성 패트릭의 흉갑 기도 릴스 장면 그림(로컬 Z-Image-Turbo q8). 장면마다 시드 1·2 를 뽑아 고른다(고른 것은 picks.json).

    ~/.local/share/withgod-imagegen/venv/bin/python gen_art.py <작업폴더>/art [장면...] [--seeds 3 4]

5세기 아일랜드. 패트릭 색은 예수님 관습(긴 머리 + 수염 + 흰 옷·붉은 겉옷)과도, 흔한 성 패트릭 성화(초록 옷·주교관)와도 겹치지 않게
짧은 머리 + 거친 생양모빛 튜닉 + 짙은 갈색 양모 망토(젊은 시절, 수염 없음). 돌아온 뒤는 짧게 깎은 회색 머리·짧은 수염 + 짙은 숯빛 회색 튜닉
+ 갈색 두건 망토 — 흰·크림색 옷 금지(검토 1회째 F-인물: 수염 + 흰 옷이 "Christ" 자막과 겹쳐 예수님으로 읽힘).
배는 그 시대 나무배(가죽 커러크·네모 돛 하나). 이 모델은 negative 를 무시하니 피할 것은 본 프롬프트에 적는다.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'scripts'))
import gen_ig_art as g
g.WIDTH, g.HEIGHT = 1600, 1200
g.NEGATIVE += ", Jesus, halo, mitre, bishop hat, shamrock, green clothes, glass, glass lantern, modern ship, metal, pirate hat"
OUT = Path(sys.argv[1])
BOY = ("a thin Romano-British boy of about sixteen with short messy brown hair and no beard, wearing a torn undyed "
       "oatmeal-colored wool tunic")
YOUNG = ("a thin young man of about twenty with short messy brown hair and a few days of stubble, wearing a ragged undyed "
         "oatmeal-colored wool tunic and a rough dark brown wool cloak")
PAT = ("Patrick, a lean, weathered middle-aged man of about forty-five with short cropped grey hair and a short grey beard, "
       "wearing a dark charcoal-grey wool tunic with a leather belt and a heavy brown hooded wool cloak, holding a simple "
       "wooden walking staff; no white or cream clothing")
NOJ = "No halo, no hat, no green clothes, no metal armour."
SHOTS = {
 # 0초 훅 — 감정이 가장 센 얼굴(REVIEW H1): 납치되어 배에 실린 겁에 질린 소년
 "a_boat": (f"Close-up of {BOY}, his wrists bound with rough rope, sitting crammed in the bottom of a long open wooden raiding "
            f"boat on a cold grey sea. His wide eyes are full of terror and shock, cheeks wet with spray, looking back toward "
            f"the shore he is being taken from. Behind him, blurred shapes of rough bearded raiders rowing. Overcast grey "
            f"sky, cold wind, white-capped waves. His face is large and clearly visible in the middle of the picture. "
            f"Frightened, desperate mood. {NOJ}"),
 # 6년 — 혼자 양을 치며 눈·비 속에서 기도(회색, 어두움)
 "b_hill": (f"{YOUNG}, alone on a bleak, windswept Irish hillside in cold sleet and light snow, kneeling on the wet grass "
            f"among a few shaggy sheep, his hands clasped at his chest and his face lifted toward the grey sky in prayer, "
            f"eyes closed, snowflakes on his hair and cloak. Grey low clouds, bare thorn trees, misty empty hills. "
            f"Medium shot, his face clearly visible. Lonely, cold, but quietly faithful mood. {NOJ}"),
 # 탈출 — 배 위에서 멀어지는 해안을 돌아봄(아직 회색)
 "c_ship": (f"{YOUNG}, standing on the wooden deck of an ancient single-masted wooden sailing ship with one square sail, "
            f"gripping the side rail and looking back over his shoulder at a grey coastline slowly fading into mist across the "
            f"sea. His face shows exhaustion, disbelief and the first hope of freedom. Cold grey-blue evening light, wind in "
            f"his hair, a few rough sailors working the ropes behind him. Medium shot, his face clearly visible. {NOJ}"),
 # 밝아지는 전환점 — 햇빛 속에 돌아온 패트릭
 "d_return": (f"Bright morning sunshine. {PAT}, steps out of a small wooden boat onto a sunlit pebble beach on the green coast "
              f"of Ireland, the sea sparkling behind him, two or three companions in plain brown wool cloaks pulling the boat "
              f"ashore. He looks up toward the green hills ahead with a calm, resolved, peaceful face, wind in his cloak. "
              f"Clear blue sky with white clouds, vivid green grass. Medium shot, his face large and clearly visible. "
              f"Brave, hopeful mood. {NOJ}"),
 # 기도문 — 밝은 낮, 바람 부는 초록 언덕 위에 멈춰 서서 골짜기를 내다보는 패트릭(옆모습 — 요나 끝 그림의 정면으로 걸어오는 구도와 다르게)
 "e_walk": (f"Bright daytime. {PAT}, stands still on top of a windswept green Irish hill, seen from the side, his cloak "
            f"blowing in the strong wind, both hands on his staff, looking out over a wide valley below with a calm, steady, "
            f"brave face. Sunlight breaking through big white clouds, a low stone wall and yellow gorse bushes beside him. "
            f"Medium shot, his face clearly visible in the upper half of the picture. Peaceful, courageous mood. {NOJ}"),
 # 끝 — 움직이는 순간 + 인물(M6: 최근 편의 정면 걷기·인물 없는 지도·옆을 보는 인물·노을과 다르게, 검토 2회째) — 집 안에서 본 문간
 "f_enter": (f"Seen from inside a small round stone house with a thatched roof in 5th-century Ireland: {PAT}, ducks his head "
             f"to step in through the low open wooden doorway, bright green daylight behind him, with a warm, gentle smile. "
             f"Around an open hearth fire in the foreground, an Irish family in simple wool clothes, a mother, a father and "
             f"a small girl, turn and look up at him with curious, welcoming faces. Warm firelight on their faces, cool "
             f"daylight at the door. Medium wide shot, all faces clearly visible. Warm, hopeful mood. "
             f"Open wood fire only, no glass, no lantern, no candles, no modern objects. {NOJ}"),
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
