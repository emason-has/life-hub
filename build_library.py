# Builds life-hub/exercises.js and life-hub/ex-img/ from the public domain
# free-exercise-db dataset (github.com/yuhonas/free-exercise-db, Unlicense),
# plus hand-written form cues, mistakes and tags.
import json, os, sys, io, urllib.request
from PIL import Image


def undash(t):
    # The app never shows em or en dashes.
    return t.replace("\u2014if possible\u2014", ", if possible,").replace(" \u2014 ", ", ").replace("\u2014", ", ").replace("\u2013", "-")

# Usage: python3 life-hub-tools/build_library.py   (downloads the dataset if needed)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "life-hub")
DB_FILE = os.path.join(HERE, "fedb", "exercises.json")
if not os.path.exists(DB_FILE):
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    urllib.request.urlretrieve("https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json", DB_FILE)
DB = {x["id"]: x for x in json.load(open(DB_FILE))}
IMG_BASE = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/"

# groups = what the exercise counts toward in your weekly set targets
# equip  = machine, cable, barbell, dumbbells, mini band, long band, bodyweight
# back / shoulder = back-friendly / shoulder-friendly
# upper = show the "start light, stop if arm nerve pain flares" note
E = [
  # ---------------- Glutes ----------------
  dict(id="hip-thrust", name="Hip thrust", src="Barbell_Hip_Thrust", groups=["glutes"], equip=["barbell"], unit="kg each side", back=True,
       cues=["Upper back on the bench edge, feet flat, shins straight up at the top", "Ribs down, chin tucked, look forward not up", "Squeeze your glutes hard and pause 1 second at the top"],
       mistakes=["Arching the lower back at the top instead of squeezing glutes", "Feet too far forward so hamstrings take over"]),
  dict(id="glute-kickback", name="Cable glute kickback", src="One-Legged_Cable_Kickback", groups=["glutes"], equip=["cable"], unit="kg", step=1, back=True,
       cues=["Hinge forward slightly and brace your tummy", "Push the heel back and up, like stamping on the wall behind", "Squeeze at the top, slow on the way down"],
       mistakes=["Swinging the leg using momentum", "Arching the lower back to get the leg higher"]),
  dict(id="glute-bridge", name="Glute bridge (mini band optional)", src="Butt_Lift_Bridge", groups=["glutes"], equip=["bodyweight", "mini band"], unit="", back=True,
       cues=["Feet hip-width, knees pushing out into the band", "Tuck your pelvis slightly, then lift through the heels", "Squeeze glutes at the top, ribs stay down"],
       mistakes=["Pushing through the toes instead of the heels", "Over-arching the back at the top"]),
  dict(id="single-leg-bridge", name="Single-leg glute bridge", src="Single_Leg_Glute_Bridge", groups=["glutes"], equip=["bodyweight"], unit="", back=True,
       cues=["One foot planted, other knee hugged in or leg straight", "Drive through the planted heel", "Keep hips level, don't let one side drop"],
       mistakes=["Hips twisting to one side", "Rushing the reps"]),
  dict(id="donkey-kicks", name="Donkey kicks", src="Glute_Kickback", groups=["glutes"], equip=["bodyweight", "mini band"], unit="", back=True,
       cues=["On all fours, hands under shoulders, knees under hips", "Keep the knee bent and press the sole of your foot to the ceiling", "Stop when your thigh is level with your back"],
       mistakes=["Arching the lower back to lift higher", "Shifting your weight to the other side"]),
  dict(id="clams", name="Clams (mini band)", src=None, groups=["glutes"], equip=["mini band", "bodyweight"], unit="", back=True,
       steps=["Lie on your side with a mini band just above your knees, knees bent at about 45 degrees, heels together.", "Rest your head on your arm and keep your hips stacked.", "Keeping heels touching, lift the top knee as high as you can without rolling your hips back.", "Pause, then lower slowly. Do all reps, then switch sides."],
       cues=["Hips stacked, don't roll backwards", "Heels stay glued together", "Slow and controlled, feel the side of your bum"],
       mistakes=["Rolling the hips back to lift higher", "Going too fast and using momentum"]),
  dict(id="fire-hydrant", name="Fire hydrants", src=None, groups=["glutes"], equip=["bodyweight", "mini band"], unit="", back=True,
       steps=["Start on all fours, hands under shoulders and knees under hips.", "Keeping the knee bent at 90 degrees, lift one leg out to the side.", "Lift until your thigh is roughly level with your hips, keeping your body still.", "Lower slowly. Do all reps, then switch sides."],
       cues=["Keep your body still, only the leg moves", "Lead with the knee", "Brace your tummy like a gentle cough"],
       mistakes=["Leaning away from the working leg", "Letting the back sag"]),
  dict(id="lateral-walks", name="Banded lateral walks", src="Monster_Walk", groups=["glutes"], equip=["mini band"], unit="", reps_label="steps", back=True,
       cues=["Mini band above knees or around ankles, slight squat", "Step sideways, keep tension on the band the whole time", "Toes point forward, knees push out"],
       mistakes=["Standing up tall so the glutes switch off", "Letting the feet snap together"]),
  dict(id="hip-abduction", name="Hip abduction machine", src="Thigh_Abductor", groups=["glutes"], equip=["machine"], unit="kg", back=True,
       cues=["Sit tall or lean slightly forward for more glute", "Push the pads out with your knees, pause at the widest point", "Control the way back in"],
       mistakes=["Letting the weights slam together", "Using a weight so heavy you only move a little"]),
  dict(id="cable-pull-through", name="Cable pull-through", src="Pull_Through", groups=["glutes"], equip=["cable"], unit="kg", step=2.5,
       cues=["Face away from the cable, rope between your legs", "Push hips back with soft knees, flat back", "Stand up by squeezing glutes, not by leaning back"],
       mistakes=["Squatting down instead of hinging", "Leaning back at the top"]),
  dict(id="frog-pumps", name="Single-leg hip raise (Smith or bodyweight)", src="Smith_Machine_Hip_Raise", groups=["glutes"], equip=["bodyweight"], unit="", back=True,
       cues=["Small, controlled lift", "Squeeze glutes at the top", "Keep your ribs down"],
       mistakes=["Pushing from the lower back", "Going too fast"]),

  # ---------------- Legs ----------------
  dict(id="smith-squat", name="Smith machine squat", src="Smith_Machine_Squat", groups=["legs", "glutes"], equip=["machine"], unit="kg each side",
       cues=["Feet slightly in front of the bar, shoulder-width", "Sit down and back like onto a chair, chest proud", "Push the floor away through your whole foot"],
       mistakes=["Knees caving inwards", "Heels lifting off the floor"]),
  dict(id="leg-press", name="Leg press", src="Leg_Press", groups=["legs", "glutes"], equip=["machine"], unit="kg", back=True,
       cues=["Lower back stays pressed into the seat", "Feet mid-to-high on the plate for more glutes", "Lower until knees are about 90 degrees, then push through heels"],
       mistakes=["Lowering so deep your bum lifts off the seat", "Locking the knees hard at the top"]),
  dict(id="db-rdl", name="Dumbbell Romanian deadlift", src="Stiff-Legged_Dumbbell_Deadlift", groups=["legs", "glutes"], equip=["dumbbells"], unit="kg", step=1,
       cues=["Soft knees, push your hips back like closing a car door with your bum", "Dumbbells slide down close to your legs, flat back", "Stand up by squeezing glutes; stop when you feel the hamstring stretch"],
       mistakes=["Rounding the back to reach lower", "Turning it into a squat by bending the knees a lot"]),
  dict(id="bulgarian", name="Bulgarian split squat", src="Split_Squat_with_Dumbbells", groups=["glutes", "legs"], equip=["dumbbells", "bodyweight"], unit="kg", step=1,
       cues=["Back foot on a bench, front foot far enough forward", "Lean your chest slightly forward for more glutes", "Drop straight down, push through the front heel"],
       mistakes=["Front knee caving in", "Pushing off the back foot"]),
  dict(id="step-ups", name="Step-ups", src="Dumbbell_Step_Ups", groups=["glutes", "legs"], equip=["dumbbells", "bodyweight"], unit="kg", step=1,
       cues=["Whole foot on the box or bench", "Drive through the top heel to stand up", "Lower slowly, don't drop down"],
       mistakes=["Bouncing off the bottom foot", "Box so high your hips twist"]),
  dict(id="goblet-squat", name="Goblet squat", src="Goblet_Squat", groups=["legs", "glutes"], equip=["dumbbells"], unit="kg", step=1,
       cues=["Hold one dumbbell at your chest, elbows down", "Sit between your heels, chest up", "Knees follow your toes"],
       mistakes=["Rounding forward at the bottom", "Heels lifting"]),
  dict(id="reverse-lunge", name="Reverse lunge", src="Dumbbell_Rear_Lunge", groups=["glutes", "legs"], equip=["dumbbells", "bodyweight"], unit="kg", step=1, back=True,
       cues=["Step back, both knees bend to about 90 degrees", "Most of your weight stays on the front foot", "Push through the front heel to come back"],
       mistakes=["Short steps that put stress on the knee", "Torso wobbling side to side"]),
  dict(id="sumo-squat", name="Sumo (plie) dumbbell squat", src="Plie_Dumbbell_Squat", groups=["legs", "glutes"], equip=["dumbbells"], unit="kg", step=1,
       cues=["Wide stance, toes turned out", "Hold one dumbbell between your legs", "Knees push out over toes as you sit down"],
       mistakes=["Knees caving in", "Leaning forward"]),
  dict(id="ham-curl", name="Hamstring curl (machine)", src="Lying_Leg_Curls", groups=["legs"], equip=["machine"], unit="kg", back=True,
       cues=["Hips pressed into the pad", "Curl heels towards your bum, pause", "Lower slowly for 3 seconds"],
       mistakes=["Hips lifting off the pad", "Letting the weight drop"]),
  dict(id="seated-ham-curl", name="Seated hamstring curl", src="Seated_Leg_Curl", groups=["legs"], equip=["machine"], unit="kg", back=True,
       cues=["Back against the pad, thigh pad snug", "Pull heels down and under", "Slow on the way back up"],
       mistakes=["Rushing the return", "Lifting your bum off the seat"]),
  dict(id="band-ham-curl", name="Band hamstring curl", src="Seated_Band_Hamstring_Curl", groups=["legs"], equip=["long band"], unit="", back=True,
       cues=["Anchor the band low in front of you", "Curl heel back under the seat", "Control it back out"],
       mistakes=["Using a band so light there's no tension", "Leaning back to help"]),
  dict(id="bw-squat", name="Bodyweight squat", src="Bodyweight_Squat", groups=["legs", "glutes"], equip=["bodyweight"], unit="", back=True,
       cues=["Feet shoulder-width", "Sit down and back, chest up", "Push the floor away"],
       mistakes=["Knees caving in", "Heels lifting"]),

  # ---------------- Back ----------------
  dict(id="lat-pulldown", name="Lat pull-down", src="Wide-Grip_Lat_Pulldown", groups=["back"], equip=["cable", "machine"], unit="kg", upper=True, shoulder=True,
       cues=["Shoulders down away from ears before you pull", "Pull the bar to your upper chest, elbows down to your back pockets", "Lean back only slightly"],
       mistakes=["Pulling behind the neck", "Swinging your body to move the weight"]),
  dict(id="cable-row", name="Seated cable row", src="Seated_Cable_Rows", groups=["back"], equip=["cable"], unit="kg", upper=True, back=True, shoulder=True,
       cues=["Sit tall, chest proud, slight bend in knees", "Pull elbows back past your ribs, squeeze shoulder blades", "Let arms straighten slowly without rounding"],
       mistakes=["Rocking back and forth", "Shrugging shoulders up"]),
  dict(id="face-pull", name="Face pull", src="Face_Pull", groups=["back", "shoulders"], equip=["cable", "long band"], unit="kg", step=1, upper=True, back=True, shoulder=True,
       cues=["Rope at face height, thumbs pointing back", "Pull towards your eyes, elbows high and wide", "Squeeze between your shoulder blades"],
       mistakes=["Going too heavy and leaning back", "Elbows dropping low"]),
  dict(id="db-row", name="Single-arm dumbbell row", src="One-Arm_Dumbbell_Row", groups=["back"], equip=["dumbbells"], unit="kg", step=1, upper=True, shoulder=True,
       cues=["Hand and knee on a bench, flat back", "Pull the dumbbell to your hip, not your chest", "Lower slowly, feel the stretch"],
       mistakes=["Twisting your body to lift", "Shrugging the shoulder up to the ear"]),
  dict(id="straight-arm-pulldown", name="Straight-arm pulldown", src="Straight-Arm_Pulldown", groups=["back"], equip=["cable"], unit="kg", step=1, upper=True, back=True,
       cues=["Arms nearly straight, soft elbows", "Sweep the bar down to your thighs", "Ribs down, don't arch"],
       mistakes=["Bending elbows into a pushdown", "Arching the lower back"]),
  dict(id="reverse-fly", name="Reverse fly", src="Reverse_Flyes", groups=["back", "shoulders"], equip=["dumbbells"], unit="kg", step=1, upper=True, back=False, shoulder=True,
       cues=["Hinge forward, flat back, light dumbbells", "Open arms out wide like wings", "Squeeze shoulder blades together"],
       mistakes=["Going too heavy", "Swinging the weights"]),
  dict(id="rear-delt-fly", name="Cable rear delt fly", src="Cable_Rear_Delt_Fly", groups=["back", "shoulders"], equip=["cable"], unit="kg", step=1, upper=True, back=True, shoulder=True,
       cues=["Cross the cables, arms at shoulder height", "Pull out wide with soft elbows", "Slow on the way back"],
       mistakes=["Shrugging", "Too much weight"]),
  dict(id="band-pull-apart", name="Band pull-apart", src="Band_Pull_Apart", groups=["back", "shoulders"], equip=["long band"], unit="", upper=True, back=True, shoulder=True,
       cues=["Arms straight out in front at shoulder height", "Pull the band apart until it touches your chest", "Shoulders down, squeeze shoulder blades"],
       mistakes=["Shrugging the shoulders up", "Bending the elbows a lot"]),
  dict(id="band-row", name="Band row", src=None, groups=["back"], equip=["long band"], unit="", upper=True, back=True, shoulder=True,
       steps=["Sit tall with legs out straight and loop a long band around your feet (or anchor it to a door at chest height).", "Hold the ends with arms straight, palms facing each other.", "Pull your elbows back past your ribs, squeezing your shoulder blades together.", "Slowly let your arms straighten again."],
       cues=["Sit tall, chest proud", "Elbows back, squeeze shoulder blades", "Slow on the way back"],
       mistakes=["Leaning back to help", "Shrugging up to the ears"]),
  dict(id="back-extension", name="Back extension (45 degree)", src="Hyperextensions_Back_Extensions", groups=["back", "glutes"], equip=["machine"], unit="kg", step=2.5,
       cues=["Pad just below your hip bones", "Round down slowly, then lift by squeezing glutes", "Stop when your body is in a straight line"],
       mistakes=["Over-arching at the top", "Swinging up fast"]),
  dict(id="superman", name="Superman", src="Superman", groups=["back"], equip=["bodyweight"], unit="", back=True,
       cues=["Lie face down, arms forward", "Lift arms and legs a few centimetres", "Look at the floor, hold 2 seconds"],
       mistakes=["Cranking the neck up", "Lifting so high the lower back pinches"]),

  # ---------------- Triceps ----------------
  dict(id="tricep-pushdown", name="Cable tricep pushdown", src="Triceps_Pushdown_-_Rope_Attachment", groups=["triceps"], equip=["cable"], unit="kg", step=1, upper=True, back=True, shoulder=True,
       cues=["Elbows pinned to your sides", "Push down until arms are straight, spread the rope at the bottom", "Only your forearms move"],
       mistakes=["Elbows drifting forward", "Leaning over the bar to push with bodyweight"]),
  dict(id="tricep-kickback", name="Single-arm tricep kickback (cable or dumbbell)", src="Tricep_Dumbbell_Kickback", groups=["triceps"], equip=["cable", "dumbbells"], unit="kg", step=1, upper=True, back=True, shoulder=True,
       cues=["Hinge forward, upper arm parallel to the floor", "Straighten the arm behind you and squeeze", "Upper arm stays still the whole time"],
       mistakes=["Swinging the upper arm", "Going too heavy so form breaks"]),
  dict(id="overhead-tricep", name="Overhead cable tricep extension", src="Cable_Rope_Overhead_Triceps_Extension", groups=["triceps"], equip=["cable"], unit="kg", step=1, upper=True,
       cues=["Face away from the cable, rope behind your head", "Elbows point forward and stay close", "Straighten arms overhead, stretch slowly back"],
       mistakes=["Elbows flaring out wide", "Arching the lower back"]),
  dict(id="db-overhead-tricep", name="Dumbbell overhead tricep extension", src="Dumbbell_One-Arm_Triceps_Extension", groups=["triceps"], equip=["dumbbells"], unit="kg", step=1, upper=True,
       cues=["Sit tall, dumbbell overhead", "Lower behind your head, elbow points up", "Straighten without moving the upper arm"],
       mistakes=["Elbow drifting out", "Going too heavy"]),
  dict(id="band-pushdown", name="Band tricep pushdown", src=None, groups=["triceps"], equip=["long band"], unit="", upper=True, back=True, shoulder=True,
       steps=["Loop a long band over a door top or high anchor and hold the ends at chest height.", "Pin your elbows to your sides.", "Push down until your arms are straight and squeeze the backs of your arms.", "Let your hands come back up slowly to chest height."],
       cues=["Elbows glued to your sides", "Straighten fully and squeeze", "Slow on the way up"],
       mistakes=["Elbows moving forward", "Leaning into it"]),
  dict(id="bench-dips", name="Bench dips", src="Bench_Dips", groups=["triceps"], equip=["bodyweight"], unit="", upper=True, shoulder=False,
       cues=["Hands on the bench edge, fingers forward", "Bend elbows straight back, not out", "Only go down to about 90 degrees"],
       mistakes=["Going too deep, which strains the shoulders", "Shrugging up to the ears"]),
  dict(id="close-pushup", name="Close-grip push-up (knees ok)", src="Push-Ups_-_Close_Triceps_Position", groups=["triceps"], equip=["bodyweight"], unit="", upper=True,
       cues=["Hands under shoulders, elbows brush your sides", "Body in one straight line (knees down is fine)", "Push the floor away"],
       mistakes=["Hips sagging", "Elbows flaring out"]),

  # ---------------- Core ----------------
  dict(id="pallof", name="Pallof press", src="Pallof_Press", groups=["core"], equip=["cable", "long band"], unit="kg", step=1, back=True, shoulder=True,
       cues=["Stand side-on to the cable, feet hip-width", "Press hands straight out from your chest and hold 2 seconds", "Don't let the cable twist you, ribs down"],
       mistakes=["Rotating towards the cable", "Holding your breath"]),
  dict(id="dead-bug", name="Dead bug", src="Dead_Bug", groups=["core"], equip=["bodyweight"], unit="", back=True, shoulder=True,
       cues=["Lower back gently pressed into the floor", "Opposite arm and leg reach away slowly", "Breathe out as you reach"],
       mistakes=["Lower back lifting off the floor", "Moving too fast"]),
  dict(id="plank", name="Plank", src="Plank", groups=["core"], equip=["bodyweight"], unit="", reps_label="sec", back=True,
       cues=["Elbows under shoulders", "Squeeze glutes, ribs down, body in a straight line", "Breathe normally"],
       mistakes=["Hips sagging or piking up", "Holding your breath"]),
  dict(id="side-plank", name="Side plank", src="Side_Bridge", groups=["core"], equip=["bodyweight"], unit="", reps_label="sec", back=True,
       cues=["Elbow under shoulder, hips stacked", "Lift hips so your body is a straight line", "Knees down is a fine easier option"],
       mistakes=["Hips sagging towards the floor", "Rolling forwards"]),
  dict(id="hundred", name="The hundred (Pilates)", src=None, groups=["core"], equip=["bodyweight"], unit="", reps_label="pumps", back=True,
       steps=["Lie on your back, knees bent up to tabletop (or legs straight up for harder).", "Lift your head and shoulders, arms long by your sides just off the floor.", "Pump your arms up and down in small movements: breathe in for 5 pumps, out for 5 pumps.", "Continue to 100 pumps, or as many as you can with good form."],
       cues=["Chin slightly tucked, look at your tummy", "Lower back stays heavy on the mat", "Small, quick arm pumps with steady breathing"],
       mistakes=["Straining the neck", "Lower back arching off the mat"]),
  dict(id="single-leg-stretch", name="Single-leg stretch (Pilates)", src=None, groups=["core"], equip=["bodyweight"], unit="", back=True,
       steps=["Lie on your back, lift head and shoulders, both knees in to tabletop.", "Hug one knee in while the other leg reaches long at about 45 degrees.", "Switch legs smoothly, like slow bicycle pedalling.", "Count one rep for each side."],
       cues=["Head and shoulders stay lifted", "Lower back pressed down", "Reach the long leg away, toes pointed"],
       mistakes=["Leg too low so the back arches", "Pulling on the neck"]),
  dict(id="bird-dog", name="Bird dog", src=None, groups=["core", "back"], equip=["bodyweight"], unit="", back=True, shoulder=True,
       steps=["Start on all fours, hands under shoulders, knees under hips.", "Reach one arm forward and the opposite leg back until both are level with your body.", "Hold for 2 seconds, keeping your hips square.", "Return slowly and switch sides."],
       cues=["Back flat like a table, hips square", "Reach long, not high", "Move slowly and steadily"],
       mistakes=["Hips rotating open", "Arching the lower back"]),
  dict(id="toe-taps", name="Toe taps (lying)", src=None, groups=["core"], equip=["bodyweight"], unit="", back=True,
       steps=["Lie on your back, legs up in tabletop (knees over hips, bent at 90 degrees).", "Press your lower back into the mat and breathe out.", "Slowly lower one foot to tap the floor, keeping the knee bent.", "Bring it back to tabletop and switch. Tap both feet together for a harder version."],
       cues=["Lower back stays heavy on the mat", "Move slowly, breathe out as the foot lowers", "Ribs down, deep tummy drawn in"],
       mistakes=["Back arching as the leg lowers", "Rushing and swinging the legs"]),
  dict(id="roller-pike", name="Foam roller pike", src=None, groups=["core"], equip=["other"], unit="", back=False, shoulder=False,
       steps=["Start in a high plank with your shins on a foam roller.", "Keeping legs straight, lift your hips up towards the ceiling so the roller rolls to your ankles.", "Pause at the top, then lower slowly back to plank."],
       cues=["Hands under shoulders, push the floor away", "Lift from your lower tummy, not your arms", "Slow on the way down"],
       mistakes=["Hips sagging in the plank", "Bending the knees to cheat"]),
  dict(id="roller-knee-tuck", name="Foam roller knee tuck", src=None, groups=["core"], equip=["other"], unit="", back=False, shoulder=False,
       steps=["Start in a high plank with your shins on a foam roller.", "Pull both knees in towards your chest so the roller rolls under your feet.", "Push your legs back out to a straight plank. For single knee tucks, bring one knee in at a time."],
       cues=["Round your back slightly as the knees come in", "Keep shoulders over wrists", "Control the roll out"],
       mistakes=["Hips dropping at the end", "Moving too fast"]),
  dict(id="reverse-crunch", name="Reverse crunch", src="Reverse_Crunch", groups=["core"], equip=["bodyweight"], unit="", back=True,
       cues=["Knees bent, curl hips off the floor", "Use your lower tummy, not momentum", "Lower slowly"],
       mistakes=["Swinging the legs", "Pulling on the neck"]),
  dict(id="cable-crunch", name="Cable crunch", src="Cable_Crunch", groups=["core"], equip=["cable"], unit="kg", step=2.5,
       cues=["Kneel facing the cable, rope by your head", "Curl ribs towards hips", "Hips stay still"],
       mistakes=["Sitting back with the hips", "Pulling with the arms"]),
  dict(id="russian-twist", name="Russian twist", src="Russian_Twist", groups=["core"], equip=["bodyweight", "dumbbells"], unit="", back=False,
       cues=["Sit tall, lean back slightly", "Rotate from your ribs, not just your arms", "Feet down is easier and fine"],
       mistakes=["Rounding the lower back", "Going too fast"]),
  dict(id="mountain-climbers", name="Mountain climbers", src="Mountain_Climbers", groups=["core"], equip=["bodyweight"], unit="",
       cues=["Hands under shoulders, plank position", "Drive knees in one at a time", "Keep hips low and steady"],
       mistakes=["Hips piking up", "Bouncing"]),

  # ---------------- Shoulders ----------------
  dict(id="lateral-raise", name="Lateral raise", src="Side_Lateral_Raise", groups=["shoulders"], equip=["dumbbells"], unit="kg", step=1, upper=True,
       cues=["Light dumbbells, soft elbows", "Raise out to the side to shoulder height", "Lead with elbows, lower slowly"],
       mistakes=["Shrugging up", "Swinging the weights"]),
  dict(id="band-lateral-raise", name="Band lateral raise", src="Lateral_Raise_-_With_Bands", groups=["shoulders"], equip=["long band"], unit="", upper=True,
       cues=["Stand on the band", "Raise out to shoulder height", "Control on the way down"],
       mistakes=["Shrugging", "Leaning to the side"]),
  dict(id="db-shoulder-press", name="Dumbbell shoulder press", src="Dumbbell_Shoulder_Press", groups=["shoulders", "triceps"], equip=["dumbbells"], unit="kg", step=1, upper=True,
       cues=["Sit tall, back supported", "Press up and slightly in, don't lock elbows hard", "Ribs down, no arching"],
       mistakes=["Arching the back", "Going too heavy too soon"]),

  # ---------------- Mobility / posture ----------------
  dict(id="childs-pose", name="Child's pose", src="Childs_Pose", groups=["mobility"], equip=["bodyweight"], unit="", reps_label="sec", back=True, shoulder=True,
       cues=["Knees wide, big toes together", "Sit hips back to heels", "Breathe slowly into your back"],
       mistakes=["Forcing it", "Holding your breath"]),
  dict(id="cat-cow", name="Cat-cow", src="Cat_Stretch", groups=["mobility"], equip=["bodyweight"], unit="", back=True, shoulder=True,
       cues=["On all fours", "Round up slowly, then let the belly drop", "Move with your breath"],
       mistakes=["Rushing", "Forcing the end range"]),
  dict(id="pigeon", name="Pigeon pose", src=None, groups=["mobility"], equip=["bodyweight"], unit="", reps_label="sec", back=True,
       steps=["From all fours, bring one knee forward behind your wrist, shin angled across.", "Slide the other leg straight back.", "Square your hips and lower your chest over the front leg as far as is comfortable.", "Hold and breathe, then switch sides. Use a cushion under the hip if needed."],
       cues=["Hips square", "Ease in slowly", "Cushion under the hip is fine"],
       mistakes=["Forcing the knee", "Twisting the hips"]),
  dict(id="chin-tucks", name="Chin tucks", src=None, groups=["mobility"], equip=["bodyweight"], unit="", back=True, shoulder=True,
       steps=["Sit or stand tall looking straight ahead.", "Slide your chin straight back, making a double chin.", "Hold 3 seconds, then relax.", "Repeat 10 times."],
       cues=["Slide straight back, don't nod down", "Keep eyes level", "Gentle, not forced"],
       mistakes=["Tipping the head down", "Pushing too hard"]),
  dict(id="doorway-stretch", name="Doorway chest stretch", src=None, groups=["mobility"], equip=["bodyweight"], unit="", reps_label="sec", back=True,
       steps=["Stand in a doorway with forearms on the frame, elbows at shoulder height.", "Step one foot through until you feel a stretch across your chest.", "Hold 30 seconds, breathing slowly.", "Repeat twice."],
       cues=["Elbows at shoulder height", "Gentle stretch, no pain", "Ribs down, don't arch"],
       mistakes=["Leaning too far", "Shrugging"]),
  dict(id="towel-thoracic", name="Upper back over a rolled towel", src=None, groups=["mobility"], equip=["bodyweight"], unit="", reps_label="sec", back=True,
       steps=["Roll up a bath towel and lie on your back with it across your upper back, under your shoulder blades.", "Support your head with your hands or a pillow.", "Let your upper back relax over the towel, arms out wide or overhead.", "Breathe slowly for 1-2 minutes. Move the towel up a little and repeat."],
       cues=["Relax and breathe", "Support your head", "Keep the towel under the upper back, not the lower back"],
       mistakes=["Placing it under the lower back", "Forcing the stretch"]),
]

