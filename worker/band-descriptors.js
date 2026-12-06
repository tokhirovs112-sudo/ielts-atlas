// IELTS band descriptors used by the AI checks (worker/writing-check.js, worker/speaking-check.js).
// Text taken from the public IELTS Writing Band Descriptors (updated May 2023) and Speaking Band Descriptors
// supplied by the site owner (ielts.org). Used only inside the marking instructions; not shown on the site.

const T1_TA = {
  9: "All the requirements of the task are fully and appropriately satisfied. There may be extremely rare lapses in content.",
  8: "The response covers all the requirements of the task appropriately, relevantly and sufficiently. Key features are skilfully selected, and clearly presented, highlighted and illustrated. There may be occasional omissions or lapses in content.",
  7: "The response covers the requirements of the task. The content is relevant and accurate – there may be a few omissions or lapses. The format is appropriate. Key features which are selected are covered and clearly highlighted but could be more fully or more appropriately illustrated or extended. It presents a clear overview, the data are appropriately categorised, and main trends or differences are identified.",
  6: "The response focuses on the requirements of the task and an appropriate format is used. Key features which are selected are covered and adequately highlighted. A relevant overview is attempted. Information is appropriately selected and supported using figures/data. Some irrelevant, inappropriate or inaccurate information may occur in areas of detail or when illustrating or extending the main points. Some details may be missing (or excessive) and further extension or illustration may be needed.",
  5: "The response generally addresses the requirements of the task. The format may be inappropriate in places. Key features which are selected are not adequately covered. The recounting of detail is mainly mechanical. There may be no data to support the description. There may be a tendency to focus on details (without referring to the bigger picture). The inclusion of irrelevant, inappropriate or inaccurate material in key areas detracts from the task achievement. There is limited detail when extending and illustrating the main points.",
  4: "The response is an attempt to address the task. Few key features have been selected. The format may be inappropriate. Key features which are presented may be irrelevant, repetitive, inaccurate or inappropriate.",
  3: "The response does not address the requirements of the task (possibly because of misunderstanding of the data/diagram/situation). Key features which are presented may be largely irrelevant. Limited information is presented, and this may be used repetitively.",
  2: "The content barely relates to the task.",
  1: "Responses of 20 words or fewer are rated at Band 1. The content is wholly unrelated to the task. Any copied rubric must be discounted."
};

const T2_TR = {
  9: "The prompt is appropriately addressed and explored in depth. A clear and fully developed position is presented which directly answers the question/s. Ideas are relevant, fully extended and well supported. Any lapses in content or support are extremely rare.",
  8: "The prompt is appropriately and sufficiently addressed. A clear and well-developed position is presented in response to the question/s. Ideas are relevant, well extended and supported. There may be occasional omissions or lapses in content.",
  7: "The main parts of the prompt are appropriately addressed. A clear and developed position is presented. Main ideas are extended and supported but there may be a tendency to over-generalise or there may be a lack of focus and precision in supporting ideas/material.",
  6: "The main parts of the prompt are addressed (though some may be more fully covered than others). An appropriate format is used. A position is presented that is directly relevant to the prompt, although the conclusions drawn may be unclear, unjustified or repetitive. Main ideas are relevant, but some may be insufficiently developed or may lack clarity, while some supporting arguments and evidence may be less relevant or inadequate.",
  5: "The main parts of the prompt are incompletely addressed. The format may be inappropriate in places. The writer expresses a position, but the development is not always clear. Some main ideas are put forward, but they are limited and are not sufficiently developed and/or there may be irrelevant detail. There may be some repetition.",
  4: "The prompt is tackled in a minimal way, or the answer is tangential, possibly due to some misunderstanding of the prompt. The format may be inappropriate. A position is discernible, but the reader has to read carefully to find it. Main ideas are difficult to identify and such ideas that are identifiable may lack relevance, clarity and/or support. Large parts of the response may be repetitive.",
  3: "No part of the prompt is adequately addressed, or the prompt has been misunderstood. No relevant position can be identified, and/or there is little direct response to the question/s. There are few ideas, and these may be irrelevant or insufficiently developed.",
  2: "The content is barely related to the prompt. No position can be identified. There may be glimpses of one or two ideas without development.",
  1: "Responses of 20 words or fewer are rated at Band 1. The content is wholly unrelated to the prompt. Any copied rubric must be discounted."
};

