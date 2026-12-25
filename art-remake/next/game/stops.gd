extends RefCounted
# Same order as Round.STALLS. Shared by the doors, HUD and campus plan.
const COLORS=[Color("6fdc9b"),Color("72c6ff"),Color("ff8877"),Color("e9b0ff"),Color("ffbf51"),Color("61e1d8")]
const EN=["Library","Science lab","Café","Lecture hall","Games room","Court"]
const DAR=["Mektaba","Labo","9hwa","Amphi","Salle de jeux","Terrain"]

static func label(i,darija):
	return DAR[i] if darija else EN[i]