MUSCLE_NAMES = {"quadriceps": "Quads", "hamstrings": "Hamstrings", "glutes": "Glutes", "calves": "Calves", "abductors": "Outer hips",
  "adductors": "Inner thighs", "lats": "Lats", "middle back": "Mid back", "lower back": "Lower back", "traps": "Traps",
  "triceps": "Triceps", "biceps": "Biceps", "shoulders": "Shoulders", "chest": "Chest", "abdominals": "Abs"}
HOME_EQUIP = {"dumbbells", "mini band", "long band", "bodyweight"}

os.makedirs(os.path.join(OUT, "ex-img"), exist_ok=True)
out = []
for e in E:
    src = DB.get(e["src"]) if e.get("src") else None
    if e.get("src") and not src: sys.exit("missing " + e["src"])
    muscles = []
    if src:
        muscles = [MUSCLE_NAMES.get(m, m.title()) for m in src["primaryMuscles"]] + \
                  [MUSCLE_NAMES.get(m, m.title()) + " (helper)" for m in src["secondaryMuscles"]]
    else:
        muscles = [g.title() for g in e["groups"]]
    imgs = []
    if src:
        for i, p in enumerate(src["images"][:2]):
            fn = f"{e['id']}-{i}.jpg"
            path = os.path.join(OUT, "ex-img", fn)
            if not os.path.exists(path):
                raw = urllib.request.urlopen(IMG_BASE + p, timeout=30).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                im.thumbnail((420, 420))
                im.save(path, "JPEG", quality=68, optimize=True, progressive=True)
            imgs.append("ex-img/" + fn)
    rec = {
        "id": e["id"], "name": e["name"], "groups": e["groups"], "equip": e["equip"],
        "unit": e.get("unit", ""), "step": e.get("step", 2.5 if e.get("unit") else 0),
        "repsLabel": e.get("reps_label", "reps"),
        "backFriendly": bool(e.get("back")), "shoulderFriendly": bool(e.get("shoulder")), "upper": bool(e.get("upper")),
        "muscles": muscles, "images": imgs,
        "steps": [undash(t) for t in (e.get("steps") or (src["instructions"] if src else []))],
        "cues": e["cues"], "mistakes": e["mistakes"],
        "source": "free-exercise-db" if src else "Life Hub",
    }
    # Equipment that works at home too (e.g. bulgarian split squat with dumbbells)
    rec["where"] = "both" if (set(e["equip"]) & HOME_EQUIP and set(e["equip"]) - HOME_EQUIP) else ("home" if set(e["equip"]) <= HOME_EQUIP else "gym")
    out.append(rec)

js = """// =====================================================================
// EXERCISE LIBRARY
// Names, photos and step-by-step instructions come from the free,
// public domain "free-exercise-db" (github.com/yuhonas/free-exercise-db).
// Form cues, common mistakes and the back/shoulder-friendly tags are
// written for you. Photos are stored in the ex-img folder so they work offline.
//
// Fields: groups = what it counts toward in your weekly set targets
//         equip  = equipment needed, where = gym, home or both
//         unit   = what the weight box means ("" = no weight)
//         step   = how much to add when you go up
// =====================================================================
const EXERCISES = """ + json.dumps(out, indent=1, ensure_ascii=False) + ";\n"
open(os.path.join(OUT, "exercises.js"), "w").write(js)
total = sum(os.path.getsize(os.path.join(OUT, "ex-img", f)) for f in os.listdir(os.path.join(OUT, "ex-img")))
print(len(out), "exercises,", len(os.listdir(os.path.join(OUT, "ex-img"))), "images,", round(total / 1024), "KB")