const CC = {
  9: "The message can be followed effortlessly. Cohesion is used in such a way that it very rarely attracts attention. Any lapses in coherence or cohesion are minimal. Paragraphing is skilfully managed.",
  8: "The message can be followed with ease. Information and ideas are logically sequenced, and cohesion is well managed. Occasional lapses in coherence and cohesion may occur. Paragraphing is used sufficiently and appropriately.",
  7: "Information and ideas are logically organised, and there is a clear progression throughout the response. (A few lapses may occur, but these are minor.) A range of cohesive devices including reference and substitution is used flexibly but with some inaccuracies or some over/under use. [Task 2] Paragraphing is generally used effectively to support overall coherence, and the sequencing of ideas within a paragraph is generally logical.",
  6: "Information and ideas are generally arranged coherently and there is a clear overall progression. Cohesive devices are used to some good effect but cohesion within and/or between sentences may be faulty or mechanical due to misuse, overuse or omission. The use of reference and substitution may lack flexibility or clarity and result in some repetition or error. [Task 2] Paragraphing may not always be logical and/or the central topic may not always be clear.",
  5: "Organisation is evident but is not wholly logical and there may be a lack of overall progression. Nevertheless, there is a sense of underlying coherence to the response. The relationship of ideas can be followed but the sentences are not fluently linked to each other. There may be limited/overuse of cohesive devices with some inaccuracy. The writing may be repetitive due to inadequate and/or inaccurate use of reference and substitution. [Task 2] Paragraphing may be inadequate or missing.",
  4: "Information and ideas are evident but not arranged coherently, and there is no clear progression within the response. Relationships between ideas can be unclear and/or inadequately marked. There is some use of basic cohesive devices, which may be inaccurate or repetitive. There is inaccurate use or a lack of substitution or referencing. [Task 2] There may be no paragraphing and/or no clear main topic within paragraphs.",
  3: "There is no apparent logical organisation. Ideas are discernible but difficult to relate to each other. There is minimal use of sequencers or cohesive devices. Those used do not necessarily indicate a logical relationship between ideas. There is difficulty in identifying referencing. [Task 2] Any attempts at paragraphing are unhelpful.",
  2: "There is little relevant message, or the entire response may be off-topic. There is little evidence of control of organisational features.",
  1: "Responses of 20 words or fewer are rated at Band 1. The writing fails to communicate any message and appears to be by a virtual non-writer."
};

const LR = {
  9: "Full flexibility and precise use are widely evident. A wide range of vocabulary is used accurately and appropriately with very natural and sophisticated control of lexical features. Minor errors in spelling and word formation are extremely rare and have minimal impact on communication.",
  8: "A wide resource is fluently and flexibly used to convey precise meanings. There is skilful use of uncommon and/or idiomatic items when appropriate, despite occasional inaccuracies in word choice and collocation. Occasional errors in spelling and/or word formation may occur, but have minimal impact on communication.",
  7: "The resource is sufficient to allow some flexibility and precision. There is some ability to use less common and/or idiomatic items. An awareness of style and collocation is evident, though inappropriacies occur. There are only a few errors in spelling and/or word formation and they do not detract from overall clarity.",
  6: "The resource is generally adequate and appropriate for the task. The meaning is generally clear in spite of a rather restricted range or a lack of precision in word choice. If the writer is a risk-taker, there will be a wider range of vocabulary used but higher degrees of inaccuracy or inappropriacy. There are some errors in spelling and/or word formation, but these do not impede communication.",
  5: "The resource is limited but minimally adequate for the task. Simple vocabulary may be used accurately but the range does not permit much variation in expression. There may be frequent lapses in the appropriacy of word choice and a lack of flexibility is apparent in frequent simplifications and/or repetitions. Errors in spelling and/or word formation may be noticeable and may cause some difficulty for the reader.",
  4: "The resource is limited and inadequate for or unrelated to the task. Vocabulary is basic and may be used repetitively. There may be inappropriate use of lexical chunks (e.g. memorised phrases, formulaic language and/or language from the input material). Inappropriate word choice and/or errors in word formation and/or in spelling may impede meaning.",
  3: "The resource is inadequate (which may be due to the response being significantly underlength). Possible over-dependence on input material or memorised language. Control of word choice and/or spelling is very limited, and errors predominate. These errors may severely impede meaning.",
  2: "The resource is extremely limited with few recognisable strings, apart from memorised phrases. There is no apparent control of word formation and/or spelling.",
  1: "Responses of 20 words or fewer are rated at Band 1. No resource is apparent, except for a few isolated words."
};

