# ---------------- Part 1 ----------------
p1 = (
    '<div class="question-content">'
    '<h3>Questions 1–10</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>ONE WORD AND/OR A NUMBER</strong> for each answer.</em></p>'
    '<h3>Moving to Burnside</h3><div class="notes-list">'
    '<h4 class="notes-subhead">Accommodation</h4>'
    + fact("The cheapest area is in the west of the town")
    + text_q(1, "Best to rent a ")
    + text_q(2, "Some are available in a converted ")
    + text_q(3, "Address: ", " Road, Hillbrow")
    + text_q(4, "Bus routes number 23 and ", " go to town centre")
    + text_q(5, "Hillbrow has the only ", " in Burnside")
    + text_q(6, "Contact ", " Development")
    + '<h4 class="notes-subhead">Ways to meet people</h4>'
    + text_q(7, "Club called Burnside ")
    + text_q(8, "Singing practice every ", " evening")
    + fact("Singing group specialises in songs from musicals")
    + text_q(9, "Email Dawn Matthews at ")
    + text_q(10, "Contact club about ", " classes")
    + "</div></div>"
)

# ---------------- Part 2 ----------------
p2 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 11–16</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'
    + mcq(11, "How did Tracy first get involved in Mahana Market?",
          [("A", "She set up the website."), ("B", "She had a stall there."), ("C", "She made things to be sold there.")])
    + mcq(12, "Tracy became the market manager when",
          [("A", "the previous managers had an argument."), ("B", "the market was threatened with closure."), ("C", "the existing manager asked her to take the job.")])
    + mcq(13, "What new focus did Tracy give the market?",
          [("A", "locally produced crafts"), ("B", "fresh fruit and vegetables"), ("C", "a greater variety of products")])
    + mcq(14, "What does Tracy say about entertainment at the market?",
          [("A", "Anyone is welcome to provide entertainment."), ("B", "Entertainers need to be able to do a variety of things."), ("C", "Some entertainers have gone on to become famous.")])
    + mcq(15, "How did Tracy get the idea of setting up a second market?",
          [("A", "from members of the public"), ("B", "from traders at Mahana Market"), ("C", "from the local authorities")])
    + mcq(16, "What happens at the Kids' Market?",
          [("A", "Children make toys to be sold."), ("B", "Children sell their own possessions."), ("C", "Children raise money for the local school.")])
    + "</div>"
    + pair(17, "Which TWO things does Tracy find most difficult about her job?",
           [("A", "ensuring regulations are followed"), ("B", "the amount of administration involved"),
            ("C", "dealing with conflict between stallholders"), ("D", "the early start and long hours"),
            ("E", "introducing changes to existing systems")])
    + pair(19, "Which TWO pieces of advice does Tracy give people thinking of having a market stall?",
           [("A", "Try to vary your stock regularly."), ("B", "Don't be discouraged if you don't sell much at first."),
            ("C", "Make sure you choose the right type of market."), ("D", "Offer goods at low prices for the first few weeks."),
            ("E", "Take care with the presentation of objects on the stall.")])
    + "</div>"
)

# ---------------- Part 3 ----------------
changes = [("A", "add some information"), ("B", "make the information less vague"), ("C", "make the content more relevant"),
           ("D", "increase the visual element"), ("E", "reduce the amount of detail"), ("F", "reduce the amount of repetition"),
           ("G", "explain technical terms")]
p3 = (
    '<div class="question-content part-three-content">'
    '<h3>Questions 21–25</h3><p><strong>What changes will Tania and Andy make to each of the following sections of their presentation on lighthouses?</strong></p>'
    '<p>Choose <strong>FIVE</strong> answers from the box and write the correct letter, <strong>A–G</strong>, next to Questions 21–25.</p>'
    '<div class="feature-options"><strong>Changes</strong><div class="feature-option-grid">'
    + "".join(f"<span><b>{l}</b> {E(t)}</span>" for l, t in changes) + "</div></div>"
    '<div class="matching-list"><p class="muted"><strong>Sections</strong></p>'
    + "".join(select_q(21 + i, name, "ABCDEFG") for i, name in enumerate(
        ["Introduction", "History", "Construction", "Recent developments", "The future"]))
    + "</div>"
    '<h3>Questions 26–30</h3><p><em>Choose the correct letter, <strong>A, B or C</strong>.</em></p><div class="part-three-mcqs">'
    + mcq(26, "Tania says that one reason why sailors have always liked lighthouses is that",
          [("A", "they find the powerful lights reassuring."), ("B", "they are likely to be familiar with some lighthouses."), ("C", "they do not require special equipment.")])
    + mcq(27, "What was the main function of ancient lighthouses?",
          [("A", "to show the entrance to a port"), ("B", "to warn about rocks and other dangers"), ("C", "to enable sailors to navigate far from land")])
    + mcq(28, "No new lighthouses were constructed for several centuries before about 1100 because",
          [("A", "traditional construction methods were forgotten."), ("B", "there was less trade than previously."), ("C", "beacons were used instead of lighthouses.")])
    + mcq(29, "What do Andy and Tania particularly admire about the third Eddystone lighthouse?",
          [("A", "the materials"), ("B", "the shape"), ("C", "the height")])
    + mcq(30, "They decide to talk about decommissioned lighthouses that have been",
          [("A", "converted into holiday homes."), ("B", "abandoned."), ("C", "turned into museums.")])
    + "</div></div>"
)

