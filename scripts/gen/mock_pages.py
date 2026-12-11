# Builds the Writing and Speaking pages of every full mock test, then the hub (pages/mock-tests.html).
exec(open('/home/claude/gen/mock_pages_pre.py').read())
MOCKS=[]
MOCKS.append(dict(id="mock-01",ren=[],
 t1q='The chart below shows the results of a European survey into young people’s expectations for change in five different areas of life in the next 20 years. They were asked if they thought things would improve or get worse.',
 t2q='Nowadays, many people use the Internet to get medical advice instead of going to see a doctor. Why is this? Do you think it is a positive or negative development?',
 chart='<img class="mw-chart" src="../images/mock/mock-01-task1-chart.webp" alt="Bar chart: young people’s expectations for change. Communication between people: 54% will improve, 46% get worse. Quality of food: 49% and 51%. Quality of water: 40% and 60%. Quality of air in cities: 23% and 77%. Health: 42% and 58%." width="1280" height="660">',
 chartDesc="Bar chart, % of young people. Will improve / get worse: Communication between people 54 / 46; Quality of food 49 / 51; Quality of water 40 / 60; Quality of air in cities 23 / 77; Health 42 / 58.",
 spk={"back":"mock-tests.html","backLabel":"Full mock tests","doneLabel":"See my full mock result","doneKey":"englisity-mock-01-speaking-done",
 "part1":[{"topic":"Home","questions":["Do you live in a house or an apartment?","Which room is your favourite?","Is there anything you would like to change about your home?"]},
          {"topic":"Watches","questions":["Why do people wear expensive watches?","Have you ever received a watch as a gift?","Do you usually wear a watch?","Do you prefer traditional watches or smartwatches?","Would you buy an expensive watch in the future?"]}],
 "cue":"Describe a traditional product that is made in your country.","prompts":["what the product is","how and where it is made","who usually buys or uses it","and explain why this product is important to people in your country."],
 "part3":["What is the importance of traditional products?","What kinds of traditional products are there in your country?","Is it important to teach young people about traditional products?","How can traditional products be promoted internationally?","Do you think traditional products might disappear in the future?","How can traditional products contribute to a country's economy?","Do you think young people are interested in buying traditional products nowadays?"]}))
MOCKS.append(dict(id="mock-02",ren=[("mock-01","mock-02"),("Mock Test 1","Mock Test 2"),("MOCK TEST 1","MOCK TEST 2"),("mock test 1","mock test 2"),("Task 1 bar chart","Task 1 line graph")],
 t1q='The chart below shows the average cost of a monthly contract for four different mobile phones (cell phones) in a European country from January to September 2002, measured in euros.',
 t2q='Art classes, such as painting or drawing, are important for children’s development, so they should be compulsory in high school. Do you agree or disagree?',
 chart='<img class="mw-chart" src="../images/mock/mock-02-task1-chart.webp?v=2" alt="Line graph of the average monthly contract cost, in euros, for four mobile phones from January to September 2002. Domo rises from 15 to a peak of 25 in July, ending at 23. Lex goes from 13 to 19. Sim TX rises from 9 to a peak of 14.5 in June, then falls to 8. Alpha stays between 5 and 7 until June, then jumps to 25 in September." width="1280" height="616">',
 chartDesc="Line graph, average monthly contract cost in euros, Jan–Sep 2002 (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep). Domo: 15, 16, 17, 15.5, 20, 20, 25, 24, 23. Lex: 13, 10, 13, 13, 14.5, 13, 15.5, 15.5, 19. Sim TX: 9, 8, 9.5, 11, 11, 14.5, 10, 9, 8. Alpha: 5, 5, 6, 7, 6, 5, 10, 13, 25.",
 spk={"back":"mock-tests.html","backLabel":"Full mock tests","doneLabel":"See my full mock result","doneKey":"englisity-mock-02-speaking-done","n":2,
  "part1":[{"topic":"Work or studies","questions":["Do you work or are you a student?","What do you study, or what is your job?","Why did you choose it?","Do you enjoy it?"]},{"topic":"Street markets","questions":["What do street markets sell?","What do people usually buy at street markets?","Are there many street markets in your country?","What is the difference between street markets and supermarkets?","Do you prefer shopping in a shopping mall or at a street market?","Do many people go to street markets in your country?","Do you like going to street markets?"]}],
  "cue":"Describe a city you have been to and would like to visit again.","prompts":["what city it was","when you went there","what you did there","and explain why you liked it."],
  "part3":["What is the difference between living in the countryside and living in the city?","Do you prefer to live in the city or in the countryside?","Do you think modern cities are more suitable for young people or for old people?","Is it good for elderly people to live in large cities?","Is it possible that the whole population will move to cities?","Will people still live in the countryside in the future?","Do you think people in the countryside are friendlier than people in cities?","What should the government do to improve citizens’ safety?","What changes usually take place in cities and towns?","Are there any changes in your city?"]}))
for M in MOCKS:
    REN[:]=M["ren"]
    exec(open('/home/claude/gen/mock_body.py').read())
REN[:]=[]
print('pages ok')
exec(open('/home/claude/gen/mock_pages_hub.py').read().replace("print('pages ok')\n","",1))