const GRA = {
  9: "A wide range of structures is used with full flexibility and control. Punctuation and grammar are used appropriately throughout. Minor errors are extremely rare and have minimal impact on communication.",
  8: "A wide range of structures is flexibly and accurately used. The majority of sentences are error-free, and punctuation is well managed. Occasional, non-systematic errors and inappropriacies occur, but have minimal impact on communication.",
  7: "A variety of complex structures is used with some flexibility and accuracy. Grammar and punctuation are generally well controlled, and error-free sentences are frequent. A few errors in grammar may persist, but these do not impede communication.",
  6: "A mix of simple and complex sentence forms is used but flexibility is limited. Examples of more complex structures are not marked by the same level of accuracy as in simple structures. Errors in grammar and punctuation occur, but rarely impede communication.",
  5: "The range of structures is limited and rather repetitive. Although complex sentences are attempted, they tend to be faulty, and the greatest accuracy is achieved on simple sentences. Grammatical errors may be frequent and cause some difficulty for the reader. Punctuation may be faulty.",
  4: "A very limited range of structures is used. Subordinate clauses are rare and simple sentences predominate. Some structures are produced accurately but grammatical errors are frequent and may impede meaning. Punctuation is often faulty or inadequate.",
  3: "Sentence forms are attempted, but errors in grammar and punctuation predominate (except in memorised phrases or those taken from the input material). This prevents most meaning from coming through. Length may be insufficient to provide evidence of control of sentence forms.",
  2: "There is little or no evidence of sentence forms (except in memorised phrases).",
  1: "Responses of 20 words or fewer are rated at Band 1. No rateable language is evident."
};

