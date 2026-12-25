"""Static exercise metadata used to validate coach annotations and serve the library."""

EXERCISES = [
    {"id": "squat", "name": "Bodyweight squat", "muscle_group": "Lower body", "description": "Sit the hips back, keep the whole foot planted, and stand without rushing."},
    {"id": "goblet-squat", "name": "Goblet squat", "muscle_group": "Lower body", "description": "Hold one weight close to the chest and squat with a steady torso."},
    {"id": "deadlift", "name": "Barbell deadlift", "muscle_group": "Posterior chain", "description": "Brace, keep the bar close, and stand by driving through the floor."},
    {"id": "romanian-deadlift", "name": "Romanian deadlift", "muscle_group": "Posterior chain", "description": "Push the hips back with a soft knee bend and keep the weight near the legs."},
    {"id": "forward-lunge", "name": "Forward lunge", "muscle_group": "Lower body", "description": "Step forward, lower under control, and keep the front knee aligned over the foot."},
    {"id": "glute-bridge", "name": "Glute bridge", "muscle_group": "Glutes", "description": "Press through the feet and lift the hips without arching the lower back."},
    {"id": "calf-raise", "name": "Standing calf raise", "muscle_group": "Lower leg", "description": "Rise onto the toes, pause briefly, and lower through a comfortable range."},
    {"id": "push-up", "name": "Push-up", "muscle_group": "Chest and arms", "description": "Keep the body in one line and lower with elbows angled slightly back."},
    {"id": "bench-press", "name": "Barbell bench press", "muscle_group": "Chest", "description": "Keep shoulder blades set and lower the bar with control; use a spotter for heavy sets."},
    {"id": "incline-dumbbell-press", "name": "Incline dumbbell press", "muscle_group": "Chest", "description": "Press the dumbbells upward from a stable incline bench without locking forcefully."},
    {"id": "overhead-press", "name": "Standing overhead press", "muscle_group": "Shoulders", "description": "Brace the trunk and press overhead in a controlled path."},
    {"id": "lateral-raise", "name": "Dumbbell lateral raise", "muscle_group": "Shoulders", "description": "Raise light weights out to the sides with a soft elbow and no swing."},
    {"id": "triceps-extension", "name": "Cable triceps extension", "muscle_group": "Arms", "description": "Keep elbows near the torso and extend the arms smoothly."},
    {"id": "bicep-curl", "name": "Dumbbell biceps curl", "muscle_group": "Arms", "description": "Keep the upper arms steady while curling and lowering the weights."},
    {"id": "bent-over-row", "name": "Bent-over row", "muscle_group": "Back", "description": "Hinge at the hips, keep the back steady, and pull the weight toward the ribs."},
    {"id": "lat-pulldown", "name": "Lat pulldown", "muscle_group": "Back", "description": "Pull the bar toward the upper chest while keeping the torso tall."},
    {"id": "seated-cable-row", "name": "Seated cable row", "muscle_group": "Back", "description": "Sit tall, draw the handle toward the torso, and return slowly."},
    {"id": "plank", "name": "Forearm plank", "muscle_group": "Core", "description": "Keep a straight line from shoulders to ankles and breathe steadily."},
    {"id": "side-plank", "name": "Side plank", "muscle_group": "Core", "description": "Stack or stagger the feet and keep the hips lifted in line with the body."},
    {"id": "crunch", "name": "Crunch", "muscle_group": "Core", "description": "Curl the shoulders gently off the floor without pulling the neck."},
    {"id": "bicycle-crunch", "name": "Bicycle crunch", "muscle_group": "Core", "description": "Move slowly and rotate the torso rather than pulling the elbows toward the knees."},
    {"id": "lying-leg-raise", "name": "Lying leg raise", "muscle_group": "Core", "description": "Lower the legs only as far as the lower back can stay comfortable."},
    {"id": "mountain-climber", "name": "Mountain climber", "muscle_group": "Core and conditioning", "description": "Hold a steady plank and alternate knee drives at a manageable pace."},
    {"id": "jumping-jack", "name": "Jumping jack", "muscle_group": "Warm-up", "description": "Step or hop the feet out as the arms rise, then return under control."},
]

EXERCISE_BY_ID = {exercise["id"]: exercise for exercise in EXERCISES}
