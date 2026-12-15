"""Write backend/data/benchmark.json from the labelled cases below.

Each case has one source passage and three claims about it: one supported,
one partial (a true core with an invented detail) and one unsupported.
All passages are invented for this project. No real document is reproduced.
"""
import json
from pathlib import Path

CASES = [
    ("The library opens at 8 in the morning on weekdays and closes at 10 at night. "
     "Members can borrow up to six books for three weeks.",
     "Members may borrow six books for three weeks.",
     "Members may borrow six books for three weeks and reserve study rooms online.",
     "The library runs a free cafe for members on the ground floor."),
    ("The ferry to the island leaves the harbour every 45 minutes. "
     "A return ticket costs 18 dollars for adults and 9 dollars for children.",
     "An adult return ticket on the ferry costs 18 dollars.",
     "An adult return ticket costs 18 dollars and includes a guided island tour.",
     "The ferry carries cars and trucks across to the island."),
    ("Our team shipped the new checkout page in March. "
     "Cart abandonment fell from 41 percent to 33 percent in the first month.",
     "Cart abandonment dropped to 33 percent after the new checkout page shipped.",
     "Cart abandonment fell to 33 percent and revenue doubled in the first month.",
     "The checkout page now supports payment in twelve currencies."),
    ("The museum holds 24000 photographs dating from 1890 to 1975. "
     "The oldest photograph shows the harbour in winter.",
     "The museum collection includes 24000 photographs.",
     "The museum holds 24000 photographs and lends them to schools each term.",
     "Visitors can print copies of any photograph for five dollars."),
    ("Rainfall in the valley reached 112 millimetres in November. "
     "Farmers delayed planting until the soil dried in early December.",
     "November rainfall in the valley was 112 millimetres.",
     "Rainfall reached 112 millimetres and flooded three villages in November.",
     "The valley recorded its hottest November in fifty years."),
    ("The clinic offers vaccination appointments on Tuesday and Thursday mornings. "
     "Patients should bring their health card to every visit.",
     "Vaccination appointments run on Tuesday and Thursday mornings.",
     "Vaccination appointments run on Tuesday mornings and walk in patients are welcome.",
     "The clinic provides free dental checkups for children under twelve."),
    ("The software update fixes a crash when exporting large files. "
     "It also reduces startup time from nine seconds to four seconds.",
     "The update cuts startup time to four seconds.",
     "The update cuts startup time to four seconds and adds dark mode support.",
     "The update is available for phones and tablets this week."),
    ("The marathon route passes through five neighbourhoods and finishes at the stadium. "
     "About 8000 runners took part last year.",
     "Roughly 8000 runners joined the marathon last year.",
     "About 8000 runners took part and the winner finished in two hours.",
     "The marathon winner received a prize of 50000 dollars."),
    ("The orchard grows apples, pears and plums on 14 hectares. "
     "Harvest season runs from late August to early October.",
     "The orchard covers 14 hectares of apples, pears and plums.",
     "The orchard grows apples on 14 hectares and sells cider at the farm shop.",
     "The orchard employs forty seasonal workers from abroad."),
    ("Students in the course build two projects and sit one final exam. "
     "The exam counts for 40 percent of the final grade.",
     "The final exam is worth 40 percent of the course grade.",
     "The final exam counts for 40 percent and students may use calculators.",
     "The course is taught entirely online with recorded lectures."),
    ("The bridge was completed in 1962 and spans 480 metres across the river. "
     "It carries two lanes of traffic in each direction.",
     "The bridge spans 480 metres and was completed in 1962.",
     "The bridge spans 480 metres and charges a toll of two dollars per car.",
     "Engineers plan to widen the bridge to six lanes next year."),
    ("The bakery sells sourdough loaves baked each morning at 5. "
     "Unsold bread is donated to the community kitchen in the evening.",
     "Unsold bread from the bakery goes to the community kitchen.",
     "Unsold bread is donated each evening and the bakery also runs baking classes.",
     "The bakery won a national award for its croissants last spring."),
    ("The telescope captured images of a comet passing 60 million kilometres from Earth. "
     "Astronomers tracked the comet for eleven nights.",
     "Astronomers tracked the comet for eleven nights.",
     "Astronomers tracked the comet for eleven nights using three telescopes in Chile.",
     "The comet will return to the inner solar system in 40 years."),
    ("The hotel has 86 rooms, a swimming pool and a small gym. "
     "Breakfast is served from 6 until 10 in the morning.",
     "Breakfast at the hotel is served until 10 in the morning.",
     "The hotel has 86 rooms and offers free airport transfers for guests.",
     "The hotel restaurant serves dinner until midnight every night."),
    ("The committee approved the budget of 2 million dollars for road repairs. "
     "Work begins in April and should finish before winter.",
     "Road repairs received a budget of 2 million dollars.",
     "The committee approved 2 million dollars and hired twelve new engineers.",
     "Residents voted against the road repair plan in a referendum."),
    ("The novel follows a sailor who crosses the Atlantic alone in 1934. "
     "It won the city literature prize the year after publication.",
     "The novel is about a sailor crossing the Atlantic alone in 1934.",
     "The novel follows a sailor in 1934 and was adapted into a film in 1960.",
     "The author wrote the novel while living in a lighthouse."),
    ("The factory produces 1200 bicycles each week. "
     "Most frames are painted blue, black or silver.",
     "The factory makes 1200 bicycles per week.",
     "The factory produces 1200 bicycles weekly and exports half to Europe.",
     "Workers at the factory receive a bonus every December."),
    ("The river survey found 34 fish species between the dam and the coast. "
     "Two species had not been recorded in the river for twenty years.",
     "The survey recorded 34 fish species in the river.",
     "The survey found 34 fish species and recommended closing the dam.",
     "Fishing in the river is banned during the breeding season."),
    ("The conference attracted 650 delegates from 28 countries. "
     "Workshops covered data privacy, robotics and climate modelling.",
     "Delegates from 28 countries attended the conference.",
     "The conference drew 650 delegates and published its proceedings online.",
     "The next conference will be held in Singapore in June."),
    ("The charity delivered food parcels to 900 families during the flood. "
     "Volunteers worked from a warehouse near the station.",
     "Food parcels reached 900 families during the flood.",
     "The charity helped 900 families and raised 300000 dollars in donations.",
     "The charity plans to open offices in three more cities."),
    ("The train journey from the capital to the coast takes three hours. "
     "Trains depart every hour from platform four.",
     "Trains to the coast leave every hour from platform four.",
     "The train journey takes three hours and includes a dining car service.",
     "Passengers can buy discounted tickets through the mobile app."),
    ("The study followed 420 adults for five years. "
     "Participants who walked daily had lower blood pressure on average.",
     "The study tracked 420 adults over five years.",
     "Daily walkers had lower blood pressure and slept two hours longer.",
     "The researchers recommend walking ten thousand steps every day."),
    ("The gallery exhibition shows paintings by six local artists. "
     "Entry is free for visitors under eighteen.",
     "Six local artists have paintings in the gallery exhibition.",
     "The exhibition shows six artists and runs until the end of September.",
     "The gallery sells prints of the paintings in its shop."),
    ("The wind farm generates enough electricity for 30000 homes. "
     "Its turbines stand 90 metres tall along the ridge.",
     "The wind farm can power 30000 homes.",
     "The turbines stand 90 metres tall and were built by a Danish company.",
     "Local residents receive discounted electricity from the wind farm."),
]

LABELS = ("supported", "partial", "unsupported")


def main() -> None:
    rows = []
    for i, case in enumerate(CASES):
        source, claims = case[0], case[1:]
        for label, claim in zip(LABELS, claims):
            rows.append({"id": f"{i + 1:02d}-{label}", "source": source,
                         "claim": claim, "label": label})
    path = Path(__file__).resolve().parents[1] / "data" / "benchmark.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
    print(f"wrote {len(rows)} labelled claims to {path}")


if __name__ == "__main__":
    main()