const S_FC = {
  9: "Fluent with only very occasional repetition or self-correction. Any hesitation that occurs is used only to prepare the content of the next utterance and not to find words or grammar. Speech is situationally appropriate and cohesive features are fully acceptable. Topic development is fully coherent and appropriately extended.",
  8: "Fluent with only very occasional repetition or self-correction. Hesitation may occasionally be used to find words or grammar, but most will be content related. Topic development is coherent, appropriate and relevant.",
  7: "Able to keep going and readily produce long turns without noticeable effort. Some hesitation, repetition and/or self-correction may occur, often mid-sentence and indicate problems with accessing appropriate language. However, these will not affect coherence. Flexible use of spoken discourse markers, connectives and cohesive features.",
  6: "Able to keep going and demonstrates a willingness to produce long turns. Coherence may be lost at times as a result of hesitation, repetition and/or self-correction. Uses a range of spoken discourse markers, connectives and cohesive features though not always appropriately.",
  5: "Usually able to keep going, but relies on repetition and self-correction to do so and/or on slow speech. Hesitations are often associated with mid-sentence searches for fairly basic lexis and grammar. Overuse of certain discourse markers, connectives and other cohesive features. More complex speech usually causes disfluency but simpler language may be produced fluently.",
  4: "Unable to keep going without noticeable pauses. Speech may be slow with frequent repetition. Often self-corrects. Can link simple sentences but often with repetitious use of connectives. Some breakdowns in coherence.",
  3: "Frequent, sometimes long, pauses occur while candidate searches for words. Limited ability to link simple sentences and go beyond simple responses to questions. Frequently unable to convey basic message.",
  2: "Lengthy pauses before nearly every word. Isolated words may be recognisable but speech is of virtually no communicative significance.",
  1: "Essentially none. Speech is totally incoherent."
};
const S_LR = {
  9: "Total flexibility and precise use in all contexts. Sustained use of accurate and idiomatic language.",
  8: "Wide resource, readily and flexibly used to discuss all topics and convey precise meaning. Skilful use of less common and idiomatic items despite occasional inaccuracies in word choice and collocation. Effective use of paraphrase as required.",
  7: "Resource flexibly used to discuss a variety of topics. Some ability to use less common and idiomatic items and an awareness of style and collocation is evident though inappropriacies occur. Effective use of paraphrase as required.",
  6: "Resource sufficient to discuss topics at length. Vocabulary use may be inappropriate but meaning is clear. Generally able to paraphrase successfully.",
  5: "Resource sufficient to discuss familiar and unfamiliar topics but there is limited flexibility. Attempts paraphrase but not always with success.",
  4: "Resource sufficient for familiar topics but only basic meaning can be conveyed on unfamiliar topics. Frequent inappropriacies and errors in word choice. Rarely attempts paraphrase.",
  3: "Resource limited to simple vocabulary used primarily to convey personal information. Vocabulary inadequate for unfamiliar topics.",
  2: "Very limited resource. Utterances consist of isolated words or memorised utterances. Little communication possible without the support of mime or gesture.",
  1: "No resource bar a few isolated words. No communication possible."
};
const S_GRA = {
  9: "Structures are precise and accurate at all times, apart from 'mistakes' characteristic of native speaker speech.",
  8: "Wide range of structures, flexibly used. The majority of sentences are error free. Occasional inappropriacies and non-systematic errors occur. A few basic errors may persist.",
  7: "A range of structures flexibly used. Error-free sentences are frequent. Both simple and complex sentences are used effectively despite some errors. A few basic errors persist.",
  6: "Produces a mix of short and complex sentence forms and a variety of structures with limited flexibility. Though errors frequently occur in complex structures, these rarely impede communication.",
  5: "Basic sentence forms are fairly well controlled for accuracy. Complex structures are attempted but these are limited in range, nearly always contain errors and may lead to the need for reformulation.",
  4: "Can produce basic sentence forms and some short utterances are error-free. Subordinate clauses are rare and, overall, turns are short, structures are repetitive and errors are frequent.",
  3: "Basic sentence forms are attempted but grammatical errors are numerous except in apparently memorised utterances.",
  2: "No evidence of basic sentence forms.",
  1: "No rateable language unless memorised."
};
const S_P = {
  9: "Uses a full range of phonological features to convey precise and/or subtle meaning. Flexible use of features of connected speech is sustained throughout. Can be effortlessly understood throughout. Accent has no effect on intelligibility.",
  8: "Uses a wide range of phonological features to convey precise and/or subtle meaning. Can sustain appropriate rhythm. Flexible use of stress and intonation across long utterances, despite occasional lapses. Can be easily understood throughout. Accent has minimal effect on intelligibility.",
  7: "Displays all the positive features of band 6, and some, but not all, of the positive features of band 8.",
  6: "Uses a range of phonological features, but control is variable. Chunking is generally appropriate, but rhythm may be affected by a lack of stress-timing and/or a rapid speech rate. Some effective use of intonation and stress, but this is not sustained. Individual words or phonemes may be mispronounced but this causes only occasional lack of clarity. Can generally be understood throughout without much effort.",
  5: "Displays all the positive features of band 4, and some, but not all, of the positive features of band 6.",
  4: "Uses some acceptable phonological features, but the range is limited. Produces some acceptable chunking, but there are frequent lapses in overall rhythm. Attempts to use intonation and stress, but control is limited. Individual words or phonemes are frequently mispronounced, causing lack of clarity. Understanding requires some effort and there may be patches of speech that cannot be understood.",
  3: "Displays some features of band 2, and some, but not all, of the positive features of band 4.",
  2: "Uses few acceptable phonological features (possibly because sample is insufficient). Overall problems with delivery impair attempts at connected speech. Individual words and phonemes are mainly mispronounced and little meaning is conveyed. Often unintelligible.",
  1: "Can produce occasional individual words and phonemes that are recognisable, but no overall meaning is conveyed. Unintelligible."
};