# ---------------- Part 4 ----------------
p4 = (
    '<div class="question-content part-four-content">'
    '<h3>Questions 31–40</h3><p><strong>Complete the notes below.</strong></p>'
    '<p><em>Write <strong>NO MORE THAN TWO WORDS</strong> for each answer.</em></p>'
    '<h3>THE FIRST FACTORIES</h3><div class="part-four-summary">'
    '<h4>Pre-industrial revolution</h4>'
    + line(31, "Most people worked in the", "sector")
    + line(32, "", "were the major disadvantage for workers involved in the ‘putting out’ system")
    + "<h4>Early factories</h4>"
    + line(33, "New types of machines meant that the", "of manufacturing became necessary")
    + line(34, "Workers were expected to obey orders about working and", "")
    + fact("Factories could be built when a new type of cast iron became available for structural use")
    + line(35, "Daylight wasn’t necessary for factory workers because of the use of lamps fuelled by", "")
    + line(36, "1721, probably the earliest factory: made", "")
    + line(37, "Energy source for this factory was", "")
    + line(38, "Major change in methods of production: in the", "sector")
    + fact("Women living in dormitories had to follow many rules")
    + line(39, "Most factory workers lived in slums where there was a serious risk of", "")
    + line(40, "The goal of factory owners was usually to", "workers")
    + "</div></div>"
)

key = {
    1: ["studio"], 2: ["factory"], 3: ["valley"], 4: ["79"], 5: ["cinema"], 6: ["kohlans"], 7: ["friends"],
    8: ["thursday"], 9: ["info@burnsidesingers.co.uk"], 10: ["pottery"],
    11: ["C"], 12: ["B"], 13: ["A"], 14: ["A"], 15: ["B"], 16: ["B"],
    21: ["E"], 22: ["A"], 23: ["G"], 24: ["F"], 25: ["B"],
    26: ["C"], 27: ["A"], 28: ["B"], 29: ["B"], 30: ["A"],
    31: ["agriculture", "agricultural"], 32: ["low wages"], 33: ["centralization", "centralisation"],
    34: ["timekeeping", "time keeping", "time-keeping"], 35: ["gas"], 36: ["silk"], 37: ["water", "water power"],
    38: ["textile", "textiles"], 39: ["disease", "diseases"], 40: ["replace"],
}
pairs = {17: ["A", "D"], 19: ["B", "E"]}
evidence = {
    1: "Yes, you can find some fairly cheap ones.",
    2: "But there’s a factory that’s just been converted.",
    5: "There’s also a cinema. There’s just that one in Burnside.",
    7: "There’s Burnside Friends.",
    8: "A singing group rehearses once a week on Thursday at 7:30.",
    9: "You can email her at info@burnsidesingers.co.uk.",
    10: "I’ve also been thinking about taking up pottery.",
    11: "A friend of mine who had a stall at the market offered to display some of them.",
    12: "It was looking as if it might have to close down.",
    14: "We’re open to all individuals and groups who want to showcase their talent.",
    15: "People who had stalls at the market were actually based in the north of the city and they said they thought there’d be plenty of customers.",
    16: "The children bring along their old toys and books and even clothes they’ve grown out of, and they sell them to the public.",
    17: "I do get fed up with having to make sure all the stallholders keep to the rules that the council impose on us.",
    18: "I need to be there in very good time in the morning, even before the stallholders, and I don’t get home until late.",
    19: "You might find things don’t sell all that quickly at the beginning, but it’s important not to give up.",
    20: "Make sure your display stands out.",
    21: "I think there’s just too much information in it.",
    22: "There’s nothing about some important periods.",
    23: "We need to say what those words mean.",
    24: "We seem to be making the same few comments over and over again.",
    25: "We need to express them more clearly.",
    26: "With more sophisticated navigation systems, there’s always the risk that they’ll break down.",
    27: "In ancient times they were more like arrows, guiding ships into a harbour.",
    28: "Didn’t commerce decline after the collapse of the Roman Empire? So there wasn’t much of a need for any warnings.",
    29: "It was larger at the base than at the top and it curved upwards.",
    30: "Yes, or holiday homes. That’s quite a fun idea. Shall we mention it?",
    31: "The sector that employed the largest number of people was agriculture.",
    32: "Probably the worst feature of ‘putting out’ is low wages.",
    33: "Newly invented machinery made centralization necessary, so factories were constructed where large-scale operations were possible.",
    34: "…required discipline in working practices and in timekeeping.",
    35: "This was because gas lamps had become available.",
    36: "This was a silk mill in the English Midlands.",
    37: "…operated by water power.",
    38: "The change between the earlier modes of working and the factory system was most radical in the textile sector.",
    39: "…high levels of disease that they had to endure.",
    40: "…ultimately to replace employees entirely with machines.",
}
