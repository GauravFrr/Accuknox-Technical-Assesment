import requests
import matplotlib.pyplot as plt #IS A LIB TO CREATE CHARTS

SCORES_URL = "https://raw.githubusercontent.com/GauravFrr/Accuknox-Technical-Assesment/refs/heads/main/scores.json" # assumed data: [{"name": str, "score": number}]
SAMPLE = [{"name": "Asha", "score": 78}, {"name": "Ravi", "score": 85},
          {"name": "Meena", "score": 92}, {"name": "Karan", "score": 64}]

def get_scores():
    try:
        r = requests.get(SCORES_URL, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        print("API UNREACHABLE, using sample data ")
        return SAMPLE

data = get_scores()
names = [s["name"] for s in data]
scores = [s["score"] for s in data]

avg = sum(scores) / len(scores)
print(f"Average Score: {avg:.2f}")

plt.bar(names, scores)
plt.axhline(avg, color="red", linestyle="--", label=f"Average {avg:.1f}")

plt.xlabel("Student"); plt.ylabel("Score"); plt.title("Test Scores")
plt.legend(); plt.tight_layout()

plt.savefig("scores.png")
plt.show()