// One criterion as a block of lines, band 9 down to 1. task: 1 or 2 keeps only the matching [Task 2] notes.
export function criterionText(name, table, task) {
  const lines = [name];
  for (let b = 9; b >= 1; b--) {
    let t = table[b];
    if (task === 1) t = t.replace(/\s*\[Task 2\][^.]*\./g, "");
    else t = t.replace(/\[Task 2\]\s*/g, "");
    lines.push(`  Band ${b}: ${t}`);
  }
  return lines.join("\n");
}

export const WRITING = {
  1: [["TA", "Task Achievement", T1_TA], ["CC", "Coherence and Cohesion", CC], ["LR", "Lexical Resource", LR], ["GRA", "Grammatical Range and Accuracy", GRA]],
  2: [["TR", "Task Response", T2_TR], ["CC", "Coherence and Cohesion", CC], ["LR", "Lexical Resource", LR], ["GRA", "Grammatical Range and Accuracy", GRA]]
};
export const SPEAKING = [["FC", "Fluency and Coherence", S_FC], ["LR", "Lexical Resource", S_LR], ["GRA", "Grammatical Range and Accuracy", S_GRA], ["P", "Pronunciation", S_P]];

// How examiners apply the descriptors (from the notes on the official descriptors).
export const HOW_TO_MARK = [
  "How to decide each band (this is how IELTS examiners use the descriptors):",
  "- Mark each criterion on its own. For each one, find the band whose descriptor fits the answer best, reading from band 9 downwards.",
  "- The answer must FULLY fit the positive features of a band to get that band. If it fits most of band 7 but also shows a limiting (negative) feature of band 6, give 6.",
  "- Do not let one criterion pull another up or down: a well-organised answer with weak vocabulary can have CC 7 and LR 5.",
  "- Do not be generous and do not be harsh: a band 7 must really show the band 7 features; an answer with frequent errors cannot get 7 for grammar.",
  "- Accuracy alone never lifts a band: the RANGE must fit too. Bands 8 and 9 are rare. For 8 the answer must show the band 8 positive features (vocabulary: 'skilful use of uncommon and/or idiomatic items' and 'precise meanings'; grammar: 'a wide range of structures', flexibly used; ideas: 'well extended and supported'). A clear, accurate answer that mostly uses common vocabulary and standard sentence patterns is band 7 for LR and GRA, not 8, even with no errors. Ideas that are relevant but rather general or predictable are band 7 for TR/TA, not 8.",
  "- Before giving 8 or 9 for a criterion, quote in \"reasons\" the words from the answer that show the band 8 feature. If you cannot quote clear evidence, give 7 or lower.",
  "- Band 9 means the answer fully shows the band 9 features, with only rare minor slips. It does NOT require personal experience, statistics, every possible point or nuance, or a longer answer. Length above the minimum is never a band feature: a 270-word essay can be band 9 and a 400-word essay band 5.",
  "- Signposting such as \"Firstly... Secondly... Finally\", \"Overall\", \"Looking at... Turning to...\" is band 7 cohesion (\"a range of cohesive devices used appropriately\"); CC 8 needs sequencing managed well throughout without mechanical linking; CC 9 needs cohesion that attracts no attention.",
  "- Task 1: an overview of the main trends or differences in a sentence or two (e.g. \"Overall, X was higher than Y in every country\") IS an overview, wherever it appears. Approximate figures (\"about 60\", \"just over 20\") are correct reporting, and differences of a few units from the figures given are NOT errors, because the figures are read from a chart. Do not ask for every number: selecting the key figures is what the task asks."
].join("\n");

