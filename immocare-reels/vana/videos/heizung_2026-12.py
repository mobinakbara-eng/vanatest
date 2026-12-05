# VANA "heating law is gone" (IMG_0921.MOV, 2026-12-05). The recording is in ENGLISH.
LANG = "en"
PROMPT = "Um, uh, so. Germany, heating law, gas, oil, heater, biofuel, landlords, CO2 price, VANA."
SPEED = 1.12
RANGES = [(0.00, 9.40),      # And now you tell me in the comments: would you still put in gas now that Germany's heating law is gone?
          (11.98, 18.76),    # [restart: 'Since July 20-' at 10.6 dropped] Since July 29th you are free to choose again, even gas or oil.
          (18.94, 21.70),    # Sounds great. Where is the catch?
          (29.70, 40.88),    # One: if you install a new gas or oil heater now, from 2029 you have to burn a rising share of biofuel.  (2nd take)
          (40.88, 51.30),    # Two: with the new fossil heating, landlords pay half of the CO2 costs and grid fees.
          (53.30, 62.74),    # ['Hmm' at 52.5 dropped] Three: next year the CO2 price is up to 65 euros a ton.
          (63.40, 69.90),    # From 2028 the market sets it. How high? Nobody knows.
          (93.90, 101.88),   # A heater is only as cheap as the house it's in. Renovate first, then decide.  (last take)
          (102.10, 109.72)]  # That's exactly what VANA does. We run the numbers on both options before you invest.
CUTS = [(97.55, 99.06),      # "uh"
        (54.50, 54.97)]      # "Next, next year": first "Next" dropped
FIX = {"Wanna": "VANA", "Wana": "VANA", "co2": "CO₂", "CO2": "CO₂", "One,": "1.", "Two": "2.", "too": "2.", "Three": "3.", "three": "3.",
       "Here": "Where", "says": "sets", "this.": "decide.", "this": "decide", "cost": "costs", "fee": "fees"}
KEY = {"comments", "gas", "oil", "catch", "biofuel", "landlords", "half", "co₂", "nobody", "house", "renovate", "vana", "numbers", "decide",
       "free", "law", "fossil"}
INSERT = [(3, 29.75, "1."), (3, 31.25, "a"), (7, 97.30, "in")]   # whisper dropped "One,", "a" and the soft "in"
KEEP = [(97.22, 97.52)]                       # the soft "in" of "the house it's in"
FS = []                       # he talks to the camera the whole time: no notes, no full-screen scene needed
DING = (8, "invest")

# ---------------------------------------------------------------- vana_v10.py (camera + captions)
# (first token, last token, key tokens) — token numbers as printed by vana_edit.py
LINES = [(0, 3, ()), (4, 7, (7,)), (8, 13, (13,)), (14, 18, (17, 18)), (19, 20, (20,)),
         (21, 23, (22, 23)), (24, 29, (26,)), (30, 33, (31, 32, 33)), (34, 35, ()), (36, 39, (39,)),
         (40, 44, (40,)), (45, 49, (46, 47, 48)), (50, 52, (52,)), (53, 56, (56,)), (57, 61, (61,)),
         (62, 67, (62,)), (68, 71, (70,)), (72, 74, (73,)), (75, 77, (76, 77)),
         (78, 80, (78,)), (81, 84, (82,)), (85, 90, (87, 88)), (91, 92, (92,)), (93, 96, (94,)), (97, 98, ()), (99, 100, (99,)),
         (101, 104, ()), (105, 108, (106,)), (109, 111, (109,)), (112, 113, (112, 113)), (114, 115, (115,)),
         (116, 120, (119,)), (121, 124, (124,)), (125, 127, (126, 127)), (128, 130, (130,))]
NICE = {"65 euros": "65 €"}
SPECIAL = {21: "co2"}                     # "up to 65 euros a ton" -> CO2 price track motion (Co2 in Caps.tsx)
FLASH_LINES = (10, 26, 31)                # white flash at "1.", "A heater is only…", "That's exactly what VANA"
# standing, knee-length source: less zoom than the seated Leerstand video (1080 px source -> keep z <= ~2.2)
FRAMES = [("medium", 1.60, 0.14, 0), ("close", 2.15, 0.13, 0), ("medium", 1.72, 0.14, -30), ("close", 2.05, 0.12, 25)]
# (token, photo, side): real Pexels photos, credits in assets/SOURCES.md
EMO = [(13, "photos/gas.jpg", 1), (61, "photos/biofuel.jpg", -1), (102, "photos/heatpump.jpg", 1), (112, "photos/umbau.jpg", -1)]
# (caption line, Lottie, side, playback rate, hold frame): pct ring held at 50 % (2.5 x 50) on "landlords pay half"
LOT = [(16, "pct", -1, 4.6, 125), (23, "grow", 1, 1.6, None), (32, "calc", 1, 2.0, None)]
