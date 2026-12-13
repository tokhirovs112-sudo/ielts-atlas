// Newly reported IELTS Speaking questions, read by pages/speaking.html.
// Add each new report at the END of the list. Nothing else needs changing:
//  - a new question is added to its topic (a new topic is created if the name is new),
//  - a question that is already on the site (same wording) only gets the newer date,
//  - the "Updated with questions reported up to …" note moves forward by itself.
//
// One entry per report:
//   date   "YYYY-MM-DD", the day the question was reported (October 2026 – September 2027)
//   part   1, 2 or 3
//   topic  topic name as shown on the site, e.g. "Hometown", "People", "Technology"
//   q      one question, or a list of questions on the same topic
//   says   Part 2 only: the "You should say" points of the cue card
//
// Examples (not real reports):
//   { date: "2027-01-06", part: 1, topic: "Hometown", q: ["Where is your hometown?", "Has it changed recently?"] },
//   { date: "2027-01-06", part: 2, topic: "People", q: "Describe a person who taught you something useful.",
//     says: ["who this person is", "what they taught you", "how they taught you", "and explain why it was useful."] },
//   { date: "2027-01-06", part: 3, topic: "Learning", q: ["Who are better teachers, parents or schools?"] },
//
// How to add reports: docs/SPEAKING-QUESTIONS.md
window.ENGLISITY_SPEAKING_REPORTS = [
];