// Reference answers (6 Dec, from the owner): real band 8.5-9 work, so the AI recognises the top of the scale.
// The owner's other Task 2 essay and his Part 2 speaking answer are kept OUT of the prompt and used as self-tests.
export const WRITING_REFERENCE = [
  "REFERENCE ANSWERS: use them to calibrate the level; never compare topics or copy their wording into feedback.",
  "1) About band 8.5-9 overall (Task 2: 'The best way to improve children's lives is for parents to attend parenting courses. To what extent do you agree or disagree?'). Clear nuanced position, fully extended ideas, skilful cohesion, wide and precise vocabulary used naturally, rare slips:",
  "<<<",
  "Parental education has been on the rise lately. There is no shortage of businesses on social media targeting young fathers and mothers, each billing itself as the parents' sole saviour in bringing up their children. In my opinion, however, this is only one part of the equation, as there are other factors involved in the development of a child.",
  "Courses on parenting do, in fact, prove useful, especially for new fathers and mothers. Clearly, when it is the parents' first time raising a child, they are bound to encounter problems – from questions as simple as how to feed a newborn to scenarios as complex as dealing with tantrums. This is exactly when structured parenting programmes come in – ones that take the burden off anxious parents. Such courses also go beyond the basics, offering guidance on the psychology of raising children. From this perspective, parental training is invaluable.",
  "However, the wellbeing of a child is not always dictated by the quality of parenting. A mother who has read every book on the subject can still do little about a damp flat, an underfunded local school or a neighbourhood her children cannot cross safely after dark. These are not failures of technique, and no certificate in child development will repair them. Children also spend the better part of their waking hours outside the home altogether - with teachers, with friends, in classrooms whose quality their parents had no hand in choosing. To locate a child's prospects entirely in what happens between four walls is to ignore where most of that child's life is actually lived.",
  "In conclusion, parenting courses earn their place, and for first-time parents they are worth every hour. But treating them as the single best route to a better childhood mistakes one factor for the whole. A child's life is shaped as much by the street outside the door as by the conversation inside it, and until that is addressed, even the best-trained parent is working against the current.",
  ">>>",
  "2) About band 6 overall: a clear position and paragraphs, relevant but only briefly developed ideas, mechanical linking ('Firstly', 'Moreover'), mostly common vocabulary, some errors that do not reduce communication, e.g. 'Most of parents work all day, so they do not have enough time to talk with their children. As a result, teenagers feel lonely and they start to spend time with bad companies.'"
].join("\n");

export const SPEAKING_REFERENCE = [
  "REFERENCE ANSWERS: use them to calibrate the level; never compare topics.",
  "1) About band 8-9 overall (Part 1, keeping things tidy). The fillers and spoken features are natural; the language is idiomatic and flexible; complex structures with almost no errors:",
  "<<<",
  "Q: Do people in your family think you are a tidy person? A: Absolutely not. Um, I don't think my mom has gotten to see this new version of me, um, because lately I've been particularly tidy. I make sure that I keep things, um, neat everywhere I go. Um, you know, I make sure I do the dishes, whereas before I would never really do that. I would just have this big pile of dishes sitting in the sink and my mom would probably take care of it. But now, now that I'm an adult and now that I'm living, uh, by myself with my wife, I need to step up, you know what I mean? Be the bigger man.",
  "Q: Do you think it's important to be tidy all the time? A: Well, um, I wouldn't exactly say that we can, uh, stay tidy like at all times, right? 24/7. Uh, at some point it just becomes a chore, um, having to make sure that everything's organized. Um, although I think just having a system where, um, you keep things tidy and neat, that works, but being this cleaning freak, um, no, I'm not one of those guys.",
  ">>>",
  "2) About band 6 overall: accurate but simple. Short, mostly simple sentences, common everyday vocabulary with little flexibility, few errors, ideas listed rather than developed:",
  "<<<",
  "I usually spend my weekends with my family. On Saturday morning we clean the house together, and in the afternoon I meet my friends in the city centre. We often go to a cafe and talk about our studies. On Sunday I prefer to stay at home and watch films or read books, because I need to prepare for the next week. I think weekends are very important for relaxing.",
  ">>>",
  "Few errors alone do not make a high band: band 7 and above needs a wide, flexible range (less common and idiomatic words, varied complex structures) used with ease."
].join("\n");
