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
  { date: "2026-11-27", part: 3, topic: "Work and leadership", q: ["What are the benefits of working for large companies?", "Is it a good thing to move from one job to another?", "Why do some people consider it a good thing to change jobs frequently?", "Do you think it is too impersonal to work for large companies?"] },
  { date: "2026-11-27", part: 3, topic: "Business", q: ["What do you think about the impact of globalisation on large businesses? Is it positive or negative?", "Do you think small businesses will fall behind bigger international companies and fail to succeed?"] },
  { date: "2026-11-28", part: 2, topic: "People", q: "Describe a person who taught you a skill.",
    says: ["who this person is", "what this person taught you", "how they taught you", "and explain why you think it was important."] },
  { date: "2026-11-28", part: 3, topic: "Education and learning", q: ["Is it important for people to learn new skills throughout their lives?", "At what age does it become difficult for people to master new skills?", "Is it hard for older people to learn new skills?", "How can people know what steps to take when they want to learn something new?", "What practical skills can young people teach older people?", "What skills can younger people learn from older people?", "Do you think playing computer games can help people develop useful skills?", "Where can people learn practical skills?", "Who would you prefer to learn a skill from: friends, teachers or parents?"] },
  { date: "2026-11-29", part: 3, topic: "Education and learning", q: ["Why do some children find their teachers boring?", "Why do children often listen to elderly people?"] },
  { date: "2026-11-29", part: 3, topic: "Rules and laws", q: ["Why are rules important?", "Why do teachers establish so many rules at school?", "What kind of people wear uniforms?", "What is the importance of wearing a uniform?", "What kinds of rules are common in a workplace?"] },
  { date: "2026-11-29", part: 3, topic: "Friendship and relationships", q: ["What is the difference between having older friends and younger friends?", "Why do some people think friendship is more important than other relationships?", "Why do people sometimes stop talking to their friends?"] },
  { date: "2026-12-13", part: 1, topic: "Work and studies", q: ["Do you work or are you a student?", "What do you enjoy most about your studies?"] },
  { date: "2026-12-13", part: 1, topic: "Headphones", q: ["Do you often wear headphones?", "In what situations do you usually use headphones?"] },
  { date: "2026-12-13", part: 2, topic: "People", q: "Describe a person who is very good at learning languages.",
    says: ["who this person is", "what languages they speak", "how they learn these languages", "and explain why you think they are so good at learning languages."] },
  { date: "2026-12-13", part: 3, topic: "Learning languages", q: ["Does being multilingual affect a person's sense of identity?", "What are the main advantages of learning a foreign language at an early age?", "Why do some people find it more difficult to learn a new language than others?", "How has technology changed the way people learn foreign languages today?"] },
];
